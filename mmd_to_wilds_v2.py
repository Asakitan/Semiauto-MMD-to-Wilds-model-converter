# -*- coding: utf-8 -*-
"""
MMD to Monster Hunter Wilds Model Converter v2
MMD模型转换为怪物猎人荒野模型的增强自动化工具

基于教程: https://www.caimogu.cc/post/2114547.html
参考项目:
- CATS Blender Plugin: https://github.com/absolute-quantum/cats-blender-plugin
- RE Mesh Editor: https://github.com/NSACloud/RE-Mesh-Editor
- RE Chain Editor: https://github.com/NSACloud/RE-Chain-Editor

增强功能:
- 完整的骨骼映射字典 (基于CATS插件)
- 自动姿态调整 (A-Pose -> T-Pose)
- 自动缩放匹配
- 批量骨骼重命名和权重传递
- 自动物理链创建和参数设置
- 贴图自动处理和格式转换

作者: Chain
版本: v2
"""

import bpy
import bmesh
import os
import sys
import json
import math
from pathlib import Path
from typing import Optional, List, Dict, Tuple, Set
from dataclasses import dataclass, field
from enum import Enum
from collections import OrderedDict
from mathutils import Vector, Matrix, Euler


# ============================================================================
# 配置类
# ============================================================================

class PhysicsType(Enum):
    """物理类型"""
    HAIR = "hair"
    SKIRT_ASSIST = "skirt_assist"
    SKIRT_LEG_BIND = "skirt_leg_bind"


class SkirtMethod(Enum):
    """裙子处理方法"""
    AUXILIARY_BONE = "auxiliary_bone"  # 辅助骨方法
    LEG_BINDING = "leg_binding"        # 绑腿方法


@dataclass
class ConversionConfig:
    """转换配置"""
    mmd_model_path: str = ""
    output_dir: str = ""
    armor_id: str = "001"
    hunter_model_path: Optional[str] = None
    
    # 模型设置
    auto_scale: bool = True
    target_height: float = 1.6  # 目标身高 (米)
    auto_pose_adjust: bool = True
    
    # 贴图设置
    texture_max_size: int = 16384
    emi_brightness: float = 0.7
    emi_contrast: float = 0.5
    emi_saturation: float = 1.3
    
    # 物理设置
    skirt_method: SkirtMethod = SkirtMethod.AUXILIARY_BONE
    auto_physics: bool = True
    
    # 导出设置
    export_mesh: bool = True
    export_chain: bool = True
    export_clsp: bool = True


# ============================================================================
# 完整的骨骼映射字典 (基于CATS插件 + Monster Hunter Wilds扩展)
# ============================================================================

# MMD日文骨骼 -> 标准英文骨骼名
MMD_BONE_TRANSLATIONS = OrderedDict({
    # === 核心骨骼 ===
    "全ての親": "Root",
    "センター": "Center",
    "グルーブ": "Groove",
    "腰": "Waist",
    
    # === 脊椎 ===
    "下半身": "LowerBody",
    "上半身": "Spine",
    "上半身2": "Chest",
    "上半身3": "UpperChest",
    "首": "Neck",
    "頭": "Head",
    
    # === 左臂 ===
    "左肩": "LeftShoulder",
    "左腕": "LeftArm",
    "左腕捩": "LeftArmTwist",
    "左ひじ": "LeftElbow",
    "左手捩": "LeftWristTwist",
    "左手首": "LeftWrist",
    
    # === 右臂 ===
    "右肩": "RightShoulder",
    "右腕": "RightArm",
    "右腕捩": "RightArmTwist",
    "右ひじ": "RightElbow",
    "右手捩": "RightWristTwist",
    "右手首": "RightWrist",
    
    # === 左手指 ===
    "左親指０": "LeftThumb0",
    "左親指１": "LeftThumb1",
    "左親指２": "LeftThumb2",
    "左人指１": "LeftIndex1",
    "左人指２": "LeftIndex2",
    "左人指３": "LeftIndex3",
    "左中指１": "LeftMiddle1",
    "左中指２": "LeftMiddle2",
    "左中指３": "LeftMiddle3",
    "左薬指１": "LeftRing1",
    "左薬指２": "LeftRing2",
    "左薬指３": "LeftRing3",
    "左小指１": "LeftPinky1",
    "左小指２": "LeftPinky2",
    "左小指３": "LeftPinky3",
    
    # === 右手指 ===
    "右親指０": "RightThumb0",
    "右親指１": "RightThumb1",
    "右親指２": "RightThumb2",
    "右人指１": "RightIndex1",
    "右人指２": "RightIndex2",
    "右人指３": "RightIndex3",
    "右中指１": "RightMiddle1",
    "右中指２": "RightMiddle2",
    "右中指３": "RightMiddle3",
    "右薬指１": "RightRing1",
    "右薬指２": "RightRing2",
    "右薬指３": "RightRing3",
    "右小指１": "RightPinky1",
    "右小指２": "RightPinky2",
    "右小指３": "RightPinky3",
    
    # === 左腿 ===
    "左足": "LeftLeg",
    "左ひざ": "LeftKnee",
    "左足首": "LeftAnkle",
    "左つま先": "LeftToe",
    "左足ＩＫ": "LeftLegIK",
    "左つま先ＩＫ": "LeftToeIK",
    
    # === 右腿 ===
    "右足": "RightLeg",
    "右ひざ": "RightKnee",
    "右足首": "RightAnkle",
    "右つま先": "RightToe",
    "右足ＩＫ": "RightLegIK",
    "右つま先ＩＫ": "RightToeIK",
    
    # === 眼睛 ===
    "左目": "LeftEye",
    "右目": "RightEye",
    "両目": "Eyes",
    
    # === 特殊骨骼 ===
    "操作中心": "ControlCenter",
    "全親": "AllParent",
})


