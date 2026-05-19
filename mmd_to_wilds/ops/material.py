# -*- coding: utf-8 -*-
"""Generate an MDF (material definition) draft JSON from Blender materials.

The output is intended as a starting point for mdf-manager — paths and
parameters still need a manual pass, but slot inference and naming follow
RE Engine Wilds conventions so the user doesn't start from a blank file.
"""
import bpy
import json
from pathlib import Path


MATERIAL_TYPE_HINTS = {
    "skin": ["skin", "肌", "body", "顔", "face"],
    "hair": ["hair", "髪", "ヘア"],
    "eye": ["eye", "目", "瞳", "白目", "iris", "pupil", "eyeball"],
    "tooth": ["teeth", "tooth", "歯"],
    "tongue": ["tongue", "舌"],
    "cloth": ["cloth", "shirt", "skirt", "服", "ドレス", "dress", "tops", "bottoms"],
    "metal": ["metal", "金属", "armor", "アーマー"],
    "transparent": ["glass", "lens", "stocking", "黒タイツ", "ストッキング", "tights"],
}


MATERIAL_DEFAULT_SLOTS = {
    "skin": ["BaseMap", "NormalRoughnessOcclusionMap", "MaskMap"],
    "hair": ["BaseMap", "NormalRoughnessOcclusionMap", "MaskMap", "EmissiveMap"],
    "eye": ["BaseMap", "NormalRoughnessOcclusionMap", "DetailNormalMap"],
    "cloth": ["BaseMap", "NormalRoughnessOcclusionMap", "MaskMap", "DetailNormalMap"],
    "metal": ["BaseMap", "NormalRoughnessOcclusionMap", "MaskMap", "AnisoNormalMap"],
    "transparent": ["BaseMap", "NormalRoughnessOcclusionMap", "MaskMap", "AlphaMap"],
    "tooth": ["BaseMap", "NormalRoughnessOcclusionMap", "MaskMap"],
    "tongue": ["BaseMap", "NormalRoughnessOcclusionMap", "MaskMap"],
    "default": ["BaseMap", "NormalRoughnessOcclusionMap", "MaskMap"],
}


_SHADER_HINTS = {
    "skin": "ch03_skin",
    "hair": "ch03_hair",
    "eye": "ch03_eye",
    "cloth": "ch03_cloth",
    "metal": "ch03_metal",
    "transparent": "ch03_transparent",
    "tooth": "ch03_basic",
    "tongue": "ch03_basic",
    "default": "ch03_basic",
}


_SLOT_SUFFIX = {
    "BaseMap": "BM",
    "NormalRoughnessOcclusionMap": "NRRT",
    "MaskMap": "MM",
    "EmissiveMap": "EM",
    "DetailNormalMap": "DNM",
    "AnisoNormalMap": "ANM",
    "AlphaMap": "ATOS",
}


def _infer_material_type(name: str) -> str:
    low = name.lower()
    for mat_type, hints in MATERIAL_TYPE_HINTS.items():
        if any(h.lower() in low for h in hints):
            return mat_type
    return "default"


def _extract_textures(mat: bpy.types.Material):
    if not mat or not mat.use_nodes:
        return []
    images = []
    for node in mat.node_tree.nodes:
        if node.type == 'TEX_IMAGE' and node.image:
            images.append(node.image.name)
    return images


def _default_parameters_for(mat_type: str) -> dict:
    return {
        "skin": {"Roughness": 0.4, "Specular": 0.5, "SubsurfaceColor": [1.0, 0.4, 0.3, 1.0]},
        "hair": {"Roughness": 0.3, "Specular": 0.7, "Anisotropy": 0.8},
        "eye": {"Roughness": 0.05, "Specular": 1.0, "ParallaxScale": 0.05},
        "metal": {"Roughness": 0.2, "Metallic": 1.0},
        "transparent": {"AlphaTest": 0.5, "Translucency": 0.8},
    }.get(mat_type, {"Roughness": 0.5, "Specular": 0.5})


def generate_mdf_draft(meshes, armor_id: str = "001", output_path: str = None, log_fn=print):
    materials = []
    seen = set()
    for mesh in meshes:
        if mesh.type != 'MESH':
            continue
        for slot in mesh.material_slots:
            mat = slot.material
            if not mat or mat.name in seen:
                continue
            seen.add(mat.name)
            materials.append((mesh.name, mat))

    draft = {
        "armor_id": armor_id,
        "mesh_target": f"ch03_{armor_id}_000.mesh",
        "materials": [],
    }

    for mesh_name, mat in materials:
        mat_type = _infer_material_type(mat.name)
        textures = _extract_textures(mat)
        slots = MATERIAL_DEFAULT_SLOTS.get(mat_type, MATERIAL_DEFAULT_SLOTS["default"])

        entry = {
            "name": mat.name,
            "inferred_type": mat_type,
            "source_mesh": mesh_name,
            "shader_hint": _SHADER_HINTS.get(mat_type, "ch03_basic"),
            "textures": [
                {
                    "slot": slot_name,
                    "path": f"art/character/ch03/{armor_id}/000/tex/{mat.name}_{_SLOT_SUFFIX.get(slot_name, slot_name)}.tex",
                    "source_hint": textures[i] if i < len(textures) else None,
                }
                for i, slot_name in enumerate(slots)
            ],
            "parameters": _default_parameters_for(mat_type),
        }
        draft["materials"].append(entry)

    if output_path:
        path = Path(bpy.path.abspath(output_path) if output_path.startswith("//") else output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(draft, f, indent=2, ensure_ascii=False)
        log_fn(f"[MDF] draft saved: {path}")

    log_fn(f"[MDF] {len(draft['materials'])} materials drafted")
    return draft
