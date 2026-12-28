"""Bambu Studio project with the first Type A springs (6S-1, 8S-1), oriented and set up for TPU 90A.

    python3 scripts/make_type_a_print_project.py --bambu <BambuStudio checkout, tag v02.00.02.57>

The checkout needs resources/profiles/BBL and resources/calib/pressure_advance/auto_pa_line_single.3mf (a project
saved by Bambu Studio for the A1; its full settings list is the template). Writes to print_ready/plates/:
TypeA_6S-1_8S-1_A1.3mf, TypeA_6S-1_8S-1_A1mini.3mf and TypeA_6S-1_8S-1_plate.png.
TPU settings are those of the Type B plate (TPU_rig_modules_A1.pdf), except supports: the 6S rings and channel need
support that stands on the part, so 'on build plate only' is off.
"""
import argparse
import io
import json
import uuid
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from trimesh.transformations import rotation_matrix as rot

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "print_ready" / "type_a"
OUT = REPO / "print_ready" / "plates"
VERSION = "02.00.02.57"
PRINTERS = {
    "A1": dict(machine="Bambu Lab A1 0.4 nozzle", process="0.20mm Standard @BBL A1", filament="Generic TPU @BBL A1", bed=256),
    "A1mini": dict(machine="Bambu Lab A1 mini 0.4 nozzle", process="0.20mm Standard @BBL A1M", filament="Generic TPU @BBL A1M", bed=180),
}
#: Position of each part's centre from the bed centre (mm)
PLACE = {"6S-1 leaf": (-30, 0), "6S-1 guide": (2, 16), "6S-1 lid": (2, -20), "8S-1 strip": (34, 0)}
PROCESS = {
    "layer_height": "0.2", "initial_layer_print_height": "0.2", "wall_generator": "arachne", "elefant_foot_compensation": "0.15",
    "wall_loops": "4", "sparse_infill_density": "100%", "sparse_infill_pattern": "zig-zag",
    "initial_layer_speed": "15", "initial_layer_infill_speed": "15", "outer_wall_speed": "20", "inner_wall_speed": "25",
    "small_perimeter_speed": "20", "sparse_infill_speed": "25", "internal_solid_infill_speed": "25", "top_surface_speed": "20",
    "gap_infill_speed": "20", "bridge_speed": "20", "support_speed": "25", "support_interface_speed": "20",
    "default_acceleration": "1000", "initial_layer_acceleration": "300", "outer_wall_acceleration": "500",
    "inner_wall_acceleration": "1000", "top_surface_acceleration": "500", "travel_acceleration": "3000",
    "enable_support": "1", "support_type": "normal(auto)", "support_style": "snug", "support_threshold_angle": "30",
    "support_on_build_plate_only": "0", "support_top_z_distance": "0.2", "support_bottom_z_distance": "0.2",
    "support_interface_top_layers": "2", "brim_type": "outer_only", "brim_width": "5", "enable_prime_tower": "0",
}
FILAMENT = {
    "nozzle_temperature": "225", "nozzle_temperature_initial_layer": "230", "textured_plate_temp": "45",
    "textured_plate_temp_initial_layer": "50", "filament_max_volumetric_speed": "2.5", "filament_retraction_length": "0.6",
    "filament_retraction_speed": "25", "fan_min_speed": "50", "fan_max_speed": "100", "filament_density": "1.23",
}
OBJECT = {"6S-1 lid": {"enable_support": "0", "brim_type": "no_brim"}}


def parts():
    """Each part turned to its print orientation, centred on its own bounding box."""
    leaf, guide, lid = trimesh.load(SRC / "6S-1_A6_it3_R60_t3.2_w6_tr19.stl").split()
    strip = trimesh.load(SRC / "8S-1_A8_it3_2turn_w1.2_h1.8_s0.75_a5.5_collared.stl")
    side = rot(-np.pi / 2, [0, 1, 0])                       # labelled (+X) side up
    n = lid.facets_normal[np.argmax(lid.facets_area)]       # the lid's sloped top
    flat = rot(np.pi, [0, 1, 0]) @ rot(np.arctan2(n[1], n[2]), [1, 0, 0])
    out = {}
    for name, m, t in (("6S-1 leaf", leaf, side), ("6S-1 guide", guide, side), ("6S-1 lid", lid, flat),
                       ("8S-1 strip", strip, rot(np.pi, [0, 1, 0]))):
        m = m.copy()
        m.apply_transform(t)
        m.apply_translation(-m.bounds.mean(0))
        out[name] = m
    return out


class Profiles:
    def __init__(self, root):
        self.d = {}
        for kind in ("machine", "process", "filament"):
            for p in (root / kind).rglob("*.json"):
                j = json.loads(p.read_text(encoding="utf-8"))
                self.d[kind, j.get("name")] = j

    def get(self, kind, name):
        j = self.d[kind, name]
        base = self.get(kind, j["inherits"]) if j.get("inherits") else {}
        return {**base, **j}


NOT_SETTINGS = {"type", "name", "inherits", "from", "setting_id", "instantiation", "description", "filament_id",
                "compatible_printers", "include", "is_custom_defined"}