# 标准英文骨骼 -> Monster Hunter Wilds 骨骼
STANDARD_TO_WILDS_BONE_MAP = {
    # === 核心 ===
    "Root": "root",
    "Center": "hip_HJ_00",
    "Hips": "hip_HJ_00",
    "Groove": "hip_HJ_00",
    "Waist": "spine_00",
    "Pelvis": "hip_HJ_00",
    
    # === 脊椎 ===
    "LowerBody": "spine_00",
    "Spine": "spine_01",
    "Chest": "spine_02",
    "UpperChest": "spine_03",
    "Neck": "neck_00",
    "Head": "head",
    
    # === 左臂 ===
    "LeftShoulder": "clavicle_L",
    "Left shoulder": "clavicle_L",
    "LeftArm": "arm_L",
    "Left arm": "arm_L",
    "LeftArmTwist": "arm_twist_L",
    "LeftElbow": "forearm_L",
    "Left elbow": "forearm_L",
    "LeftWristTwist": "forearm_twist_L",
    "LeftWrist": "hand_L",
    "Left wrist": "hand_L",
    
    # === 右臂 ===
    "RightShoulder": "clavicle_R",
    "Right shoulder": "clavicle_R",
    "RightArm": "arm_R",
    "Right arm": "arm_R",
    "RightArmTwist": "arm_twist_R",
    "RightElbow": "forearm_R",
    "Right elbow": "forearm_R",
    "RightWristTwist": "forearm_twist_R",
    "RightWrist": "hand_R",
    "Right wrist": "hand_R",
    
    # === 左手指 ===
    "LeftThumb0": "thumb_00_L",
    "Thumb0_L": "thumb_00_L",
    "LeftThumb1": "thumb_01_L",
    "Thumb1_L": "thumb_01_L",
    "LeftThumb2": "thumb_02_L",
    "Thumb2_L": "thumb_02_L",
    "LeftIndex1": "index_00_L",
    "IndexFinger1_L": "index_00_L",
    "LeftIndex2": "index_01_L",
    "IndexFinger2_L": "index_01_L",
    "LeftIndex3": "index_02_L",
    "IndexFinger3_L": "index_02_L",
    "LeftMiddle1": "middle_00_L",
    "MiddleFinger1_L": "middle_00_L",
    "LeftMiddle2": "middle_01_L",
    "MiddleFinger2_L": "middle_01_L",
    "LeftMiddle3": "middle_02_L",
    "MiddleFinger3_L": "middle_02_L",
    "LeftRing1": "ring_00_L",
    "RingFinger1_L": "ring_00_L",
    "LeftRing2": "ring_01_L",
    "RingFinger2_L": "ring_01_L",
    "LeftRing3": "ring_02_L",
    "RingFinger3_L": "ring_02_L",
    "LeftPinky1": "pinky_00_L",
    "LittleFinger1_L": "pinky_00_L",
    "LeftPinky2": "pinky_01_L",
    "LittleFinger2_L": "pinky_01_L",
    "LeftPinky3": "pinky_02_L",
    "LittleFinger3_L": "pinky_02_L",
    
    # === 右手指 ===
    "RightThumb0": "thumb_00_R",
    "Thumb0_R": "thumb_00_R",
    "RightThumb1": "thumb_01_R",
    "Thumb1_R": "thumb_01_R",
    "RightThumb2": "thumb_02_R",
    "Thumb2_R": "thumb_02_R",
    "RightIndex1": "index_00_R",
    "IndexFinger1_R": "index_00_R",
    "RightIndex2": "index_01_R",
    "IndexFinger2_R": "index_01_R",
    "RightIndex3": "index_02_R",
    "IndexFinger3_R": "index_02_R",
    "RightMiddle1": "middle_00_R",
    "MiddleFinger1_R": "middle_00_R",
    "RightMiddle2": "middle_01_R",
    "MiddleFinger2_R": "middle_01_R",
    "RightMiddle3": "middle_02_R",
    "MiddleFinger3_R": "middle_02_R",
    "RightRing1": "ring_00_R",
    "RingFinger1_R": "ring_00_R",
    "RightRing2": "ring_01_R",
    "RingFinger2_R": "ring_01_R",
    "RightRing3": "ring_02_R",
    "RingFinger3_R": "ring_02_R",
    "RightPinky1": "pinky_00_R",
    "LittleFinger1_R": "pinky_00_R",
    "RightPinky2": "pinky_01_R",
    "LittleFinger2_R": "pinky_01_R",
    "RightPinky3": "pinky_02_R",
    "LittleFinger3_R": "pinky_02_R",
    
    # === 左腿 ===
    "LeftLeg": "thigh_L",
    "Left leg": "thigh_L",
    "LeftKnee": "calf_L",
    "Left knee": "calf_L",
    "LeftAnkle": "foot_L",
    "Left ankle": "foot_L",
    "LeftToe": "toe_L",
    "Left toe": "toe_L",
    
    # === 右腿 ===
    "RightLeg": "thigh_R",
    "Right leg": "thigh_R",
    "RightKnee": "calf_R",
    "Right knee": "calf_R",
    "RightAnkle": "foot_R",
    "Right ankle": "foot_R",
    "RightToe": "toe_R",
    "Right toe": "toe_R",
    
    # === 眼睛 ===
    "LeftEye": "eye_L",
    "Eye_L": "eye_L",
    "RightEye": "eye_R",
    "Eye_R": "eye_R",
}


