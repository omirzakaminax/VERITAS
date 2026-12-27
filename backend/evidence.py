import base64
from io import BytesIO

import numpy as np
from PIL import Image, ImageFilter


def preview(im):
    im = im.copy()
    im.thumbnail((700, 520))
    im.info.clear()
    buf = BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def forensic(im):
    im = im.copy()
    im.thumbnail((512, 512))
    gray = im.convert("L")
    a = np.asarray(gray, dtype=float)
    residual = a - np.asarray(gray.filter(ImageFilter.GaussianBlur(1.2)))
    energy = np.array(
        [
            [np.mean(block**2) for block in np.array_split(row, 8, axis=1)]
            for row in np.array_split(residual, 8)
        ]
    )

    def scale(x):
        return Image.fromarray((255 * x / max(float(x.max()), 1e-9)).astype("uint8"))

    y, x = [np.fft.fftshift(np.fft.fftfreq(n)) for n in a.shape]
    r = np.hypot(y[:, None], x)
    power = abs(np.fft.fftshift(np.fft.fft2(a - a.mean()))) ** 2
    power[r == 0] = 0
    total = power.sum()

    def share(mask):
        return round(100 * power[mask].sum() / total, 3) if total else None

    return dict(
        size=list(im.size),
        means=np.asarray(im).mean((0, 1)).round(1).tolist(),
        low=share(r < 0.1),
        high=share(r >= 0.3),
        radial=(
            np.histogram(r, 32, (0, 0.71), weights=power)[0] / (total or 1)
        ).tolist(),
        rms=round(np.sqrt(np.mean(residual**2)), 3),
        tiles=energy.round(3).tolist(),
        variation=round(energy.std(), 3),
        spectrum=preview(scale(np.log1p(power))),
        noise=preview(scale(abs(residual))),
        map=preview(scale(energy).resize(im.size, Image.Resampling.NEAREST)),
    )


def metadata(im):
    fields = {}
    xmp = im.info.get("xmp", b"") or im.info.get("XML:com.adobe.xmp", "")
    try:
        ex = im.getexif()
        values = {**dict(ex), **ex.get_ifd(34665)}
        for tag, key in [
            (271, "Make"),
            (272, "Camera"),
            (305, "Software"),
            (306, "Modified"),
            (36867, "Captured"),
            (274, "Orientation"),
            (33434, "Exposure"),
            (33437, "F-number"),
            (34855, "ISO"),
        ]:
            if tag in values:
                fields[key] = str(values[tag])[:90]
        status = "Fields found" if fields else "No selected fields"
    except Exception:
        status = "Unreadable"
    if "date:create" in im.info:
        fields["Created"] = str(im.info["date:create"])[:50]
        status = "Fields found"
    text = (fields.get("Software", "") + str(xmp[:65536])).lower()
    generator = next(
        (
            s
            for s in ["stable diffusion", "midjourney", "dall-e", "comfyui", "firefly"]
            if s in text
        ),
        None,
    )
    if generator:
        fields["Generator hint"] = generator
    if xmp:
        fields["XMP"] = "Present"
    return dict(
        fields=fields,
        status="Fields found" if fields else status,
        camera=bool(fields.get("Camera")),
        generator=bool(generator),
    )


def provenance(raw, fmt):
    try:
        import c2pa

        settings = c2pa.Settings.from_dict(
            {
                "verify": {
                    "remote_manifest_fetch": False,
                    "ocsp_fetch": False,
                    "verify_after_reading": True,
                    "verify_trust": True,
                }
            }
        )
        with (
            c2pa.Context(settings) as ctx,
            c2pa.Reader("image/" + fmt.lower(), BytesIO(raw), context=ctx) as reader,
        ):
            state = reader.get_validation_state()
            active = (reader.get_validation_results() or {}).get("activeManifest", {})
            codes = {
                key: [i["code"][:100] for i in active.get(key, [])[:40]]
                for key in ("success", "failure", "informational")
            }
            manifest = reader.get_active_manifest() or {}
            agents = [
                str(i.get("name", ""))[:70]
                for i in manifest.get("claim_generator_info", [])[:4]
            ]
            actions = []
            for assertion in (reader.get_active_manifest() or {}).get("assertions", []):
                if assertion.get("label", "").startswith("c2pa.actions"):
                    for a in assertion["data"].get("actions", [])[:20]:
                        source = str(a.get("digitalSourceType", ""))
                        prefix = "http://cv.iptc.org/newscodes/digitalsourcetype/"
                        term = source.removeprefix(prefix)
                        if not source.startswith(prefix) or not term.isalpha():
                            term = "other" if source else ""
                        action = a.get("action")
                        if (
                            isinstance(action, str)
                            and action.startswith("c2pa.")
                            and action[5:].isalpha()
                        ):
                            actions.append(action[:60] + " " + term[:80])
            return dict(
                status={
                    "Trusted": "Verified · trusted",
                    "Valid": "Valid · trust unconfirmed",
                    "Invalid": "Verification failed",
                }.get(state, "Detected · unverified"),
                actions=actions[:40],
                codes=codes,
                claimTools=agents,
            )
    except ImportError:
        return dict(status="Unavailable", actions=[])
    except c2pa.C2paError.ManifestNotFound:
        return dict(status="No embedded credentials", actions=[])
    except Exception:
        return dict(status="Verification unavailable", actions=[])


