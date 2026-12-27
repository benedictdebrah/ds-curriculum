import hashlib
import hmac
import json
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

import boto3
import pytest
from moto.server import ThreadedMotoServer

from tools.common import CurriculumError, sha256
from tools.publish import LocalStorage, announce, create_storage, publish, upload

REVISION = "a" * 40
SECRET = "test-webhook-secret"
APPLIED = {"outcome": "applied", "created": 1, "updated": 0, "archived": 0}


class Platform:
    """Stands in for the platform's webhook, giving prepared answers."""

    def __init__(self) -> None:
        self.answers: list[tuple[int, Any]] = []
        self.requests: list[tuple[str, dict[str, str], bytes]] = []
        platform = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                body = self.rfile.read(int(self.headers["Content-Length"]))
                headers = {name.lower(): value for name, value in self.headers.items()}
                platform.requests.append((self.path, headers, body))
                status, answer = platform.answers.pop(0)
                self.send_response(status)
                self.end_headers()
                self.wfile.write(json.dumps(answer).encode())

            def log_message(self, *_: Any) -> None:
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"


@pytest.fixture
def platform(monkeypatch: pytest.MonkeyPatch) -> Iterator[Platform]:
    monkeypatch.setattr("tools.publish.RETRY_DELAYS", (0, 0))
    platform = Platform()
    thread = threading.Thread(target=platform.server.serve_forever)
    thread.start()
    yield platform
    platform.server.shutdown()
    thread.join()
    platform.server.server_close()


@pytest.fixture
def built(tmp_path: Path) -> Path:
    folder = tmp_path / "built"
    (folder / "paths").mkdir(parents=True)
    (folder / "paths" / "one.html").write_text("<p>One</p>")
    (folder / "publication.json").write_text('{"index": 1}')
    return folder


@pytest.fixture
def settings(platform: Platform, tmp_path: Path) -> dict[str, str]:
    return {
        "PLATFORM_URL": platform.url,
        "WEBHOOK_SECRET": SECRET,
        "CONTENT_DIR": str(tmp_path / "content"),
        "GITHUB_REPOSITORY": "ada/ds-curriculum",
        "GITHUB_SHA": REVISION,
        "GITHUB_RUN_NUMBER": "7",
    }


def test_revision_is_uploaded_and_announced(
    built: Path,
    platform: Platform,
    settings: dict[str, str],
    capsys: pytest.CaptureFixture[str],
) -> None:
    platform.answers = [(200, APPLIED)]

    publish(settings, built)

    revision = Path(settings["CONTENT_DIR"]) / "revisions" / REVISION
    assert (revision / "paths" / "one.html").read_text() == "<p>One</p>"
    [(path, headers, body)] = platform.requests
    assert path == "/webhooks/curriculum"
    expected = hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()
    assert headers["x-hub-signature-256"] == f"sha256={expected}"
    assert json.loads(body) == {
        "repository": "ada/ds-curriculum",
        "revision": REVISION,
        "sequence": 7,
        "publication_sha256": sha256((built / "publication.json").read_bytes()),
    }
    output = capsys.readouterr()
    assert "1 created" in output.out
    assert SECRET not in output.out + output.err


def test_complete_revisions_are_never_replaced(built: Path, tmp_path: Path) -> None:
    storage = LocalStorage(tmp_path / "content")
    first = upload(storage, built, REVISION)
    (built / "paths" / "one.html").write_text("<p>Rendered again</p>")
    (built / "publication.json").write_text('{"index": 2}')

    assert upload(storage, built, REVISION) == first
    assert storage.read(f"revisions/{REVISION}/paths/one.html") == b"<p>One</p>"


def test_interrupted_uploads_are_finished(built: Path, tmp_path: Path) -> None:
    class FailingStorage(LocalStorage):
        def write(self, key: str, content: bytes) -> None:
            if key.endswith("one.html"):
                raise CurriculumError("connection lost")
            super().write(key, content)

    with pytest.raises(CurriculumError, match="connection lost"):
        upload(FailingStorage(tmp_path), built, REVISION)
    storage = LocalStorage(tmp_path)
    # Without its index, the revision is known to be incomplete.
    assert storage.read(f"revisions/{REVISION}/publication.json") is None

    upload(storage, built, REVISION)

    assert storage.read(f"revisions/{REVISION}/paths/one.html") == b"<p>One</p>"


