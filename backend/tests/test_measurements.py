import hashlib
from io import BytesIO

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend import main, signals
from backend.evidence import fuse
from benchmarks.evaluation import metric

client = TestClient(main.app)


def sample():
    out = BytesIO()
    Image.new("RGB", (96, 64), "gray").save(out, "PNG")
    return out.getvalue()


def test_integrity():
    raw = sample()
    res = client.post(
        "/api/v1/analyses?models=none&ext=jpg",
        content=raw,
        headers={"content-type": "image/png"},
    )
    data = res.json()
    assert data["sha256"] == hashlib.sha256(raw).hexdigest() == data["originalSha256"]
    assert data["metadata"]["warnings"] and data["statistics"]["variance"] == 0
    assert data["regions"]["peak"] == 0 and data["modules"][2]["status"] == "Disabled"
    assert res.headers["cache-control"] == "no-store"
    assert (
        client.post(
            "/api/v1/analyses", content=raw, headers={"content-type": "image/jpeg"}
        ).status_code
        == 415
    )
    assert (
        client.post(
            "/api/v1/analyses", content=raw, headers={"origin": "https://other.invalid"}
        ).status_code
        == 403
    )


def test_signals():
    a = np.arange(64 * 64).reshape(64, 64) % 251
    assert sum(np.sum(x * x) for x in signals.haar(a)) == pytest.approx((a * a).sum())
    stripe = np.tile(np.arange(64) % 2, (64, 1))
    assert signals.spectral(stripe)["anisotropy"] == pytest.approx(1)
    assert signals.corr(stripe[:, 1:], stripe[:, :-1]) == -1
    assert signals.corr(a, a) == 1 and signals.corr(a, a * 0) is None


def test_isolation(monkeypatch):
    def fail(*args):
        raise ValueError

    monkeypatch.setattr(signals, "spectral", fail)
    r = main.analyze(sample(), models="none")
    assert r.spectral == {} and r.modules[6]["status"] == "Failed" and r.regions


def test_examples():
    def case(s, v, actions, status):
        def model(score):
            return dict(score=score, status="Available", limitation="test")

        return fuse(
            model(s),
            dict(fields={}, status="test"),
            dict(status=status, actions=actions),
            {},
            model(v),
        )

    assert case(0.996, 0.587, [], "No embedded credentials")["title"] == "Inconclusive"
    assert (
        case(
            0.955,
            0.661,
            ["c2pa.created trainedAlgorithmicMedia"],
            "Valid · trust unconfirmed",
        )["title"]
        == "Some evidence of AI generation"
    )
    assert (
        case(
            0.955,
            0.661,
            ["c2pa.created trainedAlgorithmicMedia"],
            "Verification failed",
        )["title"]
        == "Inconclusive"
    )
    assert (
        case(
            0.955, 0.661, ["c2pa.created trainedAlgorithmicMedia"], "Verified · trusted"
        )["decision"]
        == "AI"
    )


def test_metrics():
    result = metric([0, 1, 1, 0], [0.1, 0.9, 0.7, 0.3])
    assert result["accuracy"] == result["auc"] == result["prAuc"] == 1
    assert result["brier"] == pytest.approx(0.05)
    assert metric([0, 1], [0.5, 0.5])["auc"] == 0.5


def test_limit(monkeypatch):
    import time
    from collections import deque

    monkeypatch.setattr(main, "recent", deque([time.monotonic()] * 60))
    assert client.post("/api/v1/analyses", content=sample()).status_code == 429


def test_regional_maps_and_widths():
    r = main.analyze(sample(), models="none")
    assert set(r.regions["maps"]) == {"entropy", "variance", "energy", "gradient"}
    assert all(p["variance"] == p["deviation"] == 0 for p in r.regions["patches"])
    buf = BytesIO()
    Image.new("RGB", (3000, 32)).save(buf, "PNG")
    r = main.analyze(buf.getvalue(), models="none")
    assert (
        not r.forensic
        and not r.regions
        and r.block
        and r.modules[-1]["status"] == "Insufficient evidence"
    )


def test_measured_derivative():
    raw = sample()
    r = main.analyze(raw, "Matched", "none")
    assert r.sha256 != r.originalSha256 == hashlib.sha256(raw).hexdigest()
    assert r.size == [256, 256] and r.format == "JPEG"


def test_malformed_and_animation():
    buf = BytesIO()
    Image.new("RGB", (64, 64)).save(
        buf, "PNG", save_all=True, append_images=[Image.new("RGB", (64, 64), "white")]
    )
    assert client.post("/api/v1/analyses", content=buf.getvalue()).status_code == 422
    assert (
        client.post("/api/v1/analyses?models=unknown", content=sample()).status_code
        == 422
    )
    assert (
        client.get("/health", headers={"host": "untrusted.invalid"}).status_code == 400
    )


def test_manifest_validation(tmp_path):
    import json

    from benchmarks.dataset import read_manifest

    rows = read_manifest(main.root / "dataset.json")
    assert len(rows) == 7
    path = tmp_path / "bad.json"
    path.write_text(json.dumps([{**rows[0], "file": "../unknown.png"}]))
    with pytest.raises(ValueError, match="local file"):
        read_manifest(path)
    (tmp_path / "x.png").write_bytes(sample())
    item = {**rows[0], "file": "x.png", "sha256": hashlib.sha256(sample()).hexdigest()}
    path.write_text(json.dumps([item, item]))
    with pytest.raises(ValueError, match="duplicate"):
        read_manifest(path)
    path.write_text(json.dumps([item, {**item, "fold": 1}]))
    with pytest.raises(ValueError, match="overlap"):
        read_manifest(path)
