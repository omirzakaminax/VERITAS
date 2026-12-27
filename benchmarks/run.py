import json
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

from backend import main
from backend.main import analyze, root

from .dataset import read_manifest
from .evaluation import grouped, metric

manifest = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else root / "dataset.json"
entries = read_manifest(manifest)
output = (
    manifest.with_name("evaluation.json")
    if len(sys.argv) > 1
    else root / "benchmarks/results.json"
)
if output == manifest:
    raise ValueError("Choose a different manifest name")
if main.session is None or main.secondary is None:
    raise RuntimeError("Install both model weights for the baseline experiment")
groups = {
    "noise": ["variance", "lag"],
    "frequency": ["high", "slope"],
    "metadata": ["tagCount"],
    "local": ["stationarity", "brightnessNoise", "gradientDetail", "textureNoise"],
}
groups["concat"] = groups["noise"] + groups["frequency"]
groups["joint"] = groups["concat"] + groups["local"]
result = {}
for kind in [
    None,
    "Matched",
    "JPEG",
    "Resize",
    "Crop",
    "Re-encode",
    "Strip",
    "Contrast",
    "Sharpen",
    "Blur",
    "Denoise",
    "Noise",
]:
    rows = []
    for entry in entries:
        file = entry["file"]
        r = analyze((manifest.parent / file).read_bytes(), kind)
        source, fold = entry.get("family") or entry["label"], int(entry["fold"])
        features = dict(
            variance=r.statistics["residualVariance"],
            lag=r.statistics["residualLag"],
            high=r.forensic["high"],
            slope=r.spectral["slope"],
            tagCount=len(r.metadata["fields"]),
            **r.regions["joint"],
        )
        if not all(x is not None for x in features.values()):
            raise ValueError(f"Undefined feature for {file}")
        rows.append(
            dict(
                file=Path(file).name,
                source=source,
                fold=fold,
                truth=entry["label"],
                swin=r.detector.score,
                vit=r.vit.score,
                mean=(r.detector.score + r.vit.score) / 2,
                assessment=r.title,
                decision=r.decision,
                features=features,
                ms=r.ms,
                swinMs=r.detector.ms,
                vitMs=r.vit.ms,
                hash=r.sha256,
            )
        )
    for name, keys in groups.items():
        for row, score in zip(rows, grouped(rows, keys)):
            row[name] = score
    summary = {
        name: metric([r["truth"] == "AI" for r in rows], [r[name] for r in rows])
        for name in ["swin", "vit", "mean", *groups]
    }
    result[kind or "Original"] = dict(
        metrics=summary,
        rows=rows,
        abstention=sum(r["decision"] is None for r in rows) / len(rows),
        medianMs=statistics.median(r["ms"] for r in rows),
    )
    print(kind, [(k, round(v["accuracy"], 2)) for k, v in summary.items()], flush=True)
output.write_text(
    json.dumps(
        dict(
            version=r.version,
            completed=datetime.now(timezone.utc).isoformat(),
            groups=groups,
            runs=result,
        ),
        indent=2,
        allow_nan=False,
    )
    + "\n"
)
if sys.platform == "linux":
    import resource

    print(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
