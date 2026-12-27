#!/usr/bin/env python3
"""Render original 3D item models (Blockbench JSON) into flat 64x64 item icons."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = Path("/tmp/av-old/src/main/resources/assets")
OUT = ROOT / "tools" / "original_icons"
ICON = 64
SS = 2
W = ICON * SS
MARGIN = 7 * SS


def find_asset(ns: str, folder: str, path: str) -> Path | None:
    p = SRC / ns / folder / f"{path}.json"
    if p.exists():
        return p
    if ns == "minecraft":
        # No vanilla model json locally; models without own geometry stay flat.
        return None
    return None


def resolve_model(model_id: str) -> dict:
    ns, _, path = model_id.partition(":")
    if not path:
        ns, path = "minecraft", ns
    p = find_asset(ns, "models", path)
    if not p:
        return {"textures": {}, "elements": []}
    d = json.loads(p.read_text(encoding="utf-8-sig"))
    parent = d.get("parent")
    base = resolve_model(parent) if parent else {"textures": {}, "elements": []}
    textures = dict(base.get("textures", {}))
    textures.update(d.get("textures", {}))
    elements = d.get("elements", base.get("elements", []))
    display = dict(base.get("display", {}))
    display.update(d.get("display", {}))
    return {
        "textures": textures,
        "elements": elements,
        "texture_size": d.get("texture_size", base.get("texture_size")),
        "display": display,
    }


def resolve_texture(key: str, textures: dict) -> str:
    seen = set()
    while key.startswith("#") and key not in seen:
        seen.add(key)
        key = textures.get(key[1:], "")
    return key


def load_texture(loc: str) -> Image.Image | None:
    if not loc or ":" not in loc:
        return None
    ns, path = loc.split(":", 1)
    p = SRC / ns / "textures" / f"{path}.png"
    if not p.exists():
        return None
    return Image.open(p).convert("RGBA")


def rotation_matrix(axis: str, deg: float) -> np.ndarray:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if axis == "x":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], dtype=float)
    if axis == "y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], dtype=float)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=float)


def face_quads(el: dict) -> list[tuple[np.ndarray, np.ndarray, str]]:
    """Return (four CCW-outward corners, four uv coordinates (0..16), texture key)."""
    x1, y1, z1 = el["from"]
    x2, y2, z2 = el["to"]
    x1, x2 = sorted((float(x1), float(x2)))
    y1, y2 = sorted((float(y1), float(y2)))
    z1, z2 = sorted((float(z1), float(z2)))
    # Top-left, top-right, bottom-right, bottom-left seen from outside.
    face_points = {
        "south": [(x2, y2, z2), (x1, y2, z2), (x1, y1, z2), (x2, y1, z2)],
        "north": [(x1, y2, z1), (x2, y2, z1), (x2, y1, z1), (x1, y1, z1)],
        "east": [(x2, y2, z2), (x2, y2, z1), (x2, y1, z1), (x2, y1, z2)],
        "west": [(x1, y2, z1), (x1, y2, z2), (x1, y1, z2), (x1, y1, z1)],
        "up": [(x1, y2, z1), (x2, y2, z1), (x2, y2, z2), (x1, y2, z2)],
        "down": [(x1, y1, z2), (x2, y1, z2), (x2, y1, z1), (x1, y1, z1)],
    }
    # Default UVs (Minecraft box unwrap) if face omitted uv.
    w, h, d = x2 - x1, y2 - y1, z2 - z1
    defaults = {
        "south": [d, d, d + w, d + h],
        "north": [d + w + d, d, d + 2 * w + d, d + h],
        "east": [d + w, d, d + w + d, d + h],
        "west": [0, d, d, d + h],
        "up": [d, 0, d + w, d],
        "down": [d + w, 0, d + 2 * w, d],
    }
    rot = el.get("rotation")
    out = []
    for name, pts in face_points.items():
        f = el.get("faces", {}).get(name)
        if not f:
            continue
        uv = f.get("uv", defaults[name])
        p = np.array(pts, dtype=float)
        if rot:
            origin = np.array(rot.get("origin", [8, 8, 8]), dtype=float)
            m = rotation_matrix(rot.get("axis", "y"), float(rot.get("angle", 0)))
            p = (p - origin) @ m.T + origin
        u1, v1, u2, v2 = (float(x) for x in uv)
        corners = np.array([[u1, v1], [u2, v1], [u2, v2], [u1, v2]], dtype=float)
        out.append((p, corners, f.get("texture", "")))
    return out


def render_item(model: dict) -> Image.Image | None:
    textures = model.get("textures", {})
    elements = model.get("elements") or []
    if not elements:
        return None
    faces = []
    tex_cache: dict[str, Image.Image | None] = {}
    fallback_key = next(
        (v for k, v in textures.items() if k not in ("particle", "missing") and isinstance(v, str)),
        "",
    )
    gui_rot = model.get("display", {}).get("gui", {}).get("rotation")
    gmat = None
    if gui_rot:
        rx, ry, rz = (float(v) for v in gui_rot)
        gmat = rotation_matrix("z", rz) @ rotation_matrix("y", ry) @ rotation_matrix("x", rx)
    for el in elements:
        for pts, uv, tkey in face_quads(el):
            if gmat is not None:
                pts = (pts - 8.0) @ gmat.T + 8.0
            loc = resolve_texture(tkey, textures)
            if not loc or ":" not in loc:
                loc = resolve_texture(fallback_key, textures)
            if not loc:
                continue
            if loc not in tex_cache:
                tex_cache[loc] = load_texture(loc)
            tex = tex_cache[loc]
            if tex is None:
                continue
            normal = np.cross(pts[1] - pts[0], pts[3] - pts[0])
            nlen = np.linalg.norm(normal)
            if nlen > 1e-8:
                normal = normal / nlen
            faces.append((pts, uv, tex, normal))
    if not faces:
        return None

    cam = np.array([0.48, 0.62, 1.0], dtype=float)
    cam /= np.linalg.norm(cam)
    right = np.cross([0.0, 1.0, 0.0], cam)
    right /= np.linalg.norm(right)
    up = np.cross(cam, right)
    up /= np.linalg.norm(up)

    all_pts = np.concatenate([f[0] for f in faces], axis=0)
    proj_x = (all_pts - 8.0) @ right
    proj_y = -((all_pts - 8.0) @ up)
    minx, maxx = proj_x.min(), proj_x.max()
    miny, maxy = proj_y.min(), proj_y.max()
    span = max(maxx - minx, maxy - miny, 1e-6)
    scale = (W - 2 * MARGIN) / span
    ox = (W - (maxx - minx) * scale) / 2 - minx * scale
    oy = (W - (maxy - miny) * scale) / 2 - miny * scale

    canvas = np.zeros((W, W, 4), dtype=np.uint8)
    depth = np.full((W, W), -1e9, dtype=float)
    light = np.array([0.25, 0.82, 0.52], dtype=float)
    light /= np.linalg.norm(light)

    for pts, uv, tex, normal in faces:
        shade = 0.62 + 0.38 * max(0.0, float(normal @ light))
        if normal[1] < -0.5:
            shade *= 0.72
        sx = ((pts - 8.0) @ right) * scale + ox
        sy = (-((pts - 8.0) @ up)) * scale + oy
        sz = (pts - 8.0) @ cam
        tex_arr = np.asarray(tex)
        th, tw = tex_arr.shape[:2]
        # Texture pixel coordinate for each corner: uv is 0..16 over the texture.
        tu = uv[:, 0] / 16.0 * tw
        tv = uv[:, 1] / 16.0 * th
        for tri in ((0, 1, 2), (0, 2, 3)):
            a, b, c = tri
            x0, x1, x2 = sx[a], sx[b], sx[c]
            y0, y1, y2 = sy[a], sy[b], sy[c]
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-8:
                continue
            xmin = max(0, int(math.floor(min(x0, x1, x2))))
            xmax = min(W - 1, int(math.ceil(max(x0, x1, x2))))
            ymin = max(0, int(math.floor(min(y0, y1, y2))))
            ymax = min(W - 1, int(math.ceil(max(y0, y1, y2))))
            if xmax < xmin or ymax < ymin:
                continue
            yy, xx = np.mgrid[ymin : ymax + 1, xmin : xmax + 1]
            px = xx + 0.5
            py = yy + 0.5
            w0 = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / den
            w1 = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / den
            w2 = 1.0 - w0 - w1
            mask = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not mask.any():
                continue
            z = w0 * sz[a] + w1 * sz[b] + w2 * sz[c]
            sub_depth = depth[ymin : ymax + 1, xmin : xmax + 1]
            mask &= z > sub_depth
            if not mask.any():
                continue
            u = w0 * tu[a] + w1 * tu[b] + w2 * tu[c]
            v = w0 * tv[a] + w1 * tv[b] + w2 * tv[c]
            txi = np.clip(u.astype(int), 0, tw - 1)
            tyi = np.clip(v.astype(int), 0, th - 1)
            rgba = tex_arr[tyi, txi]
            mask &= rgba[:, :, 3] > 8
            if not mask.any():
                continue
            sub_depth[mask] = z[mask]
            sub_canvas = canvas[ymin : ymax + 1, xmin : xmax + 1]
            shaded = rgba.astype(float)
            shaded[:, :, :3] *= shade
            sub_canvas[mask] = np.clip(shaded[mask], 0, 255).astype(np.uint8)

    out = Image.fromarray(canvas, "RGBA").resize((ICON, ICON), Image.Resampling.LANCZOS)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    render_item({})


if __name__ == "__main__":
    main()