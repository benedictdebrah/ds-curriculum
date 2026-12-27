"""Upload the built revision, then tell the platform about it.

    uv run python -m tools.publish

Settings come from environment variables:

    PLATFORM_URL, WEBHOOK_SECRET             where and how to announce the revision
    STORAGE_ENDPOINT_URL, STORAGE_BUCKET,
    STORAGE_ACCESS_KEY_ID,
    STORAGE_SECRET_ACCESS_KEY,
    STORAGE_REGION (default: auto)           S3-compatible storage, or instead:
    CONTENT_DIR                              a local platform's content folder
    CURRICULUM_REPOSITORY                    owner/name, set by GitHub in workflows

Publishing is safe to repeat: a revision that is already complete is announced again, not replaced.
"""

import hashlib
import hmac
import json
import os
import time
import urllib.error
import urllib.request
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Protocol
from urllib.parse import urlsplit

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from tools.common import (
    CONTENT_TYPES,
    PUBLICATION_NAME,
    REVISION,
    CurriculumError,
    run,
    sha256,
)

UPLOADS_AT_ONCE = 8
# Seconds to wait before each new attempt to reach the platform.
RETRY_DELAYS = (2, 5, 15)
TIMEOUT_SECONDS = 60
LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1"})
OTHER_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".json": "application/json",
    ".yaml": "application/yaml",
}


class Storage(Protocol):
    def read(self, key: str) -> bytes | None: ...

    def write(self, key: str, content: bytes) -> None: ...


class LocalStorage:
    def __init__(self, root: Path) -> None:
        self._root = root

    def read(self, key: str) -> bytes | None:
        file = self._root / key
        return file.read_bytes() if file.is_file() else None

    def write(self, key: str, content: bytes) -> None:
        file = self._root / key
        try:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(content)
        except OSError as error:
            raise CurriculumError(f"CONTENT_DIR cannot be written to: {error}") from error


class S3Storage:
    def __init__(self, client: Any, bucket: str) -> None:
        self._client = client
        self._bucket = bucket

    def read(self, key: str) -> bytes | None:
        try:
            content: bytes = self._client.get_object(Bucket=self._bucket, Key=key)["Body"].read()
        except ClientError as error:
            code = error.response.get("Error", {}).get("Code")
            if code in ("NoSuchKey", "404"):
                return None
            raise CurriculumError(f"Storage refused to read {key}: {code}") from error
        except BotoCoreError as error:
            raise CurriculumError(f"Storage failed: {type(error).__name__}") from error
        return content

    def write(self, key: str, content: bytes) -> None:
        suffix = Path(key).suffix.lower()
        try:
            self._client.put_object(
                Bucket=self._bucket,
                Key=key,
                Body=content,
                ContentType=(CONTENT_TYPES | OTHER_TYPES)[suffix],
            )
        except ClientError as error:
            code = error.response.get("Error", {}).get("Code")
            raise CurriculumError(f"Storage refused to write {key}: {code}") from error
        except BotoCoreError as error:
            raise CurriculumError(f"Storage failed: {type(error).__name__}") from error


def require(settings: Mapping[str, str], names: tuple[str, ...]) -> None:
    if missing := [name for name in names if not settings.get(name)]:
        raise CurriculumError(f"These settings are missing: {', '.join(missing)}")


def create_storage(settings: Mapping[str, str]) -> Storage:
    if settings.get("CONTENT_DIR"):
        return LocalStorage(Path(settings["CONTENT_DIR"]))
    require(
        settings,
        (
            "STORAGE_ENDPOINT_URL",
            "STORAGE_BUCKET",
            "STORAGE_ACCESS_KEY_ID",
            "STORAGE_SECRET_ACCESS_KEY",
        ),
    )
    client = boto3.client(
        "s3",
        endpoint_url=settings["STORAGE_ENDPOINT_URL"],
        aws_access_key_id=settings["STORAGE_ACCESS_KEY_ID"],
        aws_secret_access_key=settings["STORAGE_SECRET_ACCESS_KEY"],
        region_name=settings.get("STORAGE_REGION") or "auto",
        config=Config(
            connect_timeout=10,
            read_timeout=60,
            retries={"mode": "standard", "max_attempts": 5},
            s3={"addressing_style": "path"},
            # Not every S3-compatible service accepts the newer default checksums.
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
        ),
    )
    return S3Storage(client, settings["STORAGE_BUCKET"])