def fuse(d: dict, m: dict, p: dict, f: dict, v: dict | None = None) -> dict:
    """Model scores describe model behavior. They cannot establish origin."""
    items = []
    flags = []

    def add(source, obs, direction, reliability, status, limit):
        items.append(
            dict(
                id=source.lower(),
                source=source,
                observation=obs,
                direction=direction,
                category=reliability,
                status=status,
                limitations=limit,
                explanation=limit,
            )
        )

    votes = set()
    for name, model in [("Swin", d), ("ViT", v)]:
        if not model:
            continue
        score = model.get("score")
        direction = None if score is None else ("AI" if score >= 0.5 else "photo")
        if direction:
            votes.add(direction)
        add(
            name,
            model.get("label", "No prediction"),
            direction,
            "Uncalibrated",
            model["status"],
            model["limitation"],
        )
    if len(votes) > 1:
        flags.append("The models favor opposite classes.")
    if m.get("camera") and "AI" in votes:
        flags.append("Camera tags coexist with an artificial-class prediction.")
    if m.get("generator") and "photo" in votes:
        flags.append(
            "A generator keyword coexists with a photographic-class prediction."
        )
    declarations = set()
    for action in p["actions"]:
        if action == "c2pa.created trainedAlgorithmicMedia":
            declarations.add("AI")
        if action == "c2pa.created digitalCapture":
            declarations.add("photo")
    trusted = p["status"] == "Verified · trusted"
    valid = trusted or p["status"] == "Valid · trust unconfirmed"
    if valid and declarations and votes - declarations:
        flags.append("A model disagrees with a creation declaration.")
    if len(declarations) > 1:
        flags.append("Multiple creation types are declared.")
    add(
        "Metadata",
        ", ".join(m["fields"]) or m["status"],
        None,
        "Context",
        m["status"],
        "Tags can be rewritten or removed. A tool name cannot identify a generator reliably.",
    )
    add(
        "Provenance",
        p["status"],
        ", ".join(sorted(declarations)) if valid else None,
        "C2PA",
        p["status"],
        "A valid binding connects declarations to bytes. Signer trust and scene truth are separate questions.",
    )
    add(
        "Forensics",
        f"Residual RMS {f['rms']}" if f else "No measurement",
        None,
        "Descriptive",
        "Available" if f else "Unavailable",
        "Texture, compression and sharpening can produce strong residuals.",
    )
    title = "Inconclusive"
    why = "No independently established origin. Detector scores alone cannot distinguish a generated image from a processed photograph reliably."
    decision = None
    if not votes:
        why = "No model prediction is available. Missing evidence is neutral."
    if flags:
        why = "Origin remains unresolved. Review the following conflicts."
    if valid and len(declarations) == 1:
        claim = next(iter(declarations))
        if not trusted:
            why = (
                "The file contains a signed "
                + ("AI creation" if claim == "AI" else "digital capture")
                + " declaration. The signer’s trust is unconfirmed. Check the source before relying on it."
            )
            if claim == "AI" and not flags:
                title = "Some evidence of AI generation"
        elif not flags:
            decision = claim
            title = (
                "Strong evidence of AI generation"
                if claim == "AI"
                else "Evidence consistent with physical camera capture"
            )
            why = (
                "A trusted credential declares "
                + ("AI creation" if claim == "AI" else "digital capture")
                + ". This does not establish scene truth or exclude subsequent edits."
            )
    return dict(
        title=title, why=why, evidence=items, decision=decision, conflicts=flags
    )
