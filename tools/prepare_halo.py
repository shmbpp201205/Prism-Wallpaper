"""Convert the original Kivo OBJ/texture into a small native mesh and top view.

Run with the directory containing Shiroko_Original_Halo.obj and .png.
Only rotates/normalizes existing geometry; no replacement shape is generated.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import struct
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    vertices, uvs, faces = [], [], []
    for line in (args.input / "Shiroko_Original_Halo.obj").read_text().splitlines():
        bits = line.split()
        if not bits:
            continue
        if bits[0] == "v":
            vertices.append(list(map(float, bits[1:4])))
        elif bits[0] == "vt":
            uvs.append(list(map(float, bits[1:3])))
        elif bits[0] == "f":
            polygon = [tuple(int(x) - 1 for x in token.split("/")[:2]) for token in bits[1:]]
            faces.extend((polygon[0], polygon[i], polygon[i+1]) for i in range(1, len(polygon)-1))
    xyz = np.array(vertices, dtype=np.float64)
    center = xyz.mean(axis=0)
    _, _, directions = np.linalg.svd(xyz-center)
    normal = directions[-1]
    right = np.array([1., 0., 0.])
    right -= normal * np.dot(right, normal)
    right /= np.linalg.norm(right)
    up = np.cross(normal, right)
    if up[1] < 0:
        up = -up
        normal = -normal
    flat = np.stack(((xyz-center) @ right, (xyz-center) @ up, (xyz-center) @ normal), axis=1)
    bounds = (flat.min(axis=0) + flat.max(axis=0)) / 2
    flat = (flat-bounds) * (2 / np.ptp(flat[:, 0]))
    packed, indices, unique = [], [], {}
    for face in faces:
        for pair in face:
            if pair not in unique:
                unique[pair] = len(packed)
                packed.append([*flat[pair[0]], uvs[pair[1]][0], 1-uvs[pair[1]][1]])
            indices.append(unique[pair])
    assert len(packed) < 65536
    output = ROOT / "app/assets/halo"
    output.mkdir(parents=True, exist_ok=True)
    data = struct.pack("<III", 0x4F4C4148, len(packed), len(indices))
    data += np.asarray(packed, dtype="<f4").tobytes()
    data += np.asarray(indices, dtype="<u2").tobytes()
    (output / "shiroko.halo").write_bytes(data)
    for suffix in ("obj", "png"):
        shutil.copy2(args.input / ("Shiroko_Original_Halo."+suffix), output)

    # Export the same mesh from directly above for thumbnail use and inspection.
    size = 1024
    result = np.zeros((size, size, 4), dtype=np.uint8)
    depth = np.full((size, size), -np.inf)
    texture = np.asarray(Image.open(output / "Shiroko_Original_Halo.png").convert("RGBA"))
    points = np.asarray(packed)
    screen = np.stack(((points[:, 0]*.46+.5)*size, (.5-points[:, 1]*.46)*size), axis=1)
    for tri in np.array(indices).reshape(-1, 3):
        p = screen[tri]
        lo = np.maximum(np.floor(p.min(axis=0)).astype(int), 0)
        hi = np.minimum(np.ceil(p.max(axis=0)).astype(int)+1, size)
        if np.any(hi <= lo):
            continue
        xx, yy = np.meshgrid(np.arange(lo[0], hi[0])+.5, np.arange(lo[1], hi[1])+.5)
        divisor = (p[1, 1]-p[2, 1])*(p[0, 0]-p[2, 0])+(p[2, 0]-p[1, 0])*(p[0, 1]-p[2, 1])
        if abs(divisor) < 1e-8:
            continue
        a = ((p[1, 1]-p[2, 1])*(xx-p[2, 0])+(p[2, 0]-p[1, 0])*(yy-p[2, 1]))/divisor
        b = ((p[2, 1]-p[0, 1])*(xx-p[2, 0])+(p[0, 0]-p[2, 0])*(yy-p[2, 1]))/divisor
        c = 1-a-b
        z = a*points[tri[0], 2]+b*points[tri[1], 2]+c*points[tri[2], 2]
        region = np.s_[lo[1]:hi[1], lo[0]:hi[0]]
        mask = (a >= -1e-5)&(b >= -1e-5)&(c >= -1e-5)&(z >= depth[region])
        u = a*points[tri[0], 3]+b*points[tri[1], 3]+c*points[tri[2], 3]
        v = a*points[tri[0], 4]+b*points[tri[1], 4]+c*points[tri[2], 4]
        tx = np.clip(np.rint(u*(texture.shape[1]-1)).astype(int), 0, texture.shape[1]-1)
        ty = np.clip(np.rint(v*(texture.shape[0]-1)).astype(int), 0, texture.shape[0]-1)
        result[region][mask] = texture[ty, tx][mask]
        depth[region][mask] = z[mask]
    Image.fromarray(result).resize((512, 512), Image.Resampling.LANCZOS).save(output / "halo-top.png")
    metadata = {
        "page": "https://kivo.wiki/data/character/86?mode=appreciation",
        "observed_urls": [
            "https://static.kivo.wiki/models/Shiroko_Original_Halo/Shiroko_Original_Halo.obj",
            "https://static.kivo.wiki/models/Shiroko_Original_Halo/Shiroko_Original_Halo.png",
        ],
        "retrieved": "2026-12-24",
        "processing": "Original geometry and UVs; rigid rotation to top view, centering and uniform normalization.",
        "vertices": len(packed), "triangles": len(faces),
        "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(output.iterdir()) if p.is_file()},
    }
    (ROOT / "licenses/Kivo光环来源.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), "utf-8")
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
