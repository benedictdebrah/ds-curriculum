# Updating the website

Everything learners read is in this repository, as plain text. You can change it on GitHub, without
installing anything.

## Change a page

1. Open the page on the website and choose **Edit this lesson** or **Edit this page** at the bottom. You can
   also find its file in the table below.
2. Change the text. Leave an empty line between paragraphs. The **Preview** tab shows roughly how it looks.
3. Choose **Commit changes**, describe the change in a few words and confirm.

GitHub then checks and rebuilds everything, which takes a few minutes, and publishes it. The
[Actions](https://github.com/benedictdebrah/ds-curriculum/actions) page shows how far it is. If you made a
mistake, such as a broken link or code that fails, the run turns red and says what is wrong. The website
keeps showing the previous version until it is fixed.

Publishing needs a [one-time setup](publishing.md), once the platform is online.

## Where things are

| To change | Edit |
|---|---|
| The About page and the reasons for the project | [`about.qmd`](../about.qmd) |
| A lesson or project | Its file in [`paths/foundations`](../paths/foundations) |
| Titles, descriptions, learning goals and the order of lessons | [`curriculum_manifest.yaml`](../curriculum_manifest.yaml) |
| Data used in lessons | [`resources`](../resources) |

The page header, home page heading and footer are part of the application, in the `app/templates` folder of
`ds-platform`. The name of the school is in `app/core/templating.py` there.

## Write text

| Type this | To get |
|---|---|
| `## Why this school exists` | A heading |
| `**important**` | **important** |
| `[Python](https://www.python.org)` | A link: [Python](https://www.python.org) |
| `- First point` | A list, with one item on each line |
| `![Two students at a laptop](assets/students.jpg)` | An image from this repository, with its description |

The part between the two `---` lines at the top of a file holds settings, so leave it as it is.

## Add a lesson

Copy [`paths/_template.qmd`](../paths/_template.qmd) and list the new file in the manifest.
[CONTRIBUTING.md](../CONTRIBUTING.md#add-a-lesson) shows the steps, and the [authoring guide](authoring.md)
explains code, charts and the manifest.

Never change a `key` in the manifest: learners' progress is attached to it.
