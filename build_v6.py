#!/usr/bin/env python3
"""由固定版 V6 STL 在本机生成 Bambu Studio 双盘补打工程，不切片、不送印。"""

import argparse
import json
import struct
import sys
import uuid
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

from prepare import ROOT, obtain, select

# 复用已核对的工程坐标。保留空位便于对照，避免自动摆盘翻转大腿壳。
# 对象编号、名称、墙数、填充百分比、每个实例的盘内 X/Y（毫米）
PARTS = [
    (1, "HIP_YAW_SUPPORT", 6, 80, [(117.513, 130.554)]),
    (2, "HIP_YAW_01", 6, 80, [(121.001, 81.376), (156.001, 81.376)]),
    (3, "HIP_ROL_OUTPUT_01", 8, 100, [(220.736, 130.554), (34.251, 81.376)]),
    (4, "HIP_ROL_SHELL_01", 6, 60, [(30.513, 130.554), (65.513, 130.554)]),
    (5, "HEAD_PIT_", 4, 30, [(80.001, 81.376)]),
    (6, "HEAD_YAW_", 4, 30, [(175.25, 130.554)]),
    (7, "THIGH_LEFT_SHELL", 4, 13, [(42.25, 193.178)]),
    (8, "THIGH_RIGHT_SHELL", 4, 13, [(101.75, 193.178)]),
    (9, "THIGT_SUPPORT_01", 6, 80, [(159.5, 193.178), (215.5, 193.178)]),
    (10, "SHANK_01", 6, 60, [(208.75, 81.376), (128, 42.197)]),
]
PROFILE = {
    "name": "project_settings", "from": "project", "version": "02.09.02.62",
    "printer_model": "Bambu Lab A1", "printer_settings_id": "Bambu Lab A1 0.4 nozzle",
    "print_settings_id": "0.20mm Standard @BBL A1", "nozzle_diameter": ["0.4"],
    "filament_settings_id": ["Bambu PLA Matte @BBL A1"], "filament_type": ["PLA"],
    "filament_colour": ["#D9D9D9"], "printable_height": "256",
    "printable_area": ["0x0", "256x0", "256x256", "0x256"], "bed_exclude_area": [],
}
PROCESS = {
    "layer_height": "0.2", "wall_loops": "4", "sparse_infill_density": "13%",
    "sparse_infill_pattern": "gyroid", "outer_wall_speed": ["150"],
    "inner_wall_speed": ["250"], "sparse_infill_speed": ["200"],
    "enable_support": "1", "support_type": "tree(auto)", "support_threshold_angle": "30",
    "support_top_z_distance": "0.2", "support_interface_top_layers": "2",
    "support_base_pattern_spacing": "3", "support_interface_spacing": "0.7",
    "support_object_xy_distance": "0.3", "support_remove_small_overhang": "0",
    "tree_support_branch_distance": "3",
}
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
PRODUCTION = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
BAMBU = "http://schemas.bambulab.com/package/2021"
MODEL_TYPE = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"
IDENTITY = "1 0 0 0 1 0 0 0 1"
Box = tuple[float, float, float, float]


def model() -> ET.Element:
    root = ET.Element("model", {"unit": "millimeter", "xmlns": CORE, "xmlns:p": PRODUCTION,
                                "xmlns:BambuStudio": BAMBU, "requiredextensions": "p"})
    ET.SubElement(root, "metadata", name="BambuStudio:3mfVersion").text = "1"
    return root


def metadata(parent: ET.Element, **values: object) -> None:
    for key, value in values.items():
        ET.SubElement(parent, "metadata", key=key, value=str(value))


def xml(root: ET.Element) -> bytes:
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def shape(path: Path, oid: int) -> tuple[bytes, int, float, float]:
    raw = path.read_bytes()
    count = struct.unpack_from("<I", raw, 80)[0]
    if not count or len(raw) != 84 + 50 * count:
        raise ValueError("STL 面数与文件长度不符")
    root = model()
    obj = ET.SubElement(ET.SubElement(root, "resources"), "object",
                        {"id": str(oid + 100), "type": "model", "p:UUID": str(uuid.uuid4())})
    mesh = ET.SubElement(obj, "mesh")
    vertices = ET.SubElement(mesh, "vertices")
    faces = ET.SubElement(mesh, "triangles")
    indices: dict[tuple[float, float, float], int] = {}
    for facet in struct.iter_unpack("<12x9f2x", memoryview(raw)[84:]):
        triangle = {}
        for i in range(3):
            x, y, z = facet[3*i:3*i+3]
            if oid == 11:
                # 与已核对的护壳摆向一致，绕 Y 轴转 90°。
                x, z = z, -x
            key = (x, y, z)
            triangle[f"v{i}"] = str(indices.setdefault(key, len(indices)))
        ET.SubElement(faces, "triangle", triangle)
    xs, ys, zs = zip(*indices)
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    bottom = min(zs)
    if max(zs) - bottom > 256:
        raise ValueError("模型超出打印高度")
    for x, y, z in indices:
        ET.SubElement(vertices, "vertex", x=f"{x-cx:.8f}", y=f"{y-cy:.8f}", z=f"{z-bottom:.8f}")
    ET.SubElement(root, "build")
    return xml(root), count, max(xs) - min(xs), max(ys) - min(ys)


def check_box(box: Box, previous: list[Box]) -> None:
    left, bottom, right, top = box
    if min(left, bottom) < 10 or max(right, top) > 246:
        raise ValueError("零件超出预留的热床边界")
    for x0, y0, x1, y1 in previous:
        if left < x1 and right > x0 and bottom < y1 and top > y0:
            raise ValueError("盘内包围盒重叠")
    previous.append(box)


