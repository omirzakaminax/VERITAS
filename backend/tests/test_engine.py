from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend import main
from backend.evidence import fuse

client = TestClient(main.app)
raw = (main.root / "samples/coffee.png").read_bytes()


def post(body=raw, path="/api/analyze"):
    return client.post(path, content=body)


def test_real():
    r = post()
    assert r.status_code == 200
    report = main.Report.model_validate(r.json())
    assert 0 <= report.detector.score <= 1
    assert 0 <= report.vit.score <= 1
    assert len(report.detector.logits) == 2
    assert report.metadata["fields"] == {}
    assert report.provenance["status"] == "No embedded credentials"
    assert abs(sum(report.forensic["radial"]) - 1) < 1e-5
    assert report.forensic["low"] + report.forensic["high"] <= 100


def test_missing(monkeypatch):
    monkeypatch.setattr(main, "session", None)
    monkeypatch.setattr(main, "secondary", None)
    data = post().json()
    assert data["title"] == "Inconclusive"
    assert "score" not in data["detector"]


def test_invalid():
    assert post(b"no").status_code == 422
    assert post(raw[:100]).status_code == 422
    assert post(b"x" * (main.limit + 1)).status_code == 413
    assert post(raw, "/api/transform?kind=X").status_code == 422
    out = BytesIO()
    Image.new("L", (10001, 40)).save(out, "PNG")
    assert post(out.getvalue()).status_code == 422


def test_policy():
    def decide(score, camera=False, action=""):
        return fuse(
            dict(score=score, status="Available", limitation="test"),
            dict(camera=camera, generator=False, fields={}, status="test"),
            dict(status="Verified · trusted", actions=[action]),
            dict(rms=0),
        )["title"]

    assert decide(0.55) == "Inconclusive"
    assert decide(0.91, True) == "Inconclusive"
    assert decide(0.12, False, "c2pa.created trainedAlgorithmicMedia") == "Inconclusive"
    assert decide(0.46, False, "c2pa.created digitalCapture").startswith(
        "Evidence consistent"
    )


@pytest.mark.parametrize("kind", ["JPEG", "Resize", "Crop", "Re-encode", "Strip"])
def test_transform(kind):
    buf = BytesIO()
    im = Image.open(BytesIO(raw))
    ex = Image.Exif()
    ex[272] = "Test camera"
    ex[315] = "Private"
    im.save(buf, "JPEG", exif=ex)
    body = buf.getvalue()
    a = post(body).json()
    assert a["metadata"]["camera"] and "Private" not in str(a["metadata"])
    b = post(body, "/api/transform?kind=" + kind).json()
    assert not b["metadata"]["fields"]
    if kind == "Resize":
        assert b["size"] == [300, 200]
    if kind == "JPEG":
        assert b["format"] == "JPEG"


def test_disagreement():
    r = post((main.root / "samples" / "valley.webp").read_bytes()).json()
    assert r["title"] == "Inconclusive" and r["decision"] is None
    assert r["detector"]["score"] < 0.01 and r["vit"]["score"] > 0.95
    assert len(r["evidence"]) == 5


def test_flat():
    buf = BytesIO()
    Image.new("RGB", (40, 40), "gray").save(buf, "PNG")
    f = post(buf.getvalue()).json()["forensic"]
    assert f["low"] is None and f["high"] is None and f["rms"] == 0


def test_service():
    assert len(client.get("/api/samples").json()) == 7
    assert client.get("/api/capabilities").json()["vit"]
    assert client.get("/health").json()["detector"]
    assert (
        "image/jpeg"
        in client.get("/openapi.json").json()["paths"]["/api/analyze"]["post"][
            "requestBody"
        ]["content"]
    )