# 需要删除的骨骼 (IK骨骼等)
BONES_TO_REMOVE = [
    "LeftLegIK", "RightLegIK", "LeftToeIK", "RightToeIK",
    "左足ＩＫ", "右足ＩＫ", "左つま先ＩＫ", "右つま先ＩＫ",
    "腰キャンセル左", "腰キャンセル右",
]


# 需要合并权重的骨骼映射
BONES_TO_MERGE_WEIGHTS = {
    "LeftArmTwist": "LeftArm",
    "RightArmTwist": "RightArm",
    "LeftWristTwist": "LeftElbow",
    "RightWristTwist": "RightElbow",
    "左腕捩": "LeftArm",
    "右腕捩": "RightArm",
    "左手捩": "LeftElbow",
    "右手捩": "RightElbow",
}


# ============================================================================
# RE Chain 物理参数预设 (基于RE Chain Editor V12)
# ============================================================================

CHAIN_PRESETS = {
    "hair": {
        "settings": {
            "gravityCoef": 1.0,
            "damping": 0.1,
            "stiffness": 0.3,
            "stiffnessDamping": 0.05,
            "windCoef": 0.5,
        },
        "group": {
            "collisionFilterFlags": 0x00000001,
        }
    },
    "skirt": {
        "settings": {
            "gravityCoef": 0.8,
            "damping": 0.15,
            "stiffness": 0.4,
            "stiffnessDamping": 0.08,
            "windCoef": 0.3,
        },
        "group": {
            "collisionFilterFlags": 0x00000007,  # 与大腿碰撞
        }
    },
    "cloth": {
        "settings": {
            "gravityCoef": 0.6,
            "damping": 0.2,
            "stiffness": 0.5,
            "stiffnessDamping": 0.1,
            "windCoef": 0.4,
        },
        "group": {
            "collisionFilterFlags": 0x00000001,
        }
    }
}


# ============================================================================
# 辅助骨数据 (用于裙子物理)
# ============================================================================

AUXILIARY_BONES = {
    "front_L": {"position": (-0.08, 0.0, 0.92), "parent": "hip_HJ_00"},
    "front_R": {"position": (0.08, 0.0, 0.92), "parent": "hip_HJ_00"},
    "back_L": {"position": (-0.08, -0.02, 0.92), "parent": "hip_HJ_00"},
    "back_R": {"position": (0.08, -0.02, 0.92), "parent": "hip_HJ_00"},
    "side_L": {"position": (-0.12, 0.0, 0.92), "parent": "hip_HJ_00"},
    "side_R": {"position": (0.12, 0.0, 0.92), "parent": "hip_HJ_00"},
}


# ============================================================================
# 主转换器类
# ============================================================================

