"""Portable editable drawings. Only embedded PNGs are read, never external files."""
import base64
import io
import json
import math
import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile

from PIL import Image

MAX_BYTES = 64 * 1024 * 1024
MAX_PIXELS = 24_000_000
FIELDS = ("kind", "coords", "color", "width", "fill", "text", "font_size")


def check_shape(row):
    if not isinstance(row, dict) or not all(k in row for k in FIELDS):
        raise ValueError("Incomplete shape")
    kind, coords, color, width, fill, text, size = (row[k] for k in FIELDS)
    if kind not in ("image", "text", "line", "freehand", "rectangle", "ellipse", "arrow"):
        raise ValueError("Unknown shape")
    if not isinstance(coords, list) or len(coords) % 2 or not all(
        type(x) in (int, float) and -100000 <= x <= 100000 and math.isfinite(x) for x in coords
    ):
        raise ValueError("Invalid coordinates")
    expected = 2 if kind in ("image", "text") else 4
    if len(coords) < expected or (kind != "freehand" and len(coords) != expected):
        raise ValueError("Unexpected number of coordinates")
    for value in (color, fill or color):
        if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}|white|black", value):
            raise ValueError("Invalid color")
    if not isinstance(fill, str) or not isinstance(text, str) or "\x00" in text or len(text) > 100000:
        raise ValueError("Invalid text or fill")
    if not all(type(n) is int and 1 <= n <= 512 for n in (width, size)):
        raise ValueError("Invalid width or font size")


def save_project(path, shapes):
    rows = []
    pixels = 0
    for shape in shapes:
        row = {k: getattr(shape, k) for k in FIELDS}
        check_shape(row)
        if shape.kind == "image":
            pixels += shape.image.width * shape.image.height
            if pixels > MAX_PIXELS:
                raise ValueError("Too many image pixels")
            with io.BytesIO() as buf:
                shape.image.save(buf, format="PNG")
                row["png"] = base64.b64encode(buf.getvalue()).decode("ascii")
        rows.append(row)
    data = json.dumps({"version": 1, "shapes": rows}, ensure_ascii=False).encode()
    if len(data) > MAX_BYTES or len(rows) > 20000:
        raise ValueError("Drawing too large for a board file")
    name = None
    try:
        with NamedTemporaryFile(dir=Path(path).parent, delete=False) as tmp:
            name = Path(tmp.name)
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(name, path)
    finally:
        if name is not None:
            name.unlink(missing_ok=True)


def load_project(path):
    with open(path, "rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Drawing exceeds 64 MiB")
    doc = json.loads(data.decode("utf-8"))
    if not isinstance(doc, dict) or doc.get("version") != 1:
        raise ValueError("Unsupported board format")
    rows = doc.get("shapes")
    if not isinstance(rows, list) or len(rows) > 20000:
        raise ValueError("Invalid shape list")
    pixels = 0
    result = []
    for row in rows:
        check_shape(row)
        values = {k: row[k] for k in FIELDS}
        if row["kind"] == "image":
            if not isinstance(row.get("png"), str):
                raise ValueError("Missing embedded image")
            payload = base64.b64decode(row["png"], validate=True)
            with Image.open(io.BytesIO(payload), formats=["PNG"]) as image:
                pixels += image.width * image.height
                if pixels > MAX_PIXELS:
                    raise ValueError("Too many image pixels")
                values["image"] = image.convert("RGBA")
        result.append(values)
    return result
