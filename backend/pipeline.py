import uuid
from collections.abc import Callable
from datetime import datetime, timezone

from . import detector, signals, vit
from .evidence import forensic, fuse, preview, provenance
from .inspection import digest, inspect_file

VERSION = "1.0.0"
REFERENCES = [
    "https://spec.c2pa.org/specifications/specifications/2.2/specs/C2PA_Specification.html",
    "https://arxiv.org/abs/1911.06465",
    "https://arxiv.org/abs/2003.08685",
    "https://arxiv.org/abs/2406.19435",
    "https://arxiv.org/abs/2306.08571",
    "https://huggingface.co/" + detector.MODEL,
    "https://huggingface.co/" + vit.MODEL,
]


def measure(
    src,
    im,
    raw: bytes,
    original: str,
    extension: str,
    kind: str | None,
    models: str,
    patch: int,
    session,
    secondary,
) -> dict:
    modules = []

    def run(
        key: str,
        fn: Callable,
        ref: int,
        quality: str,
        limit: str,
        visuals: list,
        experimental=False,
        enabled=True,
    ):
        status = "Experimental" if experimental else "Completed"
        try:
            data = fn() if enabled else {}
            if not enabled:
                status = "Disabled"
            elif data.get("status") in (
                "Unavailable",
                "Verification unavailable",
                "Unreadable",
            ):
                status = "Unavailable"
        except Exception:
            status = "Failed"
            data = {}
        modules.append(
            dict(
                id=key,
                version=VERSION,
                status=status,
                quality=quality if data else "No usable output",
                limitations=limit,
                reference=REFERENCES[ref],
                visualizations=visuals if data else [],
                measurements=key,
            )
        )
        return data

    meta = run(
        "metadata",
        lambda: inspect_file(src, raw, extension),
        0,
        "Context",
        "Editable fields",
        [],
    ) or dict(fields={}, status="Unavailable", warnings=[], tables={})
    prov = run(
        "provenance",
        lambda: provenance(raw, src.format),
        0,
        "Embedded manifest",
        "Offline trust checks only",
        [],
    ) or dict(status="Unavailable", actions=[])
    d = run(
        "detector",
        lambda: detector.predict(session, im),
        5,
        "Uncalibrated",
        "Domain shift",
        [],
        True,
        models in ("both", "swin"),
    )
    v = run(
        "vit",
        lambda: vit.predict(secondary, im),
        6,
        "Uncalibrated",
        "CIFAKE domain shift",
        [],
        True,
        models in ("both", "vit"),
    )

    def empty(model, index):
        return dict(
            model=model.MODEL,
            revision=model.REV,
            status="Unavailable",
            limitation="Disabled in configuration."
            if modules[index]["status"] == "Disabled"
            else "Machine learning analysis unavailable — validated model weights have not been configured.",
        )

    d = d or empty(detector, 2)
    v = v or empty(vit, 3)
    for model in [d, v]:
        if model["status"] == "Unavailable" and not model["limitation"].startswith(
            "Disabled"
        ):
            model["limitation"] = (
                "Machine learning analysis unavailable — validated model weights have not been configured."
            )
    grid = run(
        "forensic",
        lambda: forensic(im) if min(im.size) * 512 / max(im.size) >= 16 else {},
        1,
        "Descriptive",
        "Working resolution, blur leakage",
        ["spectrum", "noise", "map"],
    )
    if not grid and modules[-1]["status"] != "Failed":
        modules[-1].update(
            status="Insufficient evidence", quality="Insufficient spatial support"
        )
    try:
        rgb, a, r = signals.inputs(im)
    except Exception:
        rgb = a = r = None
    stats = run(
        "statistics",
        lambda: signals.statistics(rgb, a, r),
        3,
        "Descriptive",
        "Luminance is processed, not raw sensor data",
        ["gradient", "histograms"],
    )
    freq = run(
        "spectral",
        lambda: signals.spectral(a),
        1,
        "Descriptive",
        "Edges affect spectral energy",
        ["psd", "wavelet"],
    )
    comp = run(
        "block",
        lambda: signals.compression(src),
        2,
        "Grid diagnostics",
        "Decoded coefficients mix scene structure and encoding",
        ["dct"],
    )
    region = run(
        "regions",
        lambda: signals.regions(a, r, patch),
        3,
        "Experimental JIPCA",
        "Overlapping patches are dependent. No edit localization claim.",
        ["overlay", "maps"],
        True,
    )
    for mod in modules:
        if a is None and mod["id"] in ("statistics", "spectral", "regions"):
            mod.update(
                status="Insufficient evidence", quality="Insufficient spatial support"
            )
    return dict(
        **fuse(d, meta, prov, grid, v),
        metadata=meta,
        provenance=prov,
        detector=d,
        vit=v,
        forensic=grid,
        statistics=stats,
        spectral=freq,
        block=comp,
        regions=region,
        modules=modules,
        id=str(uuid.uuid4()),
        timestamp=datetime.now(timezone.utc).isoformat(),
        version=VERSION,
        sha256=digest(raw),
        originalSha256=original,
        configuration=dict(transform=kind or "Original", models=models, patch=patch),
        references=REFERENCES,
        image=preview(im),
    )
