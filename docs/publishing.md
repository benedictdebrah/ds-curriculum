# Publishing guide

When `main` changes, the [workflow](../.github/workflows/publish-curriculum.yml) publishes the lessons:

1. It checks the manifest, runs every lesson and checks the result.
2. It uploads the result to storage as a new revision, named after the commit.
3. It sends the platform a signed notice, and the platform updates its lessons.

Pull requests only go through the first step. If anything fails, learners keep seeing the previous
revision.

## Set it up

1. Put `ds-platform` on GitHub under the same owner. It must be public, because the workflow reads the
   manifest rules from its `main` branch. The repository variables `PLATFORM_REPOSITORY` and
   `PLATFORM_REF` can point elsewhere.
2. Deploy the platform and create a storage bucket. The platform's `docs/deployment.md` explains how.
3. In this repository, create an environment called `production` under **Settings → Environments**.
   Allow it for `main` only, plus tags if you want to publish earlier versions.
4. Add these to the environment:

   | Name | Type | Value |
   |---|---|---|
   | `PLATFORM_URL` | Variable | Address of the platform, starting with `https://` |
   | `STORAGE_ENDPOINT_URL` | Variable | Address of the S3-compatible storage |
   | `STORAGE_BUCKET` | Variable | Bucket name |
   | `STORAGE_REGION` | Variable | Optional. Defaults to `auto`, which suits Cloudflare R2. |
   | `STORAGE_ACCESS_KEY_ID` | Secret | Key that can read and write the bucket |
   | `STORAGE_SECRET_ACCESS_KEY` | Secret | Its secret |
   | `WEBHOOK_SECRET` | Secret | The same value as on the platform |

5. On the platform, set `CURRICULUM_REPOSITORY` to this repository's `owner/name`.
6. Push to `main`, or start the workflow under **Actions**.

## Publish to your own computer

You need [uv](https://docs.astral.sh/uv/), [Quarto](https://quarto.org) 1.11, and a running copy of
`ds-platform` next to this repository. Copy `.env.example` to `.env` and fill in the secret from the
platform's `.env`. Then:

```sh
uv sync
uv run python -m tools.build
uv run --env-file .env python -m tools.publish
```

The result of the build is in `_build/revision`.

## Return to an earlier version

Revert the change on `main`. You can also tag an earlier commit and start the workflow from that tag.
Learners keep their progress either way.

## When something goes wrong

| Message | What to do |
|---|---|
| `... is not in curriculum_manifest.yaml` | Add the lesson, or start its file name with `_`. |
| `Quarto could not render the lessons` | Read the Python error above it. |
| `The platform's manifest rules were not found` | Check that `ds-platform` is public and its `main` branch is complete. |
| `These settings are missing` | Add them to the `production` environment. |
| `Storage refused to write` | Check the bucket name and the key's permissions. |
| `The platform answered 401` | `WEBHOOK_SECRET` differs from the platform's. |
| `The platform answered 403` | `CURRICULUM_REPOSITORY` on the platform names another repository. |
| `The platform already has a newer publication` | Start a new run instead of repeating an old one. |

Running a failed workflow again is safe. The platform ignores run numbers lower than the latest one it
applied. Renaming the workflow file restarts the numbers, so avoid it.
