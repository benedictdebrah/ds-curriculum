# Publishing guide

When `main` changes, the [workflow](../.github/workflows/publish-curriculum.yml) publishes the lessons:

1. It checks the manifest, runs every lesson and checks the result.
2. It uploads the result to storage as a new revision, named after the commit.
3. It sends the platform a signed notice, and the platform updates its lessons.

Pull requests only go through the first step. If anything fails, learners keep seeing the previous
revision.

## Set it up

1. Put `ds-platform` on GitHub under the same owner. The workflow reads the manifest rules from its
   `main` branch. The repository variables `PLATFORM_REPOSITORY` and `PLATFORM_REF` can point
   elsewhere. If it is private, [give the workflow a key](#let-the-workflow-read-a-private-platform).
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

## Let the workflow read a private platform

The workflow uses a deploy key, which can only read `ds-platform`. You need to do this once:

1. Create the key on your computer, outside both repositories:

   ```sh
   ssh-keygen -t ed25519 -C "ds-curriculum workflow" -f platform-key
   ```

   Press Enter twice to leave the passphrase empty. This makes two files, `platform-key` and
   `platform-key.pub`.

2. In **`ds-platform`**, open **Settings → Deploy keys → Add deploy key**. Paste the content of
   `platform-key.pub`, and leave **Allow write access** off.
3. In **`ds-curriculum`**, open **Settings → Secrets and variables → Actions → New repository secret**.
   Name it `PLATFORM_DEPLOY_KEY`, and paste the whole content of `platform-key`, including its first and
   last line.
4. Delete both files, then run the workflow again.

GitHub does not give secrets to pull requests from forks, so their check fails while the platform is
private. To check such a change, read it first, then push it to a branch of this repository.

## Publish to your own computer

Follow [the steps in the README](../README.md#see-the-lessons-on-your-own-computer). The result of the
build is in `_build/revision`.

## Return to an earlier version

Revert the change on `main`. You can also tag an earlier commit and start the workflow from that tag.
Learners keep their progress either way.

## When something goes wrong

| Message | What to do |
|---|---|
| `... is not in curriculum_manifest.yaml` | Add the lesson, or start its file name with `_`. |
| `Quarto could not render the lessons` | Read the Python error above it. |
| `Quarto is not installed` | Install Quarto, then open a new terminal. |
| `The platform's manifest rules were not found` | On your computer, put `ds-platform` next to this repository. On GitHub, check that its `main` branch is complete. |
| `repository ... ds-platform ... not found`, or `Permission denied (publickey)` | The workflow cannot read a private platform. [Give it a key](#let-the-workflow-read-a-private-platform). |
| `These settings are missing` | On your computer, set them in `.env` and publish with `--env-file .env`. On GitHub, add them to the `production` environment. |
| `The platform could not be reached` | Start the platform, and check `PLATFORM_URL`. |
| `Storage refused to write` | Check the bucket name and the key's permissions. |
| `The platform answered 401` | `WEBHOOK_SECRET` differs from the platform's. Restart the platform after changing its `.env`. |
| `The platform answered 403` | `CURRICULUM_REPOSITORY` on the platform names another repository. |
| `The platform answered 503` | Set `WEBHOOK_SECRET` and `CURRICULUM_REPOSITORY` on the platform, then restart it. |
| `The platform already has a newer publication` | Start a new run instead of repeating an old one. |

Running a failed workflow again is safe. The platform ignores run numbers lower than the latest one it
applied. Renaming the workflow file restarts the numbers, so avoid it.