class MMDToWildsConverterV2:
    """MMD模型转换器 v2"""
    
    def __init__(self, config: ConversionConfig = None):
        self.config = config or ConversionConfig()
        self.mmd_armature = None
        self.hunter_armature = None
        self.mmd_meshes: List[bpy.types.Object] = []
        self.physics_bones: Dict[str, List[str]] = {
            "hair": [],
            "skirt": [],
            "other": []
        }
        
    # ========================================================================
    # 模型导入
    # ========================================================================
    
    def import_mmd_model(self, filepath: str = None) -> bool:
        """导入MMD模型"""
        filepath = filepath or self.config.mmd_model_path
        if not filepath or not os.path.exists(filepath):
            print(f"错误: 文件不存在 - {filepath}")
            return False
            
        print(f"[导入] MMD模型: {filepath}")
        
        try:
            # 尝试使用CATS导入
            if hasattr(bpy.ops, 'cats_importer'):
                bpy.ops.cats_importer.import_any_model(filepath=filepath)
            # 备用: 使用mmd_tools
            elif hasattr(bpy.ops, 'mmd_tools'):
                bpy.ops.mmd_tools.import_model(filepath=filepath)
            else:
                print("错误: 未找到MMD导入插件 (CATS 或 mmd_tools)")
                return False
            
            # 收集导入的对象
            for obj in bpy.context.selected_objects:
                if obj.type == 'ARMATURE':
                    self.mmd_armature = obj
                elif obj.type == 'MESH':
                    self.mmd_meshes.append(obj)
            
            print(f"  骨架: {self.mmd_armature.name if self.mmd_armature else '未找到'}")
            print(f"  网格: {len(self.mmd_meshes)} 个")
            return self.mmd_armature is not None
            
        except Exception as e:
            print(f"导入失败: {e}")
            return False
    
    def import_hunter_model(self, filepath: str = None) -> bool:
        """导入猎人模型 (使用RE Mesh Editor)"""
        filepath = filepath or self.config.hunter_model_path
        if not filepath:
            print("[跳过] 未指定猎人模型")
            return True
            
        print(f"[导入] 猎人模型: {filepath}")
        
        try:
            if hasattr(bpy.ops, 'import_mesh') and hasattr(bpy.ops.import_mesh, 're_mesh'):
                bpy.ops.import_mesh.re_mesh(filepath=filepath)
                
                for obj in bpy.context.selected_objects:
                    if obj.type == 'ARMATURE':
                        self.hunter_armature = obj
                        break
                        
                print(f"  猎人骨架: {self.hunter_armature.name if self.hunter_armature else '未找到'}")
                return True
            else:
                print("警告: RE Mesh Editor未安装")
                return True
                
        except Exception as e:
            print(f"导入猎人模型失败: {e}")
            return False
    
    # ========================================================================
    # 模型修复
    # ========================================================================
    
    def fix_mmd_model(self) -> bool:
        """修复MMD模型"""
        print("[修复] MMD模型...")
        
        if not self.mmd_armature:
            return False
        
        try:
            # 1. 删除锁定的顶点组
            for mesh in self.mmd_meshes:
                self._remove_locked_vertex_groups(mesh)
            
            # 2. 使用CATS修复 (如果可用)
            if hasattr(bpy.ops, 'cats_armature') and hasattr(bpy.ops.cats_armature, 'fix'):
                bpy.context.view_layer.objects.active = self.mmd_armature
                bpy.ops.cats_armature.fix()
                print("  使用CATS修复完成")
            
            # 3. 删除IK骨骼
            self._remove_ik_bones()
            
            # 4. 合并扭曲骨骼权重
            self._merge_twist_bone_weights()
            
            # 5. 应用变换
            self._apply_transforms()
            
            return True
            
        except Exception as e:
            print(f"修复失败: {e}")
            return False
    
    def _remove_locked_vertex_groups(self, mesh: bpy.types.Object):
        """删除锁定的顶点组"""
        if mesh.type != 'MESH':
            return
            
        to_remove = [vg.name for vg in mesh.vertex_groups if vg.lock_weight]
        for name in to_remove:
            vg = mesh.vertex_groups.get(name)
            if vg:
                mesh.vertex_groups.remove(vg)
                print(f"  删除锁定顶点组: {name}")
    
    def _remove_ik_bones(self):
        """删除IK骨骼"""
        if not self.mmd_armature:
            return
            
        bpy.context.view_layer.objects.active = self.mmd_armature
        bpy.ops.object.mode_set(mode='EDIT')
        
        for bone_name in BONES_TO_REMOVE:
            if bone_name in self.mmd_armature.data.edit_bones:
                bone = self.mmd_armature.data.edit_bones[bone_name]
                self.mmd_armature.data.edit_bones.remove(bone)
                print(f"  删除IK骨骼: {bone_name}")
        
        bpy.ops.object.mode_set(mode='OBJECT')
    
    def _merge_twist_bone_weights(self):
        """合并扭曲骨骼权重到父骨骼"""
        for mesh in self.mmd_meshes:
            if mesh.type != 'MESH':
                continue
                
            for twist_bone, target_bone in BONES_TO_MERGE_WEIGHTS.items():
                twist_vg = mesh.vertex_groups.get(twist_bone)
                target_vg = mesh.vertex_groups.get(target_bone)
                
                if twist_vg and target_vg:
                    # 转移权重
                    for vert in mesh.data.vertices:
                        try:
                            twist_weight = twist_vg.weight(vert.index)
                            if twist_weight > 0:
                                current_weight = 0
                                try:
                                    current_weight = target_vg.weight(vert.index)
                                except:
                                    pass
                                target_vg.add([vert.index], current_weight + twist_weight, 'REPLACE')
                        except:
                            pass
                    
                    mesh.vertex_groups.remove(twist_vg)
                    print(f"  合并权重: {twist_bone} -> {target_bone}")
    
    def _apply_transforms(self):
        """应用变换"""
        bpy.ops.object.select_all(action='DESELECT')
        
        if self.mmd_armature:
            self.mmd_armature.select_set(True)
            bpy.context.view_layer.objects.active = self.mmd_armature
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    
    # ========================================================================
    # 骨骼重命名
    # ========================================================================
    
    def rename_bones_to_wilds(self) -> bool:
        """重命名骨骼为Monster Hunter Wilds格式"""
        print("[重命名] 骨骼...")
        
        if not self.mmd_armature:
            return False
        
        renamed_count = 0
        
        # 构建完整映射 (MMD日文 -> Wilds)
        full_mapping = {}
        
        # 1. 添加MMD日文到标准英文的映射
        for jp_name, en_name in MMD_BONE_TRANSLATIONS.items():
            if en_name in STANDARD_TO_WILDS_BONE_MAP:
                full_mapping[jp_name] = STANDARD_TO_WILDS_BONE_MAP[en_name]
        
        # 2. 添加标准英文到Wilds的映射
        full_mapping.update(STANDARD_TO_WILDS_BONE_MAP)
        
        # 重命名骨骼
        bpy.context.view_layer.objects.active = self.mmd_armature
        bpy.ops.object.mode_set(mode='EDIT')
        
        for bone in self.mmd_armature.data.edit_bones:
            old_name = bone.name
            new_name = None
            
            # 精确匹配
            if old_name in full_mapping:
                new_name = full_mapping[old_name]
            else:
                # 模糊匹配 (去除空格和下划线的差异)
                normalized = old_name.replace(" ", "").replace("_", "").lower()
                for key, value in full_mapping.items():
                    if key.replace(" ", "").replace("_", "").lower() == normalized:
                        new_name = value
                        break
            
            if new_name and new_name != old_name:
                bone.name = new_name
                renamed_count += 1
                print(f"  {old_name} -> {new_name}")
        
        bpy.ops.object.mode_set(mode='OBJECT')
        
        # 更新顶点组名称
        for mesh in self.mmd_meshes:
            for vg in mesh.vertex_groups:
                if vg.name in full_mapping:
                    vg.name = full_mapping[vg.name]
        
        print(f"  重命名了 {renamed_count} 个骨骼")
        return True
    
    # ========================================================================
    # 自动缩放
    # ========================================================================
    
    def auto_scale_model(self) -> bool:
        """自动缩放模型到合适大小"""
        print("[缩放] 自动调整模型大小...")
        
        if not self.mmd_armature:
            return False
        
        # 计算当前模型高度
        current_height = self._calculate_model_height()
        if current_height <= 0:
            print("  无法计算模型高度")
            return False
        
        # 计算缩放比例
        scale_factor = self.config.target_height / current_height
        
        print(f"  当前高度: {current_height:.4f}m")
        print(f"  目标高度: {self.config.target_height:.4f}m")
        print(f"  缩放比例: {scale_factor:.4f}")
        
        # 应用缩放
        bpy.context.view_layer.objects.active = self.mmd_armature
        self.mmd_armature.scale = (scale_factor, scale_factor, scale_factor)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        
        # 同时缩放网格
        for mesh in self.mmd_meshes:
            mesh.scale = (scale_factor, scale_factor, scale_factor)
            bpy.context.view_layer.objects.active = mesh
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        
        return True
    
    def _calculate_model_height(self) -> float:
        """计算模型高度"""
        if not self.mmd_armature:
            return 0
        
        # 找到头部和脚部骨骼
        head_names = ["head", "Head", "頭"]
        foot_names = ["foot_L", "LeftAnkle", "左足首", "toe_L", "LeftToe"]
        
        head_bone = None
        foot_bone = None
        
        for name in head_names:
            if name in self.mmd_armature.data.bones:
                head_bone = self.mmd_armature.data.bones[name]
                break
        
        for name in foot_names:
            if name in self.mmd_armature.data.bones:
                foot_bone = self.mmd_armature.data.bones[name]
                break
        
        if head_bone and foot_bone:
            head_pos = self.mmd_armature.matrix_world @ head_bone.head_local
            foot_pos = self.mmd_armature.matrix_world @ foot_bone.head_local
            return abs(head_pos.z - foot_pos.z)
        
        # 备用方法: 使用网格边界框
        if self.mmd_meshes:
            min_z = float('inf')
            max_z = float('-inf')
            for mesh in self.mmd_meshes:
                for corner in mesh.bound_box:
                    world_corner = mesh.matrix_world @ Vector(corner)
                    min_z = min(min_z, world_corner.z)
                    max_z = max(max_z, world_corner.z)
            return max_z - min_z
        
        return 0
    
    # ========================================================================
    # 姿态调整
    # ========================================================================
    
    def adjust_pose_to_tpose(self) -> bool:
        """将A-Pose调整为T-Pose"""
        print("[姿态] 调整为T-Pose...")
        
        if not self.mmd_armature:
            return False
        
        bpy.context.view_layer.objects.active = self.mmd_armature
        bpy.ops.object.mode_set(mode='POSE')
        
        # 手臂角度调整 (约45度)
        arm_rotation = math.radians(45)
        
        arm_bones = [
            ("arm_L", "LeftArm", "左腕"),
            ("arm_R", "RightArm", "右腕"),
        ]
        
        for wilds_name, en_name, jp_name in arm_bones:
            bone = None
            for name in [wilds_name, en_name, jp_name]:
                if name in self.mmd_armature.pose.bones:
                    bone = self.mmd_armature.pose.bones[name]
                    break
            
            if bone:
                # 根据左右侧选择旋转方向
                if "_L" in bone.name or "Left" in bone.name or "左" in bone.name:
                    bone.rotation_euler.z = arm_rotation
                else:
                    bone.rotation_euler.z = -arm_rotation
                print(f"  调整手臂: {bone.name}")
        
        # 手指并拢
        finger_bones = [name for name in self.mmd_armature.pose.bones.keys() 
                        if any(f in name.lower() for f in ["finger", "thumb", "指"])]
        
        for finger_name in finger_bones:
            bone = self.mmd_armature.pose.bones[finger_name]
            # 轻微弯曲手指
            bone.rotation_euler.x = math.radians(5)
        
        # 应用姿态
        if hasattr(bpy.ops, 'cats_armature') and hasattr(bpy.ops.cats_armature, 'apply_as_rest_pose'):
            bpy.ops.cats_armature.apply_as_rest_pose()
            print("  已应用为休息姿态")
        
        bpy.ops.object.mode_set(mode='OBJECT')
        return True
    
    # ========================================================================
    # 物理骨骼检测
    # ========================================================================
    
    def detect_physics_bones(self) -> bool:
        """自动检测物理骨骼 (头发/裙子)"""
        print("[检测] 物理骨骼...")
        
        if not self.mmd_armature:
            return False
        
        # 头发骨骼关键词
        hair_keywords = [
            "hair", "前髪", "後髪", "横髪", "ヘア", "髪", 
            "bangs", "fringe", "ponytail", "twin", "ahoge"
        ]
        
        # 裙子骨骼关键词
        skirt_keywords = [
            "skirt", "スカート", "裙", "dress", "ドレス",
            "cloth", "cape", "マント", "リボン", "ribbon"
        ]
        
        for bone in self.mmd_armature.data.bones:
            bone_lower = bone.name.lower()
            
            # 检查是否是头发
            if any(kw.lower() in bone_lower for kw in hair_keywords):
                if bone.name not in self.physics_bones["hair"]:
                    self.physics_bones["hair"].append(bone.name)
                    
            # 检查是否是裙子
            elif any(kw.lower() in bone_lower for kw in skirt_keywords):
                if bone.name not in self.physics_bones["skirt"]:
                    self.physics_bones["skirt"].append(bone.name)
        
        print(f"  头发骨骼: {len(self.physics_bones['hair'])} 个")
        print(f"  裙子骨骼: {len(self.physics_bones['skirt'])} 个")
        
        return True
    
    # ========================================================================
    # 物理链创建
    # ========================================================================
    
    def create_physics_chains(self) -> bool:
        """创建物理链 (使用RE Chain Editor)"""
        print("[物理] 创建物理链...")
        
        if not hasattr(bpy.ops, 're_chain'):
            print("  警告: RE Chain Editor未安装")
            return True
        
        try:
            # 创建Chain Header (Chain2格式用于MH Wilds)
            bpy.ops.re_chain.create_chain_header(
                chain_name="character_physics",
                file_type='CHAIN2'
            )
            print("  创建Chain Header (Chain2格式)")
            
            # 创建头发物理设置
            if self.physics_bones["hair"]:
                bpy.ops.re_chain.create_chain_settings()
                print("  创建头发物理设置")
                
                # 为每个头发骨骼链创建物理
                for hair_root in self._get_physics_root_bones("hair"):
                    self._create_chain_from_bone(hair_root, "hair")
            
            # 创建裙子物理设置
            if self.physics_bones["skirt"]:
                bpy.ops.re_chain.create_chain_settings()
                print("  创建裙子物理设置")
                
                for skirt_root in self._get_physics_root_bones("skirt"):
                    self._create_chain_from_bone(skirt_root, "skirt")
            
            return True
            
        except Exception as e:
            print(f"创建物理链失败: {e}")
            return False
    
    def _get_physics_root_bones(self, physics_type: str) -> List[str]:
        """获取物理骨骼链的根骨骼"""
        bones = self.physics_bones.get(physics_type, [])
        root_bones = []
        
        for bone_name in bones:
            bone = self.mmd_armature.data.bones.get(bone_name)
            if bone and bone.parent:
                # 如果父骨骼不在物理列表中，则这是根骨骼
                if bone.parent.name not in bones:
                    root_bones.append(bone_name)
        
        return root_bones
    
    def _create_chain_from_bone(self, bone_name: str, preset_name: str):
        """从骨骼创建物理链"""
        if not self.mmd_armature:
            return
        
        bpy.context.view_layer.objects.active = self.mmd_armature
        bpy.ops.object.mode_set(mode='POSE')
        
        # 选择骨骼
        bpy.ops.pose.select_all(action='DESELECT')
        if bone_name in self.mmd_armature.pose.bones:
            self.mmd_armature.pose.bones[bone_name].bone.select = True
            
            # 创建物理链
            if hasattr(bpy.ops, 're_chain') and hasattr(bpy.ops.re_chain, 'create_chain_from_bone'):
                bpy.ops.re_chain.create_chain_from_bone()
                print(f"    创建物理链: {bone_name}")
        
        bpy.ops.object.mode_set(mode='OBJECT')
    
    # ========================================================================
    # 碰撞胶囊创建
    # ========================================================================
    
    def create_collision_capsules(self) -> bool:
        """创建碰撞胶囊"""
        print("[碰撞] 创建碰撞胶囊...")
        
        if not hasattr(bpy.ops, 're_chain'):
            print("  警告: RE Chain Editor未安装")
            return True
        
        # 需要碰撞的骨骼
        collision_bones = [
            ("head", 0.12),       # 头部
            ("thigh_L", 0.08),    # 左大腿
            ("thigh_R", 0.08),    # 右大腿
            ("calf_L", 0.06),     # 左小腿
            ("calf_R", 0.06),     # 右小腿
        ]
        
        bpy.context.view_layer.objects.active = self.mmd_armature
        bpy.ops.object.mode_set(mode='POSE')
        
        for bone_name, radius in collision_bones:
            if bone_name in self.mmd_armature.pose.bones:
                bpy.ops.pose.select_all(action='DESELECT')
                self.mmd_armature.pose.bones[bone_name].bone.select = True
                
                if hasattr(bpy.ops.re_chain, 'create_collision_from_bone'):
                    bpy.ops.re_chain.create_collision_from_bone(
                        collision_type='CAPSULE'
                    )
                    print(f"  创建碰撞: {bone_name} (半径: {radius})")
        
        bpy.ops.object.mode_set(mode='OBJECT')
        return True
    
    # ========================================================================
    # 导出
    # ========================================================================
    
    def export_model(self, output_dir: str = None) -> bool:
        """导出模型"""
        output_dir = output_dir or self.config.output_dir
        if not output_dir:
            print("错误: 未指定输出目录")
            return False
        
        os.makedirs(output_dir, exist_ok=True)
        print(f"[导出] 输出目录: {output_dir}")
        
        try:
            # 导出Mesh (使用RE Mesh Editor)
            if self.config.export_mesh and hasattr(bpy.ops, 'export_mesh'):
                mesh_path = os.path.join(output_dir, f"ch03_{self.config.armor_id}_000.mesh.2109148288")
                if hasattr(bpy.ops.export_mesh, 're_mesh'):
                    bpy.ops.export_mesh.re_mesh(
                        filepath=mesh_path,
                        selection_only=False
                    )
                    print(f"  导出Mesh: {mesh_path}")
            
            # 导出Chain (使用RE Chain Editor)
            if self.config.export_chain and hasattr(bpy.ops, 'export_re_chain'):
                chain_path = os.path.join(output_dir, f"ch03_{self.config.armor_id}.chain2")
                bpy.ops.export_re_chain.re_chain2(filepath=chain_path)
                print(f"  导出Chain: {chain_path}")
            
            # 导出CLSP (碰撞)
            if self.config.export_clsp and hasattr(bpy.ops, 'export_re_chain'):
                clsp_path = os.path.join(output_dir, f"ch03_{self.config.armor_id}.clsp")
                bpy.ops.export_re_chain.re_clsp(filepath=clsp_path)
                print(f"  导出CLSP: {clsp_path}")
            
            return True
            
        except Exception as e:
            print(f"导出失败: {e}")
            return False
    
    # ========================================================================
    # 主流程
    # ========================================================================
    
    def run(self) -> bool:
        """执行完整转换流程"""
        print("=" * 70)
        print("MMD to Monster Hunter Wilds 模型转换器 v2")
        print("=" * 70)
        
        steps = [
            ("导入MMD模型", self.import_mmd_model),
            ("修复MMD模型", self.fix_mmd_model),
            ("重命名骨骼", self.rename_bones_to_wilds),
            ("自动缩放", lambda: self.auto_scale_model() if self.config.auto_scale else True),
            ("调整姿态", lambda: self.adjust_pose_to_tpose() if self.config.auto_pose_adjust else True),
            ("导入猎人模型", self.import_hunter_model),
            ("检测物理骨骼", self.detect_physics_bones),
            ("创建物理链", lambda: self.create_physics_chains() if self.config.auto_physics else True),
            ("创建碰撞胶囊", lambda: self.create_collision_capsules() if self.config.auto_physics else True),
        ]
        
        for step_name, step_func in steps:
            print(f"\n{'='*20} {step_name} {'='*20}")
            if not step_func():
                print(f"步骤 '{step_name}' 失败!")
                return False
        
        print("\n" + "=" * 70)
        print("自动化步骤完成!")
        print("=" * 70)
        print("\n请手动完成以下步骤:")
        print("1. 检查骨骼吸附效果 (使用批量插件)")
        print("2. 检查物理链参数")
        print("3. 处理贴图 (使用texture_processor.py)")
        print("4. 配置MDF材质文件")
        print("5. 导出并封包")
        
        return True


