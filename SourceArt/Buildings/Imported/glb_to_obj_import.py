"""Convert the two simple GLB props to OBJ/MTL for Unreal MCP's FBX importer."""

import json
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Imported"
OUT.mkdir(exist_ok=True)
COMPONENTS = {5123: "H", 5125: "I", 5126: "f"}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}


def convert(source):
    raw = source.read_bytes()
    assert raw[:4] == b"glTF"
    json_size = struct.unpack_from("<I", raw, 12)[0]
    data = json.loads(raw[20 : 20 + json_size])
    binary_header = 20 + json_size
    binary_size = struct.unpack_from("<I", raw, binary_header)[0]
    binary = raw[binary_header + 8 : binary_header + 8 + binary_size]
    primitive = data["meshes"][0]["primitives"][0]
    assert primitive.get("mode", 4) == 4

    def values(index):
        accessor = data["accessors"][index]
        view = data["bufferViews"][accessor["bufferView"]]
        kind = accessor["componentType"]
        count = WIDTHS[accessor["type"]]
        fmt = "<" + COMPONENTS[kind] * count
        size = struct.calcsize(fmt)
        stride = view.get("byteStride", size)
        offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        return [struct.unpack_from(fmt, binary, offset + i * stride)
                for i in range(accessor["count"])]

    attrs = primitive["attributes"]
    positions = values(attrs["POSITION"])
    normals = values(attrs["NORMAL"])
    uvs = values(attrs["TEXCOORD_0"])
    indices = [entry[0] for entry in values(primitive["indices"])]
    assert len(indices) % 3 == 0

    name = source.stem
    image = data["images"][0]
    assert image["mimeType"] == "image/png"
    view = data["bufferViews"][image["bufferView"]]
    offset = view["byteOffset"]
    texture_name = name + "_BaseColor.png"
    (OUT / texture_name).write_bytes(binary[offset : offset + view["byteLength"]])

    material_name = name + "_Mat"
    (OUT / (name + ".mtl")).write_text(
        f"newmtl {material_name}\nKd 1 1 1\nmap_Kd {texture_name}\n",
        encoding="utf-8",
    )

    lines = [f"mtllib {name}.mtl", f"o {name}"]
    # glTF uses metres, right-handed Y-up. Unreal uses centimetres, left-handed Z-up.
    for x, y, z in positions:
        lines.append(f"v {100*x:.9g} {100*z:.9g} {100*y:.9g}")
    for x, y, z in normals:
        lines.append(f"vn {x:.9g} {z:.9g} {y:.9g}")
    for u, v in uvs:
        lines.append(f"vt {u:.9g} {1-v:.9g}")
    lines.append(f"usemtl {material_name}")
    for i in range(0, len(indices), 3):
        # Axis conversion changes handedness, so reverse triangle winding.
        a, b, c = [indices[i + j] + 1 for j in (0, 2, 1)]
        lines.append(f"f {a}/{a}/{a} {b}/{b}/{b} {c}/{c}/{c}")
    target = OUT / (name + ".obj")
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{target}: {len(positions)} vertices, {len(indices)//3} triangles")


for path in (ROOT / "barn.glb", ROOT / "FieldOfWheat.glb"):
    convert(path)