def upload(storage: Storage, folder: Path, revision: str) -> str:
    """Upload a revision unless it is already complete. Returns the checksum of its index."""
    prefix = f"revisions/{revision}/"
    # The index is uploaded last, so its presence means that everything else is there. Rendering
    # the same commit twice can give slightly different files, and published ones never change.
    published = storage.read(prefix + PUBLICATION_NAME)
    if published is not None:
        print(f"Revision {revision} is already in storage")
        return sha256(published)

    index = folder / PUBLICATION_NAME
    if not index.is_file():
        raise CurriculumError("Nothing has been built. Run: python -m tools.build")
    files = [file for file in folder.rglob("*") if file.is_file() and file != index]
    with ThreadPoolExecutor(UPLOADS_AT_ONCE) as pool:
        uploads = [
            pool.submit(
                storage.write, prefix + file.relative_to(folder).as_posix(), file.read_bytes()
            )
            for file in files
        ]
        for finished in uploads:
            finished.result()
    content = index.read_bytes()
    storage.write(prefix + PUBLICATION_NAME, content)
    print(f"Uploaded {len(files) + 1} files as revision {revision}")
    return sha256(content)


def announce(platform_url: str, secret: str, payload: bytes) -> dict[str, Any]:
    """Send the signed notice and return the platform's answer."""
    parts = urlsplit(platform_url)
    if parts.scheme != "https" and parts.hostname not in LOCAL_HOSTS:
        raise CurriculumError("PLATFORM_URL must start with https://")
    signature = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    request = urllib.request.Request(  # noqa: S310 - checked above
        platform_url.rstrip("/") + "/webhooks/curriculum",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "X-Hub-Signature-256": f"sha256={signature}",
        },
    )
    for delay in (*RETRY_DELAYS, None):
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310
                answer: dict[str, Any] = json.load(response)
                return answer
        except urllib.error.HTTPError as error:
            problem = f"The platform answered {error.code}: {_detail(error)}"
            if error.code < 500:
                raise CurriculumError(problem) from error
        except OSError as error:
            problem = f"The platform could not be reached: {error}"
        except ValueError as error:
            raise CurriculumError("PLATFORM_URL does not lead to the platform") from error
        if delay is not None:
            print(f"{problem}. Trying again in {delay} seconds")
            time.sleep(delay)
    raise CurriculumError(problem)


def _detail(error: urllib.error.HTTPError) -> str:
    """Return the platform's explanation, or the start of any other answer."""
    text = error.read(2000).decode(errors="replace")
    try:
        return str(json.loads(text)["detail"])
    except (ValueError, KeyError, TypeError):
        return text[:200] or str(error.reason)


def publish(settings: Mapping[str, str], folder: Path) -> None:
    from tools.platform_schema import PublicationNotice

    require(settings, ("PLATFORM_URL", "WEBHOOK_SECRET"))
    repository = settings.get("CURRICULUM_REPOSITORY") or settings.get("GITHUB_REPOSITORY")
    if not repository:
        raise CurriculumError("These settings are missing: CURRICULUM_REPOSITORY")
    storage = create_storage(settings)

    # Outside GitHub there may be no commit, so the content identifies the revision.
    revision = settings.get("GITHUB_SHA") or _content_id(folder)
    checksum = upload(storage, folder, revision)
    notice = PublicationNotice(
        repository=repository,
        revision=revision,
        sequence=int(settings.get("GITHUB_RUN_NUMBER") or time.time()),
        publication_sha256=checksum,
    )
    result = announce(
        settings["PLATFORM_URL"], settings["WEBHOOK_SECRET"], notice.model_dump_json().encode()
    )
    outcome = result.get("outcome")
    if outcome == "outdated":
        raise CurriculumError(
            f"The platform already has a newer publication than number {notice.sequence}, so "
            "nothing changed. To publish this commit anyway, start a new run of the workflow"
        )
    if outcome == "already_applied":
        print("The platform already shows this revision")
        return
    counts = ", ".join(f"{result.get(name)} {name}" for name in ("created", "updated", "archived"))
    print(f"The platform now shows revision {revision}: {counts}")


def _content_id(folder: Path) -> str:
    index = folder / PUBLICATION_NAME
    if not index.is_file():
        raise CurriculumError("Nothing has been built. Run: python -m tools.build")
    # Assets are included because the index covers only the manifest and lessons.
    digest = hashlib.sha256()
    for file in sorted(file for file in folder.rglob("*") if file.is_file()):
        digest.update(sha256(file.read_bytes()).encode())
    return digest.hexdigest()[:40]


if __name__ == "__main__":
    run(lambda: publish(os.environ, REVISION))
