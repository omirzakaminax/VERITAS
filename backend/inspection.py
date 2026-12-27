import hashlib
import re

from PIL import Image, IptcImagePlugin

from .evidence import metadata


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def inspect_file(src: Image.Image, raw: bytes, extension: str) -> dict:
    data = metadata(src)
    fields = data["fields"]
    warnings = []
    ext = extension.lower().lstrip(".")
    if (
        ext
        and ext
        not in {"JPEG": ("jpeg", "jpg", "jpe"), "PNG": ("png",), "WEBP": ("webp",)}[
            src.format
        ]
    ):
        warnings.append("Filename extension differs from the decoded format.")
    try:
        ex = src.getexif()
        vals = ex.get_ifd(34665)
        for key, label in [
            (42036, "Lens"),
            (37386, "Focal length"),
            (41989, "35mm equivalent"),
            (37377, "Shutter speed"),
        ]:
            if key in vals:
                fields[label] = str(vals[key])
        for tag, value in [(40962, src.width), (40963, src.height)]:
            if vals.get(tag, value) != value:
                warnings.append("EXIF dimensions differ from the encoded raster.")
                break
        if 274 in ex and ex[274] not in range(1, 9):
            warnings.append("Unrecognized EXIF orientation.")
    except Exception:
        warnings.append("Some EXIF fields could not be read.")
    try:
        iptc = IptcImagePlugin.getiptcinfo(src) if src.format == "JPEG" else None
        if iptc:
            fields["IPTC"] = f"{len(iptc)} entries, contents withheld"
    except Exception:
        warnings.append("IPTC parsing unavailable.")
    icc = src.info.get("icc_profile")
    if icc:
        fields["ICC profile"] = f"{len(icc)} bytes"
    if data["camera"] and data["generator"]:
        warnings.append(
            "Both camera and generator-related fields present. Check editing history."
        )
    if len(fields):
        data["status"] = "Fields found"
    data["fields"] = {
        k: re.sub(r"[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]", "", str(v))[:90]
        for k, v in fields.items()
    }
    return dict(
        **data,
        signature=raw[:12].hex(),
        mime=Image.MIME[src.format],
        native=list(src.size),
        warnings=warnings,
        tables=getattr(src, "quantization", {}),
    )
