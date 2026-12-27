"""The platform's own rules for manifests and publications.

They are imported from a copy of ds-platform, so that a manifest accepted here is accepted there.
PLATFORM_DIR names that copy. By default it is expected next to this repository.
"""

import os
import sys
from pathlib import Path

from tools.common import ROOT, CurriculumError

PLATFORM = Path(os.environ.get("PLATFORM_DIR") or ROOT.parent / "ds-platform").resolve()

if not (PLATFORM / "app" / "schemas" / "publication.py").is_file():
    raise CurriculumError(
        f"The platform's manifest rules were not found in {PLATFORM}. "
        "Clone ds-platform next to this repository, or set PLATFORM_DIR."
    )
# Last, so that this repository's own packages are found first.
sys.path.append(str(PLATFORM))

from app.schemas.manifest import (  # noqa: E402
    SEGMENT,
    Manifest,
    ManifestError,
    parse_manifest,
)
from app.schemas.publication import (  # noqa: E402
    Publication,
    PublicationNotice,
    RenderedLesson,
)

__all__ = [
    "SEGMENT",
    "Manifest",
    "ManifestError",
    "Publication",
    "PublicationNotice",
    "RenderedLesson",
    "parse_manifest",
]
