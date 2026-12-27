import asyncio
import json
import os
import time
from collections import deque
from io import BytesIO
from typing import Literal

import numpy as np
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
from pydantic import BaseModel
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import detector, vit
from .inspection import digest
from .pipeline import VERSION, measure

app = FastAPI(title="VERITAS", version=VERSION)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "testserver", "[::1]"],
)
recent = deque()


@app.middleware("http")
async def guard(req: Request, call_next):
    if req.method == "POST":
        if req.headers.get("sec-fetch-site") == "cross-site" or (
            req.headers.get("origin")
            and req.headers["origin"] != str(req.base_url).rstrip("/")
        ):
            return JSONResponse({"detail": "Cross-origin requests are disabled."}, 403)
        now = time.monotonic()
        while recent and recent[0] < now - 60:
            recent.popleft()
        if len(recent) >= 60:
            return JSONResponse({"detail": "Wait before submitting another file."}, 429)
        recent.append(now)
    response = await call_next(req)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    if req.url.path == "/":
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'"
        )
    return response


root = detector.ROOT
session = detector.load()
secondary = vit.load()
limit = int(os.getenv("VERITAS_MAX_MB", "10")) * 1024**2
if not 1 <= limit // 1048576 <= 32:
    raise ValueError("Upload limit must be 1 to 32 MiB")
slots = asyncio.Semaphore(2)
Transform = Literal[
    "JPEG",
    "Resize",
    "Crop",
    "Re-encode",
    "Strip",
    "Blur",
    "Sharpen",
    "Contrast",
    "Noise",
    "Denoise",
    "Matched",
]


class Evidence(BaseModel):
    id: str
    source: str
    observation: str
    direction: str | None
    category: str
    status: str
    limitations: str
    explanation: str


class Prediction(BaseModel):
    model: str
    revision: str
    status: Literal["Available", "Unavailable"]
    limitation: str
    score: float | None = None
    label: str | None = None
    logits: tuple[float, float] | None = None
    ms: float | None = None


class Report(BaseModel):
    id: str
    version: str
    timestamp: str
    configuration: dict
    sha256: str
    originalSha256: str
    statistics: dict
    spectral: dict
    block: dict
    regions: dict
    modules: list[dict]
    conflicts: list[str]
    references: list[str]
    title: str
    why: str
    evidence: list[Evidence]
    decision: str | None
    image: str
    size: list[int]
    format: str
    bytes: int
    compression: str
    detector: Prediction
    vit: Prediction
    metadata: dict
    provenance: dict
    forensic: dict
    ms: float


def signature(raw: bytes):
    if raw.startswith(b"\xff\xd8\xff"):
        return "JPEG"
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "PNG"
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "WEBP"


def decode(raw):
    if not signature(raw):
        raise HTTPException(422, "Invalid image signature.")
    try:
        src = Image.open(BytesIO(raw), formats=["JPEG", "PNG", "WEBP"])
        if (
            min(src.size) < 32
            or max(src.size) > 10000
            or src.width * src.height > 16000000
            or getattr(src, "is_animated", False)
        ):
            raise HTTPException(
                422,
                "Use a still image, 32–10,000 pixels per side, up to 16 megapixels.",
            )
        src.load()
        im = ImageOps.exif_transpose(src).convert("RGB")
        im.info.clear()
        return src, im
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            422, "Cannot decode image. Choose a valid JPEG, PNG or WebP."
        )