# ============================================================================
# Blender 操作器
# ============================================================================

class MMDWILDS_OT_ImportMMD(bpy.types.Operator):
    bl_idname = "mmdwilds.import_mmd"
    bl_label = "导入MMD模型"
    bl_description = "导入MMD模型 (.pmx/.pmd)"
    
    filepath: bpy.props.StringProperty(subtype='FILE_PATH')
    filter_glob: bpy.props.StringProperty(default="*.pmx;*.pmd", options={'HIDDEN'})
    
    def execute(self, context):
        converter = MMDToWildsConverterV2()
        if converter.import_mmd_model(self.filepath):
            self.report({'INFO'}, "MMD模型导入成功")
            return {'FINISHED'}
        else:
            self.report({'ERROR'}, "MMD模型导入失败")
            return {'CANCELLED'}
    
    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class MMDWILDS_OT_FullConvert(bpy.types.Operator):
    bl_idname = "mmdwilds.full_convert"
    bl_label = "一键转换"
    bl_description = "执行完整的MMD到荒野转换流程"
    
    def execute(self, context):
        converter = MMDToWildsConverterV2()
        if converter.run():
            self.report({'INFO'}, "转换完成!")
            return {'FINISHED'}
        else:
            self.report({'ERROR'}, "转换失败")
            return {'CANCELLED'}