def settings(bambu, spec):
    with zipfile.ZipFile(bambu / "resources/calib/pressure_advance/auto_pa_line_single.3mf") as z:
        cfg = json.loads(z.read("Metadata/project_settings.config"))
    prof = Profiles(bambu / "resources/profiles/BBL")
    n = len(cfg["filament_colour"])                         # the template has 8 filaments; keep one
    for k, v in cfg.items():
        if isinstance(v, list) and len(v) == n and k not in ("printable_area",):
            cfg[k] = v[:1]
    cfg["flush_volumes_matrix"], cfg["flush_volumes_vector"] = ["0"], ["140", "140"]

    def put(k, v):
        old = cfg.get(k)
        if isinstance(old, list) and not isinstance(v, list):
            v = [v] * max(1, len(old))
        elif isinstance(old, str) and isinstance(v, list) and len(v) == 1:
            v = v[0]
        cfg[k] = v

    for kind in ("machine", "process", "filament"):
        for k, v in prof.get(kind, spec[kind]).items():
            if k not in NOT_SETTINGS and k in cfg:
                put(k, v)
    for k, v in {**PROCESS, **FILAMENT}.items():
        if k not in cfg:
            raise KeyError(k)
        put(k, v)
    cfg.update({
        "from": "project", "name": "project_settings", "version": VERSION, "curr_bed_type": "Textured PEI Plate",
        "printer_settings_id": spec["machine"], "print_settings_id": spec["process"], "filament_settings_id": [spec["filament"]],
        "default_print_profile": prof.get("machine", spec["machine"])["default_print_profile"],
        "print_compatible_printers": [spec["machine"]], "filament_ids": [prof.get("filament", spec["filament"])["filament_id"]],
        "filament_colour": ["#F2754E"], "filament_map": ["1"],
        "different_settings_to_system": [";".join(sorted(PROCESS)), ";".join(sorted(FILAMENT)), ""],
    })
    return cfg


HEAD = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n')
REL = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"


def rels(items):
    body = "".join(f' <Relationship Target="{t}" Id="rel-{i + 1}" Type="{ty}"/>\n' for i, (t, ty) in enumerate(items))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
            + body + "</Relationships>")


def write(path, meshes, cfg, bed, png, small):
    uid = lambda: str(uuid.uuid5(uuid.NAMESPACE_URL, f"{path.name}{next(count)}"))
    count = iter(range(10 ** 6))
    files, objs, items, conf, inst, asm = {}, "", "", "", "", ""
    for i, (name, m) in enumerate(meshes.items()):
        mid, oid = 2 * i + 1, 2 * i + 2
        x, y = bed / 2 + PLACE[name][0], bed / 2 + PLACE[name][1]
        z = m.extents[2] / 2
        v = "".join(f'     <vertex x="{a:.6g}" y="{b:.6g}" z="{c:.6g}"/>\n' for a, b, c in m.vertices)
        t = "".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in m.faces)
        files[f"3D/Objects/object_{i + 1}.model"] = (
            HEAD + ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n'
            f'  <object id="{mid}" p:UUID="{uid()}" type="model">\n   <mesh>\n    <vertices>\n{v}    </vertices>\n'
            f"    <triangles>\n{t}    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>\n")
        objs += (f'  <object id="{oid}" p:UUID="{uid()}" type="model">\n   <components>\n'
                 f'    <component p:path="/3D/Objects/object_{i + 1}.model" objectid="{mid}" p:UUID="{uid()}" '
                 'transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n')
        items += (f'  <item objectid="{oid}" p:UUID="{uid()}" transform="1 0 0 0 1 0 0 0 1 {x:g} {y:g} {z:.6f}" printable="1"/>\n')
        own = "".join(f'    <metadata key="{k}" value="{w}"/>\n' for k, w in OBJECT.get(name, {}).items())
        conf += (f'  <object id="{oid}">\n    <metadata key="name" value="{name}"/>\n    <metadata key="extruder" value="1"/>\n{own}'
                 f'    <metadata face_count="{len(m.faces)}"/>\n    <part id="{mid}" subtype="normal_part">\n'
                 f'      <metadata key="name" value="{name}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                 f'      <mesh_stat face_count="{len(m.faces)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" '
                 'facets_reversed="0" backwards_edges="0"/>\n    </part>\n  </object>\n')
        inst += (f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n      <metadata key="instance_id" value="0"/>\n'
                 f'      <metadata key="identify_id" value="{100 + i}"/>\n    </model_instance>\n')
        asm += (f'   <assemble_item object_id="{oid}" instance_id="0" transform="1 0 0 0 1 0 0 0 1 {x:g} {y:g} {z:.6f}" offset="0 0 0" />\n')
    files["3D/3dmodel.model"] = (
        HEAD + f' <metadata name="Application">BambuStudio-{VERSION}</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        ' <metadata name="Title">Type A springs 6S-1 and 8S-1</metadata>\n <metadata name="Thumbnail_Middle">/Metadata/plate_1.png</metadata>\n'
        ' <metadata name="Thumbnail_Small">/Metadata/plate_1_small.png</metadata>\n'
        f' <resources>\n{objs} </resources>\n <build p:UUID="{uid()}">\n{items} </build>\n</model>\n')
    files["3D/_rels/3dmodel.model.rels"] = rels([(f"/3D/Objects/object_{i + 1}.model", REL) for i in range(len(meshes))])
    files["Metadata/model_settings.config"] = (
        f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n{conf}  <plate>\n    <metadata key="plater_id" value="1"/>\n'
        '    <metadata key="plater_name" value="Type A: 6S-1 and 8S-1"/>\n    <metadata key="locked" value="false"/>\n'
        '    <metadata key="thumbnail_file" value="Metadata/plate_1.png"/>\n'
        f'{inst}  </plate>\n  <assemble>\n{asm}  </assemble>\n</config>\n')
    files["Metadata/project_settings.config"] = json.dumps(dict(sorted(cfg.items())), indent=4, ensure_ascii=False)
    files["Metadata/slice_info.config"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n  <header>\n    <header_item key="X-BBL-Client-Type" value="slicer"/>\n'
        f'    <header_item key="X-BBL-Client-Version" value="{VERSION}"/>\n  </header>\n</config>\n')
    files["_rels/.rels"] = rels([
        ("/3D/3dmodel.model", REL),
        ("/Metadata/plate_1.png", "http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"),
        ("/Metadata/plate_1.png", "http://schemas.bambulab.com/package/2021/cover-thumbnail-middle"),
        ("/Metadata/plate_1_small.png", "http://schemas.bambulab.com/package/2021/cover-thumbnail-small")])
    files["[Content_Types].xml"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        ' <Default Extension="png" ContentType="image/png"/>\n <Default Extension="gcode" ContentType="text/x.gcode"/>\n</Types>\n')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for k in ("[Content_Types].xml", "_rels/.rels"):
            z.writestr(k, files.pop(k))
        z.writestr("Metadata/plate_1.png", png)
        z.writestr("Metadata/plate_1_small.png", small)
        for k, v in files.items():
            z.writestr(k, v)
    print("wrote", path)