def transform(raw, kind):
    _, im = decode(raw)
    w, h = im.size
    if kind == "Resize":
        im = im.resize((max(32, w // 2), max(32, h // 2)), Image.Resampling.LANCZOS)
    if kind == "Crop":
        x, y = min(w // 8, (w - 32) // 2), min(h // 8, (h - 32) // 2)
        im = im.crop((x, y, w - x, h - y))
    if kind == "Re-encode":
        im.thumbnail((1280, 720))
        im = im.convert("RGB").quantize(256).convert("RGB")
    if kind == "Blur":
        im = im.filter(ImageFilter.GaussianBlur(1.5))
    if kind == "Denoise":
        im = im.filter(ImageFilter.MedianFilter(3))
    if kind == "Contrast":
        im = ImageEnhance.Contrast(im).enhance(1.25)
    if kind == "Sharpen":
        im = im.filter(ImageFilter.SHARPEN)
    if kind == "Matched":
        im = ImageOps.fit(im, (256, 256))
    if kind == "Noise":
        rng = np.random.default_rng(42)
        arr = np.array(im)
        for i in range(0, im.height, 128):
            strip = arr[i : i + 128]
            strip[:] = np.clip(np.rint(strip + rng.normal(0, 4, strip.shape)), 0, 255)
        im = Image.fromarray(arr)
    out = BytesIO()
    im.save(
        out,
        "JPEG" if kind in ("JPEG", "Matched") else "PNG",
        quality=85 if kind == "Matched" else 40,
    )
    return out.getvalue()


def analyze(
    raw: bytes, kind=None, models="both", patch=64, extension="", mime=""
) -> Report:
    original = digest(raw)
    if mime and mime != "application/octet-stream":
        actual = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}.get(
            signature(raw)
        )
        if actual != mime:
            raise HTTPException(415, "Image MIME type does not match file signature.")
    start = time.perf_counter()
    if kind:
        raw = transform(raw, kind)
    src, im = decode(raw)
    return Report(
        **measure(
            src,
            im,
            raw,
            original,
            extension if not kind else "",
            kind,
            models,
            patch,
            session,
            secondary,
        ),
        format=src.format,
        compression=(
            f"JPEG · {len(src.quantization)} quantization tables"
            if src.format == "JPEG"
            else "Lossless PNG"
            if src.format == "PNG"
            else "WebP"
        ),
        bytes=len(raw),
        size=list(im.size),
        ms=round(1000 * (time.perf_counter() - start), 1),
    )


@app.get("/api/v1/experiments")
def experiments():
    path = root / "benchmarks/results.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text())


@app.get("/api/v1/methodology")
def methodology():
    return {"text": (root / "docs/research-map.md").read_text(encoding="utf8")}


@app.get("/api/v1/health")
@app.get("/health")
def health():
    return {
        "status": "ok",
        "detector": session is not None,
        "vit": secondary is not None,
    }


@app.get("/api/v1/models")
@app.get("/api/capabilities")
def capabilities():
    return dict(
        **health(),
        maxBytes=limit,
        model=detector.MODEL,
        revision=detector.REV,
        secondaryModel=vit.MODEL,
        secondaryRevision=vit.REV,
        formats=["JPEG", "PNG", "WebP"],
    )


@app.get("/api/samples")
def samples():
    return [
        p.name
        for p in sorted((root / "samples").glob("*"))
        if p.suffix in {".webp", ".png", ".jpg"}
    ]


async def process(req, res, kind=None, models="both", patch=64, ext=""):
    res.headers["Cache-Control"] = "no-store"
    if slots.locked():
        raise HTTPException(503, "Busy. Try again shortly.")
    await slots.acquire()
    task = None
    try:
        async with asyncio.timeout(35):
            raw = bytearray()
            async for chunk in req.stream():
                if len(raw) + len(chunk) > limit:
                    raise HTTPException(413, "File exceeds upload limit.")
                raw.extend(chunk)
            task = asyncio.create_task(
                asyncio.to_thread(
                    analyze,
                    bytes(raw),
                    kind,
                    models,
                    patch,
                    ext,
                    req.headers.get("content-type", "").split(";")[0].lower(),
                )
            )
            task.add_done_callback(lambda _: slots.release())
            return await asyncio.shield(task)
    except TimeoutError:
        raise HTTPException(504, "Analysis timed out.")
    finally:
        if task is None:
            slots.release()


IMAGE_BODY = {
    "requestBody": {
        "required": True,
        "content": {
            k: {"schema": {"type": "string", "format": "binary"}}
            for k in ("image/jpeg", "image/png", "image/webp")
        },
    }
}


@app.post(
    "/api/analyze",
    response_model=Report,
    response_model_exclude_unset=True,
    openapi_extra=IMAGE_BODY,
)
@app.post(
    "/api/v1/analyses",
    response_model=Report,
    response_model_exclude_unset=True,
    openapi_extra=IMAGE_BODY,
)
async def analysis(
    req: Request,
    res: Response,
    models: Literal["both", "swin", "vit", "none"] = "both",
    patch: Literal["32", "64", "128"] = "64",
    ext: str = "",
):
    return await process(req, res, None, models, int(patch), ext[:12])


@app.post(
    "/api/transform",
    response_model=Report,
    response_model_exclude_unset=True,
    openapi_extra=IMAGE_BODY,
)
@app.post(
    "/api/v1/transform",
    response_model=Report,
    response_model_exclude_unset=True,
    openapi_extra=IMAGE_BODY,
)
async def transformed(
    req: Request,
    res: Response,
    kind: Transform,
    models: Literal["both", "swin", "vit", "none"] = "both",
    patch: Literal["32", "64", "128"] = "64",
):
    return await process(req, res, kind, models, int(patch))


app.mount("/samples", StaticFiles(directory=root / "samples"))
if (root / "frontend/dist").exists():
    app.mount("/", StaticFiles(directory=root / "frontend/dist", html=True))
