"""Descriptive, bounded numerical measurements. No origin decisions."""

import numpy as np
from PIL import Image
from scipy.fft import dctn
from scipy.ndimage import gaussian_filter

from .evidence import preview


def corr(x: np.ndarray, y: np.ndarray) -> float | None:
    x = x.ravel() - x.mean()
    y = y.ravel() - y.mean()
    denom = np.sqrt(np.sum(x * x) * np.sum(y * y))
    return round(float(np.sum(x * y) / denom), 5) if denom > 1e-10 else None


def raster(x: np.ndarray) -> str:
    a = np.abs(x)
    return preview(Image.fromarray(np.uint8(255 * a / max(1e-10, a.max()))))


def blocks(a: np.ndarray) -> np.ndarray:
    h, w = a.shape
    return (
        a[: h // 8 * 8, : w // 8 * 8]
        .reshape(h // 8, 8, w // 8, 8)
        .transpose(0, 2, 1, 3)
    )


def compression(im: Image.Image) -> dict:
    # Native-resolution top-left crop, preserving the JPEG grid.
    a = np.asarray(
        im.crop((0, 0, min(1024, im.width), min(1024, im.height))).convert("L"), float
    )
    d = dctn(blocks(a) - 128, axes=(-2, -1), norm="ortho")
    ac = d.reshape(-1, 64)[:, 1:]
    gaps = []
    for x in (a, a.T):
        diff = abs(np.diff(x, axis=1))
        mask = np.arange(1, x.shape[1]) % 8 == 0
        gaps.append(float(diff[:, mask].mean() - diff[:, ~mask].mean()))
    return dict(
        grid=list(a.shape[::-1]),
        boundaryExcess=gaps,
        acRms=float(np.sqrt(np.mean(ac**2))),
        acHistogram=np.histogram(ac, 32, (-1024, 1024))[0].tolist(),
        dct=raster(np.log1p(abs(d).mean((0, 1))).repeat(24, 0).repeat(24, 1)),
    )


def haar(x: np.ndarray) -> tuple:
    y = x[: x.shape[0] // 2 * 2, : x.shape[1] // 2 * 2]
    a, b, c, d = y[::2, ::2], y[::2, 1::2], y[1::2, ::2], y[1::2, 1::2]
    return (
        (a + b + c + d) / 2,
        (a - b + c - d) / 2,
        (a + b - c - d) / 2,
        (a - b - c + d) / 2,
    )


def spectral(x: np.ndarray) -> dict:
    fy, fx = [np.fft.fftfreq(n) for n in x.shape]
    radius = np.hypot(fy[:, None], fx)
    power = abs(np.fft.fft2(x - x.mean())) ** 2 / x.size
    power[0, 0] = 0
    bins = np.linspace(0, 0.71, 33)
    mean = np.histogram(radius, bins, weights=power)[0] / np.maximum(
        1, np.histogram(radius, bins)[0]
    )
    mids = (bins[:-1] + bins[1:]) / 2
    sel = (mids >= 0.05) & (mids <= 0.45) & (mean > 1e-10)
    angular = abs(np.sum(power * np.exp(2j * np.arctan2(fy[:, None], fx))))
    low, *bands = haar(x)
    return dict(
        psd=mean.tolist(),
        slope=float(np.polyfit(np.log(mids[sel]), np.log(mean[sel]), 1)[0])
        if sel.sum() > 2
        else None,
        anisotropy=float(angular / power.sum()) if power.sum() else None,
        wavelet=[raster(b) for b in bands],
        detailEnergy=[float(np.mean(b * b)) for b in bands + list(haar(low)[1:])],
    )


def pairs(x: np.ndarray) -> list:
    return [corr(x[:, :, a], x[:, :, b]) for a, b in [(0, 1), (0, 2), (1, 2)]]


def statistics(rgb: np.ndarray, a: np.ndarray, r: np.ndarray) -> dict:
    grad = np.hypot(*np.gradient(a))
    z = (a - a.mean()) / (a.std() or 1)
    bands = []
    for i in range(8):
        sub = r[(a >= 32 * i) & (a < 32 * (i + 1))]
        bands.append(float(sub.var()) if sub.size > 1 else None)
    return dict(
        histograms=[
            np.histogram(c, 64, (0, 256))[0].tolist() for c in rgb.transpose(2, 0, 1)
        ],
        rgbStd=rgb.std((0, 1)).tolist(),
        variance=float(a.var()),
        skew=float((z**3).mean()),
        kurtosis=float((z**4).mean()) if a.std() else None,
        correlations=pairs(rgb),
        residualCorrelations=pairs(rgb - gaussian_filter(rgb, (1.2, 1.2, 0))),
        lags=[corr(a[:, i:], a[:, :-i]) for i in range(1, 9)],
        gradient=raster(grad),
        edgeDensity=float((grad > 20).mean()),
        gradientHistogram=np.histogram(grad, 32, (0, 365))[0].tolist(),
        residualHistogram=np.histogram(r, 64, (-256, 256))[0].tolist(),
        brightnessVariance=bands,
        residualVariance=float(r.var()),
        residualLag=corr(r[:, 1:], r[:, :-1]),
        scaleVariance=[
            float((a - gaussian_filter(a, s)).var()) for s in [0.6, 1.2, 2.4]
        ],
    )


def regions(a: np.ndarray, r: np.ndarray, patch: int) -> dict:
    h, w = a.shape
    records = []
    grad = np.hypot(*np.gradient(a))
    output = np.zeros_like(a)
    weights = np.zeros_like(a)

    def starts(n, k):
        return sorted(set(range(0, n - k + 1, k // 2)) | {n - k})

    for k in sorted(set(min(h, w, value) for value in [patch, patch * 2])):
        for y in starts(h, k):
            for x in starts(w, k):
                sl = np.s_[y : y + k, x : x + k]
                hist = np.bincount((a[sl].ravel() / 8).astype(int), minlength=32) / k**2
                hist = hist[hist > 0]
                records.append(
                    dict(
                        x=x,
                        y=y,
                        k=k,
                        mean=float(a[sl].mean()),
                        variance=float(a[sl].var()),
                        entropy=float(-np.sum(hist * np.log2(hist))),
                        energy=float(r[sl].var()),
                        gradient=float(grad[sl].mean()),
                        detail=float(np.mean(haar(a[sl])[3] ** 2)),
                    )
                )
    for k in set(p["k"] for p in records):
        group = [p for p in records if p["k"] == k]
        values = np.array(
            [[p[n] for n in ("entropy", "gradient", "energy", "detail")] for p in group]
        )
        deviations = abs(values - np.median(values, 0))
        scores = np.mean(deviations / np.maximum(values.std(0), 1e-8), 1)
        for p, v in zip(group, scores):
            p["deviation"] = float(v)
            y, x = p["y"], p["x"]
            output[y : y + k, x : x + k] += v
            weights[y : y + k, x : x + k] += 1
    maps = {}
    for name in ("entropy", "energy", "gradient", "variance"):
        field = np.zeros_like(a)
        for patch_data in records:
            x, y, k = patch_data["x"], patch_data["y"], patch_data["k"]
            field[y : y + k, x : x + k] += patch_data[name]
        maps[name] = raster(field / weights)
    output /= weights
    heat = np.clip(output / 3, 0, 1)
    overlay = Image.fromarray(
        np.uint8(np.stack([255 * heat, 175 * heat, 35 * heat, 220 * heat], 2))
    )

    def relation(field, other):
        return corr(*[np.array([p[key] for p in records]) for key in [field, other]])

    return dict(
        maps=maps,
        overlay=preview(overlay),
        patches=records,
        peak=float(output.max()),
        joint=dict(
            brightnessNoise=relation("mean", "energy"),
            textureNoise=relation("entropy", "energy"),
            gradientDetail=relation("gradient", "detail"),
            stationarity=float(np.std([p["energy"] for p in records])),
        ),
    )


def inputs(im: Image.Image) -> tuple:
    small = im.copy()
    small.thumbnail((512, 512))
    if min(small.size) < 16:
        raise ValueError("Too narrow for spatial analysis")
    rgb = np.asarray(small, dtype=float)
    a = np.asarray(small.convert("L"), dtype=float)
    return rgb, a, a - gaussian_filter(a, 1.2)
