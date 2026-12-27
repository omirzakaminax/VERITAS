"""Validate an offline, pre-partitioned dataset before feature extraction."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image


def read_manifest(path: Path) -> list[dict]:
    entries = json.loads(path.read_text(encoding="utf-8"))
    seen = {}
    hashes = []
    folds = {}
    for row in entries:
        label = row["label"]
        if label not in ("AI", "photo") or not row["permission"] or not row["source"]:
            raise ValueError("A documented label, source and permission are required")
        fold = int(row["fold"])
        folds.setdefault(fold, set()).add(label)
        for field in ("origin", "creator", "scene", "device", "family", "promptGroup"):
            value = row.get(field)
            if value and seen.setdefault((field, value), fold) != fold:
                raise ValueError(f"Cross-fold overlap in {field}")
        file = (path.parent / row["file"]).resolve()
        if (
            not file.is_relative_to(path.parent.resolve())
            or file.stat().st_size > 10485760
        ):
            raise ValueError(
                "Expected local file under the manifest directory up to 10 MiB"
            )
        if sha256(file.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError("Digest mismatch")
        with Image.open(file, formats=["PNG", "JPEG", "WEBP"]) as src:
            if src.width * src.height > 16000000 or getattr(src, "is_animated", False):
                raise ValueError("Unsupported input")
            im = np.asarray(src.convert("L").resize((9, 8)))
        bits = im[:, 1:] >= im[:, :-1]
        if any(np.sum(bits != past) <= 5 for past in hashes):
            raise ValueError("Review exact or near duplicate before evaluation")
        hashes.append(bits)
    if len(folds) < 2 or any(len(labels) < 2 for labels in folds.values()):
        raise ValueError(
            "Each fold must contain both classes. At least two folds required."
        )
    return entries
