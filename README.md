# ds-curriculum

Lessons for an open-source, self-paced data science learning platform. The web application lives in
the separate `ds-platform` repository.

```text
curriculum_manifest.yaml   Paths, courses, sections and lessons, in the order learners see them
paths/                     Lessons, written in Quarto
resources/                 Datasets used by lessons
docs/roadmap.md            Topics that exist and topics that are open
tools/                     Builds and publishes the lessons
```

Lessons use Python. Topics follow the open course
[From Data to Models with R](https://gianluca-sottile.github.io/An-R-Tutorial-for-Beginners/) by
Gianluca Sottile. The [roadmap](docs/roadmap.md) shows what exists and what is still open.

## Change or add lessons

Anyone can help, and small corrections need no installation: edit the file on GitHub and propose the
change. [CONTRIBUTING.md](CONTRIBUTING.md) explains this, and how to write a new lesson from the
[template](paths/_template.qmd).

Once a change reaches `main`, it is published without further steps.

## Build and publish locally

You need [uv](https://docs.astral.sh/uv/) and [Quarto](https://quarto.org) 1.11, with `ds-platform`
cloned next to this repository. The manifest is checked with the platform's own rules.

```sh
uv sync
uv run python -m tools.build
```

To see the result on a platform running on your computer, copy `.env.example` to `.env`, fill in the
secret from the platform's `.env`, and publish:

```sh
uv run --env-file .env python -m tools.publish
```

Test the tools with `uv run pytest`, `uv run ruff check .` and `uv run mypy`.

## Publish from GitHub

The [workflow](.github/workflows/publish-curriculum.yml) builds every pull request, and publishes when
`main` changes. It uploads the lessons as a new revision, then sends the platform a signed notice.
If anything fails, learners keep seeing the previous revision.

Create an environment called `production` under **Settings → Environments**. Allow it for `main`
only, plus tags if you want to publish earlier versions. Add these to it:

| Name | Type | Value |
|---|---|---|
| `PLATFORM_URL` | Variable | Address of the platform, starting with `https://` |
| `STORAGE_ENDPOINT_URL` | Variable | Address of the S3-compatible storage |
| `STORAGE_BUCKET` | Variable | Bucket name |
| `STORAGE_REGION` | Variable | Optional. Defaults to `auto`, which suits Cloudflare R2. |
| `STORAGE_ACCESS_KEY_ID` | Secret | Key that can read and write the bucket |
| `STORAGE_SECRET_ACCESS_KEY` | Secret | Its secret |
| `WEBHOOK_SECRET` | Secret | The same value as on the platform |

On the platform, set `CURRICULUM_REPOSITORY` to this repository's `owner/name`.

The workflow reads the manifest rules from `ds-platform` under the same owner, on its `main` branch.
The repository variables `PLATFORM_REPOSITORY` and `PLATFORM_REF` change that. It must be public.

To return to an earlier version, revert the change on `main`, or run the workflow by hand from a tag.
The platform ignores revisions whose run number is lower than the current one. Renaming the workflow
file restarts the numbers, so avoid it.

## License

Lessons are shared under [CC BY-SA 4.0](LICENSE). Code in `tools/` and `tests/` is available under the
[MIT license](LICENSE-CODE). [resources/README.md](resources/README.md) lists where datasets come from.