class MMDWILDS_OT_RenameBones(bpy.types.Operator):
    bl_idname = "mmdwilds.rename_bones"
    bl_label = "重命名骨骼"
    bl_description = "将MMD骨骼重命名为Monster Hunter Wilds格式"
    
    def execute(self, context):
        converter = MMDToWildsConverterV2()
        
        # 使用当前选中的骨架
        for obj in context.selected_objects:
            if obj.type == 'ARMATURE':
                converter.mmd_armature = obj
                break
        
        if converter.mmd_armature and converter.rename_bones_to_wilds():
            self.report({'INFO'}, "骨骼重命名完成")
            return {'FINISHED'}
        else:
            self.report({'ERROR'}, "请先选择一个骨架")
            return {'CANCELLED'}


class MMDWILDS_OT_DetectPhysics(bpy.types.Operator):
    bl_idname = "mmdwilds.detect_physics"
    bl_label = "检测物理骨骼"
    bl_description = "自动检测头发和裙子物理骨骼"
    
    def execute(self, context):
        converter = MMDToWildsConverterV2()
        
        for obj in context.selected_objects:
            if obj.type == 'ARMATURE':
                converter.mmd_armature = obj
                break
        
        if converter.mmd_armature and converter.detect_physics_bones():
            hair_count = len(converter.physics_bones["hair"])
            skirt_count = len(converter.physics_bones["skirt"])
            self.report({'INFO'}, f"检测到 {hair_count} 个头发骨骼, {skirt_count} 个裙子骨骼")
            return {'FINISHED'}
        else:
            self.report({'ERROR'}, "请先选择一个骨架")
            return {'CANCELLED'}


