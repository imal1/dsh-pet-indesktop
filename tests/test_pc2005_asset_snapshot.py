"""Verify the upstream asset snapshot offline, including files reused by the pet."""

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "upstream/pc2005-dsh-pet/manifest.json"


def git_blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def test_every_pinned_original_is_available():
    manifest = json.loads(INDEX.read_text(encoding="utf-8"))
    assert manifest["commit"] == "bea9f734ae540a5815db0dacee38093fd79c9a02"
    # Independently computed from GitHub's blob IDs and UTF-8 source paths,
    # sorted by source path. This also detects a deleted or renamed entry.
    entries = sorted(manifest["files"], key=lambda row: row["source"])
    listing = "".join(f"{row['blob']} {row['source']}\n" for row in entries)
    assert hashlib.sha256(listing.encode()).hexdigest() == (
        "72db032855fa644fba76b3c30b56bf78ede85bbaa8c69b72f8c2f4dbab439abc"
    )
    for row in entries:
        path = ROOT / row["local"]
        data = path.read_bytes()
        assert len(data) == row["size"], path
        assert git_blob_id(data) == row["blob"], path


def test_same_name_variant_preserves_the_playable_original():
    manifest = json.loads(INDEX.read_text(encoding="utf-8"))
    row = next(r for r in manifest["files"] if r["source"].endswith("/深度思考碎碎念.webm"))
    current = ROOT / row["preserved_local"]
    assert current.relative_to(ROOT).as_posix() == (
        "assets/characters/shenshen/videos/random/深度思考碎碎念.webm"
    )
    data = current.read_bytes()
    assert git_blob_id(data) == (
        "a4082cf30b60e02b4928c501c5416cbe14519724"
    )
    assert (ROOT / row["local"]).is_relative_to(INDEX.parent)