COL = {"6S-1 leaf": (0.92, 0.53, 0.27), "6S-1 guide": (0.36, 0.56, 0.82), "6S-1 lid": (0.45, 0.73, 0.53), "8S-1 strip": (0.62, 0.47, 0.76)}


def draw(meshes, px, labels):
    fig = plt.figure(figsize=(px / 100, px * (0.72 if labels else 1) / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1], projection="3d", computed_zorder=False)
    light = np.array([-0.35, -0.55, 0.76])
    ax.add_collection3d(Poly3DCollection([[(-56, -42, 0), (56, -42, 0), (56, 42, 0), (-56, 42, 0)]], facecolor="#ececec", edgecolor="#bbbbbb", zorder=0))
    tri, col = [], []
    for name, m in meshes.items():
        v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, 1.2)      # small faces sort correctly by depth
        m = trimesh.Trimesh(v, f, process=False)
        tri.append(m.triangles + [*PLACE[name], m.extents[2] / 2])
        col.append(np.clip(np.outer(0.55 + 0.45 * np.clip(m.face_normals @ light, 0, 1), COL[name]), 0, 1))
    ax.add_collection3d(Poly3DCollection(np.concatenate(tri), facecolors=np.concatenate(col), edgecolors="none", zorder=2))
    if labels:
        txt = {"6S-1 leaf": "6S-1 leaf\non its side, label up", "6S-1 guide": "6S-1 guide\non its side, label up",
               "6S-1 lid": "6S-1 lid\ntop face down", "8S-1 strip": "8S-1\nstrip down, rings open up"}
        off = {"6S-1 leaf": (-6, 22, 34), "6S-1 guide": (0, 10, 40), "6S-1 lid": (0, -22, 0), "8S-1 strip": (0, 10, 36)}
        for k, t in txt.items():
            p = np.array([*PLACE[k], 0]) + off[k]
            ax.text(*p, t, ha="center", va="center", fontsize=px / 100, zorder=9, bbox=dict(fc="white", ec="#999999", pad=3))
        ax.text(-34, -46, 0, "front of the bed", ha="center", fontsize=px / 110, color="#666666", zorder=9)
    ax.set_xlim(-46, 46); ax.set_ylim(-46, 46); ax.set_zlim(0, 40)
    ax.set_box_aspect((92, 92, 40), zoom=1.12 if labels else 1.25)
    ax.view_init(38, -68)
    ax.axis("off")
    b = io.BytesIO()
    fig.savefig(b, transparent=not labels, facecolor="white" if labels else "none")
    plt.close(fig)
    return b.getvalue()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bambu", type=Path, required=True)
    bambu = ap.parse_args().bambu
    meshes = parts()
    png, small = draw(meshes, 512, False), draw(meshes, 128, False)
    (OUT / "TypeA_6S-1_8S-1_plate.png").write_bytes(draw(meshes, 1100, True))
    for tag, spec in PRINTERS.items():
        write(OUT / f"TypeA_6S-1_8S-1_{tag}.3mf", meshes, settings(bambu, spec), spec["bed"], png, small)


if __name__ == "__main__":
    main()