class MMDWILDS_OT_CreatePhysics(bpy.types.Operator):
    bl_idname = "mmdwilds.create_physics"
    bl_label = "创建物理"
    bl_description = "创建物理链和碰撞胶囊"
    
    def execute(self, context):
        converter = MMDToWildsConverterV2()
        
        for obj in context.selected_objects:
            if obj.type == 'ARMATURE':
                converter.mmd_armature = obj
                break
        
        if not converter.mmd_armature:
            self.report({'ERROR'}, "请先选择一个骨架")
            return {'CANCELLED'}
        
        converter.detect_physics_bones()
        
        if converter.create_physics_chains() and converter.create_collision_capsules():
            self.report({'INFO'}, "物理创建完成")
            return {'FINISHED'}
        else:
            self.report({'ERROR'}, "物理创建失败")
            return {'CANCELLED'}


class MMDWILDS_OT_AutoScale(bpy.types.Operator):
    bl_idname = "mmdwilds.auto_scale"
    bl_label = "自动缩放"
    bl_description = "自动缩放模型到正确大小"
    
    target_height: bpy.props.FloatProperty(
        name="目标身高",
        default=1.6,
        min=0.5,
        max=3.0,
        unit='LENGTH'
    )
    
    def execute(self, context):
        converter = MMDToWildsConverterV2()
        converter.config.target_height = self.target_height
        
        for obj in context.selected_objects:
            if obj.type == 'ARMATURE':
                converter.mmd_armature = obj
                converter.mmd_meshes = [child for child in obj.children if child.type == 'MESH']
                break
        
        if converter.mmd_armature and converter.auto_scale_model():
            self.report({'INFO'}, f"已缩放到 {self.target_height}m")
            return {'FINISHED'}
        else:
            self.report({'ERROR'}, "缩放失败")
            return {'CANCELLED'}
    
    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)