def relationships(paths: list[str]) -> bytes:
    root = ET.Element("Relationships", xmlns="http://schemas.openxmlformats.org/package/2006/relationships")
    for index, path in enumerate(paths, 1):
        ET.SubElement(root, "Relationship", Target="/" + path, Id=f"rel-{index}", Type=MODEL_TYPE)
    return xml(root)


def project(folder: Path, output: Path, cases: int, keep_yaw: bool) -> None:
    items = {item.name: item for item in select(["delta", "case12"])}
    specs = [spec for spec in PARTS if not (keep_yaw and spec[0] == 6)]
    if cases:
        centers = [(128, 128)] if cases == 1 else [(90.105, 128), (165.895, 128)]
        specs.append((11, "ENCLOSURE_FOR_V1P2", 4, 13, centers))

    main = model()
    ET.SubElement(main, "metadata", name="Title").text = "XGO-Duck V6 补打 · A1"
    ET.SubElement(main, "metadata", name="Designer").text = "Luwu Dynamics / Pollen Robotics"
    ET.SubElement(main, "metadata", name="License").text = "CC BY-NC-SA 4.0"
    resources = ET.SubElement(main, "resources")
    build = ET.SubElement(main, "build", {"p:UUID": str(uuid.uuid4())})
    config = ET.Element("config")
    plates = []
    boxes: list[list[Box]] = [[], []]
    for index, title in enumerate(["V6 改版件", "V1.2 护壳"][:1 + bool(cases)]):
        plate = ET.Element("plate")
        metadata(plate, plater_id=index+1, plater_name=title, locked="false")
        plates.append(plate)
    meshes = {}
    instances: Counter[int] = Counter()
    for oid, name, walls, infill, positions in specs:
        filename = f"V6_AUDIO_VIDEO_{name}.stl"
        obtain(items[filename], folder, False)
        path = f"3D/Objects/object_{oid}.model"
        meshes[path], count, width, height = shape(folder / filename, oid)
        obj = ET.SubElement(resources, "object",
                            {"id": str(oid), "type": "model", "p:UUID": str(uuid.uuid4())})
        ET.SubElement(ET.SubElement(obj, "components"), "component",
                      {"objectid": str(oid + 100), "p:path": "/" + path,
                       "p:UUID": str(uuid.uuid4()), "transform": IDENTITY + " 0 0 0"})
        settings = ET.SubElement(config, "object", id=str(oid))
        metadata(settings, name=name, extruder=1, wall_loops=walls, sparse_infill_density=f"{infill}%")
        if oid in (7, 8):
            metadata(settings, enable_support=0)
        ET.SubElement(settings, "metadata", face_count=str(count))
        part = ET.SubElement(settings, "part", id=str(oid+100), subtype="normal_part", uuid=str(uuid.uuid4()))
        metadata(part, name=name, source_file=filename, matrix="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")
        plate_id = int(oid == 11)
        for x, y in positions:
            check_box((x-width/2, y-height/2, x+width/2, y+height/2), boxes[plate_id])
            ET.SubElement(build, "item", {"objectid": str(oid), "p:UUID": str(uuid.uuid4()),
                          "printable": "1", "transform": f"{IDENTITY} {x+300*plate_id} {y} 0"})
            inst = ET.SubElement(plates[plate_id], "model_instance")
            metadata(inst, object_id=oid, instance_id=instances[oid], identify_id=100+len(build))
            instances[oid] += 1
    config.extend(plates)
    ET.SubElement(config, "assemble")
    types = ET.Element("Types", xmlns="http://schemas.openxmlformats.org/package/2006/content-types")
    for ext, content in [("rels", "application/vnd.openxmlformats-package.relationships+xml"),
                         ("model", "application/vnd.ms-package.3dmanufacturing-3dmodel+xml"),
                         ("config", "application/octet-stream")]:
        ET.SubElement(types, "Default", Extension=ext, ContentType=content)
    profile = {**PROFILE, **PROCESS, "different_settings_to_system": [";".join(sorted(PROCESS))]}
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as out:
        out.writestr("[Content_Types].xml", xml(types))
        out.writestr("_rels/.rels", relationships(["3D/3dmodel.model"]))
        out.writestr("3D/3dmodel.model", xml(main))
        out.writestr("3D/_rels/3dmodel.model.rels", relationships(list(meshes)))
        for path, data in meshes.items():
            out.writestr(path, data)
        out.writestr("Metadata/model_settings.config", xml(config))
        out.writestr("Metadata/project_settings.config", json.dumps(profile))
    print(f"已生成 {len(plates)} 盘，改版件 {len(boxes[0])} 件，护壳 {cases} 只。")
    print("请在 Bambu Studio 逐盘核对机型、材料、摆向、支撑和切片预览。")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, required=True, help="含已校验 STL 的缓存目录")
    parser.add_argument("--output", type=Path, required=True, help="尚不存在的 .3mf 文件")
    parser.add_argument("--cases", type=int, choices=(0, 1, 2), default=1, help="V1.2 护壳数量，默认一只")
    parser.add_argument("--keep-yaw", action="store_true", help="保留 V5 单孔转向架，跳过 V6 双孔件")
    args = parser.parse_args()
    target = args.output.resolve()
    if target.suffix.lower() != ".3mf" or target.is_relative_to(ROOT) or args.output.is_symlink():
        parser.error("输出必须是资料目录外的新 .3mf 文件。")
    if target.exists():
        parser.error("输出已存在，请换文件名。")
    project(args.dir, target, args.cases, args.keep_yaw)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"未完成（{type(error).__name__}），请核对清单、STL 校验值、输出位置与盘内边界。")
