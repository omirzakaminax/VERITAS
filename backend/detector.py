import hashlib
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MODEL = "Organika/sdxl-detector"
REV = "b37fede8562cb72b89ec201c0987f96ba21b518a"
SHA = "966487e0b8e43d35c803e7e6b794fb7164b1d9e23329388773a55f2b2bd4d1e4"
FILE = ROOT / "model.onnx"


def check(file):
    with file.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Weight checksum mismatch")


def load():
    try:
        import onnxruntime as ort

        ort.disable_telemetry_events()

        check(FILE)
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 3
        return ort.InferenceSession(str(FILE), opts, providers=["CPUExecutionProvider"])
    except Exception as exc:
        print("Detector unavailable:", type(exc).__name__)
        return None


def predict(session, im):
    base = dict(
        model=MODEL,
        revision=REV,
        status="Unavailable",
        limitation="SDXL fine-tune. Other generators, edits and compression may shift scores.",
    )
    if session is None:
        return base
    try:
        t = perf_counter()
        rgb = np.asarray(im.resize((224, 224), Image.Resampling.BICUBIC)) / 255
        x = (
            ((rgb - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225])
            .transpose(2, 0, 1)[None]
            .astype("float32")
        )
        logits = (
            session.run(None, {session.get_inputs()[0].name: x})[0]
            .reshape(2)
            .astype(float)
        )
        if not np.isfinite(logits).all():
            return base
        exp = np.exp(logits - logits.max())
        score = float(exp[0] / exp.sum())
        return {
            **base,
            "status": "Available",
            "logits": logits.tolist(),
            "score": score,
            "label": "artificial" if score >= 0.5 else "human",
            "ms": round((perf_counter() - t) * 1000, 1),
        }
    except Exception:
        return base


if __name__ == "__main__":
    import urllib.request

    if not FILE.exists():
        tmp = FILE.with_suffix(".part")
        urllib.request.urlretrieve(
            f"https://huggingface.co/{MODEL}/resolve/{REV}/onnx/model.onnx", tmp
        )
        check(tmp)
        tmp.replace(FILE)
    check(FILE)
    print("Verified", MODEL, REV)
