"""CPU forward pass for the pinned ViT-B/16 checkpoint (inference only)."""

import hashlib
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image
from safetensors.numpy import load_file
from scipy.special import erf, softmax
from threadpoolctl import threadpool_limits

threadpool_limits(limits=2, user_api="blas")
FILE = Path(__file__).resolve().parents[1] / "model.safetensors"
SHA = "4f5d0d4e8e6475faccca9385a2869648bb1f18d3f64c0239ad2bca909d3adc50"
MODEL = "dima806/ai_vs_real_image_detection"
REV = "5d647683672ffd0080441f4e8b4345934c44cc61"


def check(file):
    with file.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("ViT checksum mismatch")


def load():
    try:
        check(FILE)
        return load_file(FILE)
    except Exception as e:
        print("ViT unavailable:", type(e).__name__)
        return None


def forward(w, im):
    def linear(x, name):
        return x @ w[name + ".weight"].reshape(-1, x.shape[-1]).T + w[name + ".bias"]

    def norm(x, name):
        z = x - x.mean(-1, keepdims=True)
        return (
            z / np.sqrt((z * z).mean(-1, keepdims=True) + 1e-12) * w[name + ".weight"]
            + w[name + ".bias"]
        )

    rgb = (
        np.asarray(im.resize((224, 224), Image.Resampling.BILINEAR), dtype=np.float32)
        / 127.5
        - 1
    )
    # Flatten patches in the checkpoint convolution's C,H,W order.
    patches = rgb.reshape(14, 16, 14, 16, 3).transpose(0, 2, 4, 1, 3).reshape(196, -1)
    tokens = linear(patches, "vit.embeddings.patch_embeddings.projection")
    x = (
        np.concatenate((w["vit.embeddings.cls_token"][0], tokens))
        + w["vit.embeddings.position_embeddings"][0]
    )
    for layer in range(12):
        k = f"vit.encoder.layer.{layer}."
        h = norm(x, k + "layernorm_before")
        q, key, v = [
            linear(h, k + "attention.attention." + n)
            .reshape(197, 12, 64)
            .transpose(1, 0, 2)
            for n in ("query", "key", "value")
        ]
        heads = softmax((q @ key.transpose(0, 2, 1)) / 8, axis=-1) @ v
        x += linear(
            heads.transpose(1, 0, 2).reshape(197, 768), k + "attention.output.dense"
        )
        z = linear(norm(x, k + "layernorm_after"), k + "intermediate.dense")
        x += linear(0.5 * z * (1 + erf(z / 1.41421356237)), k + "output.dense")
    return linear(norm(x[:1], "vit.layernorm"), "classifier")[0]


def predict(w, im):
    base = dict(
        model=MODEL,
        revision=REV,
        status="Unavailable",
        limitation="CIFAKE-based ViT. Training data predates recent generators. Uncalibrated.",
    )
    if w is None:
        return base
    try:
        start = perf_counter()
        logits = forward(w, im)
        if not np.isfinite(logits).all():
            return base
        s = float(softmax(logits)[1])
        return {
            **base,
            "status": "Available",
            "score": s,
            "label": "FAKE" if s >= 0.5 else "REAL",
            "logits": logits.tolist(),
            "ms": round(1000 * (perf_counter() - start), 1),
        }
    except Exception:
        return base


if __name__ == "__main__":
    import urllib.request

    if not FILE.exists():
        tmp = FILE.with_suffix(".vit.part")
        urllib.request.urlretrieve(
            f"https://huggingface.co/{MODEL}/resolve/{REV}/model.safetensors", tmp
        )
        check(tmp)
        tmp.replace(FILE)
    check(FILE)
    print("Verified", MODEL, REV)
