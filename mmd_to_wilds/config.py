# -*- coding: utf-8 -*-
"""Conversion configuration dataclass with JSON persistence."""
import json
from pathlib import Path
from dataclasses import dataclass, asdict, field
from enum import Enum
from typing import Optional


class PhysicsType(str, Enum):
    HAIR = "hair"
    SKIRT_ASSIST = "skirt_assist"
    SKIRT_LEG_BIND = "skirt_leg_bind"


class SkirtMethod(str, Enum):
    AUXILIARY_BONE = "auxiliary_bone"
    LEG_BINDING = "leg_binding"


@dataclass
class ConversionConfig:
    mmd_model_path: str = ""
    output_dir: str = ""
    armor_id: str = "001"
    hunter_model_path: Optional[str] = None

    auto_scale: bool = True
    target_height: float = 1.6
    auto_pose_adjust: bool = True

    texture_max_size: int = 16384
    emi_brightness: float = 0.7
    emi_contrast: float = 0.5
    emi_saturation: float = 1.3

    skirt_method: SkirtMethod = SkirtMethod.AUXILIARY_BONE
    auto_physics: bool = True
    auto_aux_bones: bool = True

    auto_morph_map: bool = True
    morph_target_style: str = "re_engine"

    auto_mesh_naming: bool = True
    mesh_lod_suffix: str = "_LOD0"
    weight_limit_per_vertex: int = 4

    export_mesh: bool = True
    export_chain: bool = True
    export_clsp: bool = True
    export_mdf_draft: bool = True

    def to_dict(self) -> dict:
        d = asdict(self)
        if isinstance(self.skirt_method, SkirtMethod):
            d["skirt_method"] = self.skirt_method.value
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "ConversionConfig":
        d = dict(d)
        sm = d.get("skirt_method")
        if isinstance(sm, str):
            try:
                d["skirt_method"] = SkirtMethod(sm)
            except ValueError:
                d["skirt_method"] = SkirtMethod.AUXILIARY_BONE
        known = {f for f in cls.__dataclass_fields__}
        d = {k: v for k, v in d.items() if k in known}
        return cls(**d)

    def save(self, path: str) -> None:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)

    @classmethod
    def load(cls, path: str) -> "ConversionConfig":
        with open(path, "r", encoding="utf-8") as f:
            return cls.from_dict(json.load(f))