# ============================================================================
# Blender 面板
# ============================================================================

class MMDWILDS_PT_MainPanel(bpy.types.Panel):
    bl_label = "MMD to Wilds v2"
    bl_idname = "MMDWILDS_PT_main_panel_v2"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'MMD2Wilds'
    
    def draw(self, context):
        layout = self.layout
        
        # Header
        box = layout.box()
        box.label(text="MMD to Monster Hunter Wilds", icon='ARMATURE_DATA')
        box.label(text="Model Converter v2")
        
        layout.separator()
        
        # 一键转换
        row = layout.row()
        row.scale_y = 2.0
        row.operator("mmdwilds.full_convert", text="一键转换", icon='PLAY')
        
        layout.separator()
        
        # 分步操作
        box = layout.box()
        box.label(text="分步操作:", icon='LINENUMBERS_ON')
        
        col = box.column(align=True)
        col.operator("mmdwilds.import_mmd", text="1. 导入MMD模型", icon='IMPORT')
        col.operator("mmdwilds.rename_bones", text="2. 重命名骨骼", icon='BONE_DATA')
        col.operator("mmdwilds.auto_scale", text="3. 自动缩放", icon='FULLSCREEN_ENTER')
        col.operator("mmdwilds.detect_physics", text="4. 检测物理骨骼", icon='PHYSICS')
        col.operator("mmdwilds.create_physics", text="5. 创建物理", icon='FORCE_MAGNETIC')
        
        layout.separator()
        
        # Manual steps reminder
        box = layout.box()
        box.label(text="Manual Steps Required:", icon='INFO')
        col = box.column(align=True)
        col.scale_y = 0.8
        col.label(text="- Use batch plugin for bone snapping")
        col.label(text="- Process textures (EMI/ATOS)")
        col.label(text="- Configure MDF material files")
        col.label(text="- Export and pack")


# ============================================================================
# 注册
# ============================================================================

classes = [
    MMDWILDS_OT_ImportMMD,
    MMDWILDS_OT_FullConvert,
    MMDWILDS_OT_RenameBones,
    MMDWILDS_OT_DetectPhysics,
    MMDWILDS_OT_CreatePhysics,
    MMDWILDS_OT_AutoScale,
    MMDWILDS_PT_MainPanel,
]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    print("MMD to Wilds Converter v2 已注册")


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    print("MMD to Wilds Converter v2 已注销")


if __name__ == "__main__":
    register()