def test_unusable_folders_are_explained(built: Path, tmp_path: Path) -> None:
    (tmp_path / "content").write_text("a file, not a folder")

    with pytest.raises(CurriculumError, match="CONTENT_DIR cannot be written to"):
        upload(LocalStorage(tmp_path / "content"), built, REVISION)


def test_temporary_problems_are_retried(platform: Platform) -> None:
    platform.answers = [(503, {"detail": "busy"}), (502, "bad gateway"), (200, APPLIED)]

    assert announce(platform.url, SECRET, b"{}") == APPLIED
    assert len(platform.requests) == 3


def test_lasting_problems_are_reported(platform: Platform) -> None:
    platform.answers = [(503, {"detail": "busy"})] * 3
    with pytest.raises(CurriculumError, match="503: busy"):
        announce(platform.url, SECRET, b"{}")

    platform.answers = [(401, {"detail": "Invalid signature"})]
    with pytest.raises(CurriculumError, match="401: Invalid signature"):
        announce(platform.url, SECRET, b"{}")
    assert platform.answers == []

    with pytest.raises(CurriculumError, match="could not be reached"):
        announce("http://127.0.0.1:1", SECRET, b"{}")


def test_outdated_publications_fail(
    built: Path, platform: Platform, settings: dict[str, str]
) -> None:
    platform.answers = [(200, {"outcome": "already_applied"}), (200, {"outcome": "outdated"})]

    publish(settings, built)
    with pytest.raises(CurriculumError, match="newer publication than number 7"):
        publish(settings, built)


def test_insecure_addresses_are_refused() -> None:
    with pytest.raises(CurriculumError, match="https"):
        announce("http://platform.example", SECRET, b"{}")


def test_missing_settings_are_named(built: Path, settings: dict[str, str]) -> None:
    with pytest.raises(CurriculumError, match="PLATFORM_URL, WEBHOOK_SECRET"):
        publish({}, built)
    with pytest.raises(CurriculumError, match="STORAGE_BUCKET"):
        publish(settings | {"CONTENT_DIR": ""}, built)


def test_changed_content_is_a_new_revision_outside_github(
    built: Path, platform: Platform, settings: dict[str, str]
) -> None:
    del settings["GITHUB_SHA"], settings["GITHUB_RUN_NUMBER"]
    platform.answers = [(200, APPLIED)] * 3

    publish(settings, built)
    publish(settings, built)
    (built / "paths" / "one.html").write_text("<p>Changed</p>")
    publish(settings, built)

    revisions = [json.loads(body)["revision"] for _, _, body in platform.requests]
    assert revisions[0] == revisions[1] != revisions[2]


def test_revisions_are_uploaded_to_s3(built: Path) -> None:
    server = ThreadedMotoServer(ip_address="127.0.0.1", port=0)
    server.start()
    host, port = server.get_host_and_port()
    settings = {
        "STORAGE_ENDPOINT_URL": f"http://{host}:{port}",
        "STORAGE_BUCKET": "lessons",
        "STORAGE_ACCESS_KEY_ID": "key",
        "STORAGE_SECRET_ACCESS_KEY": "secret",
        "STORAGE_REGION": "us-east-1",
    }
    client = boto3.client(
        "s3",
        endpoint_url=settings["STORAGE_ENDPOINT_URL"],
        aws_access_key_id="key",
        aws_secret_access_key="secret",
        region_name="us-east-1",
    )
    client.create_bucket(Bucket="lessons")
    try:
        storage = create_storage(settings)
        checksum = upload(storage, built, REVISION)

        assert checksum == sha256(b'{"index": 1}')
        page = client.get_object(Bucket="lessons", Key=f"revisions/{REVISION}/paths/one.html")
        assert page["Body"].read() == b"<p>One</p>"
        assert page["ContentType"] == "text/html; charset=utf-8"
        assert upload(storage, built, REVISION) == checksum
        with pytest.raises(CurriculumError, match="NoSuchBucket"):
            upload(create_storage(settings | {"STORAGE_BUCKET": "other"}), built, REVISION)
    finally:
        server.stop()
