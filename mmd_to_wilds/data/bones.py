# -*- coding: utf-8 -*-
"""Bone name dictionaries: MMD JP <-> Standard EN <-> Monster Hunter Wilds.

Wilds bone names are taken from V.A.L.I.S.'s `lua bone system` joints list
(via BStemplefix/joints.lua) which is reverse-engineered from real
`natives/STM/BoneSystem/*.fbxskel.7` files. Total: 205 joints including
helper joints (`_HJ_`) and twist bones.
"""
from collections import OrderedDict


MMD_BONE_TRANSLATIONS = OrderedDict({
    "全ての親": "Root",
    "操作中心": "ControlCenter",
    "全親": "AllParent",
    "センター": "Center",
    "グルーブ": "Groove",
    "腰": "Waist",
    "下半身": "LowerBody",
    "上半身": "Spine",
    "上半身2": "Chest",
    "上半身3": "UpperChest",
    "首": "Neck",
    "頭": "Head",
    # 左臂
    "左肩": "LeftShoulder",
    "左腕": "LeftArm",
    "左腕捩": "LeftArmTwist",
    "左ひじ": "LeftElbow",
    "左手捩": "LeftWristTwist",
    "左手首": "LeftWrist",
    # 右臂
    "右肩": "RightShoulder",
    "右腕": "RightArm",
    "右腕捩": "RightArmTwist",
    "右ひじ": "RightElbow",
    "右手捩": "RightWristTwist",
    "右手首": "RightWrist",
    # 左手指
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
    # 右手指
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
    # 左腿
    "左足": "LeftLeg",
    "左ひざ": "LeftKnee",
    "左足首": "LeftAnkle",
    "左つま先": "LeftToe",
    "左足ＩＫ": "LeftLegIK",
    "左つま先ＩＫ": "LeftToeIK",
    "左足D": "LeftLegD",
    "左ひざD": "LeftKneeD",
    "左足首D": "LeftAnkleD",
    # 右腿
    "右足": "RightLeg",
    "右ひざ": "RightKnee",
    "右足首": "RightAnkle",
    "右つま先": "RightToe",
    "右足ＩＫ": "RightLegIK",
    "右つま先ＩＫ": "RightToeIK",
    "右足D": "RightLegD",
    "右ひざD": "RightKneeD",
    "右足首D": "RightAnkleD",
    # 眼
    "左目": "LeftEye",
    "右目": "RightEye",
    "両目": "Eyes",
})


# Standard EN -> Real Wilds bone name (from BStemplefix joints.lua).
# MMD's two-segment lower leg (ひざ + 足首) maps to Wilds' three-segment
# (L_Knee + L_Shin + L_Foot) — the closest MMD analog of L_Knee is the
# MMD knee bone, and MMD's 足首 (ankle) becomes L_Foot (Wilds has no
# explicit ankle, only foot + instep).
STANDARD_TO_WILDS_BONE_MAP = {
    "Root": "root",
    "Center": "Hip",
    "Hips": "Hip",
    "Groove": "Hip",
    "Waist": "Hip",
    "Pelvis": "Hip",
    "LowerBody": "Hip",
    "Spine": "Spine_0",
    "Chest": "Spine_1",
    "UpperChest": "Spine_2",
    "Neck": "Neck_0",
    "Head": "Head",
    # 左臂
    "LeftShoulder": "L_Shoulder",
    "Left shoulder": "L_Shoulder",
    "LeftArm": "L_UpperArm",
    "Left arm": "L_UpperArm",
    "LeftArmTwist": "L_UpperArmTwist_HJ_00",
    "LeftElbow": "L_Forearm",
    "Left elbow": "L_Forearm",
    "LeftWristTwist": "L_ForearmTwist_HJ_00",
    "LeftWrist": "L_Hand",
    "Left wrist": "L_Hand",
    # 右臂
    "RightShoulder": "R_Shoulder",
    "Right shoulder": "R_Shoulder",
    "RightArm": "R_UpperArm",
    "Right arm": "R_UpperArm",
    "RightArmTwist": "R_UpperArmTwist_HJ_00",
    "RightElbow": "R_Forearm",
    "Right elbow": "R_Forearm",
    "RightWristTwist": "R_ForearmTwist_HJ_00",
    "RightWrist": "R_Hand",
    "Right wrist": "R_Hand",
    # 左手指 (Wilds uses Thumb1..3, IndexF/MiddleF/RingF/PinkyF 1..3)
    "LeftThumb0": "L_Thumb1",       # MMD thumb 0 ≈ Wilds Thumb1
    "Thumb0_L": "L_Thumb1",
    "LeftThumb1": "L_Thumb2",
    "Thumb1_L": "L_Thumb2",
    "LeftThumb2": "L_Thumb3",
    "Thumb2_L": "L_Thumb3",
    "LeftIndex1": "L_IndexF1",
    "IndexFinger1_L": "L_IndexF1",
    "LeftIndex2": "L_IndexF2",
    "IndexFinger2_L": "L_IndexF2",
    "LeftIndex3": "L_IndexF3",
    "IndexFinger3_L": "L_IndexF3",
    "LeftMiddle1": "L_MiddleF1",
    "MiddleFinger1_L": "L_MiddleF1",
    "LeftMiddle2": "L_MiddleF2",
    "MiddleFinger2_L": "L_MiddleF2",
    "LeftMiddle3": "L_MiddleF3",
    "MiddleFinger3_L": "L_MiddleF3",
    "LeftRing1": "L_RingF1",
    "RingFinger1_L": "L_RingF1",
    "LeftRing2": "L_RingF2",
    "RingFinger2_L": "L_RingF2",
    "LeftRing3": "L_RingF3",
    "RingFinger3_L": "L_RingF3",
    "LeftPinky1": "L_PinkyF1",
    "LittleFinger1_L": "L_PinkyF1",
    "LeftPinky2": "L_PinkyF2",
    "LittleFinger2_L": "L_PinkyF2",
    "LeftPinky3": "L_PinkyF3",
    "LittleFinger3_L": "L_PinkyF3",
    # 右手指
    "RightThumb0": "R_Thumb1",
    "Thumb0_R": "R_Thumb1",
    "RightThumb1": "R_Thumb2",
    "Thumb1_R": "R_Thumb2",
    "RightThumb2": "R_Thumb3",
    "Thumb2_R": "R_Thumb3",
    "RightIndex1": "R_IndexF1",
    "IndexFinger1_R": "R_IndexF1",
    "RightIndex2": "R_IndexF2",
    "IndexFinger2_R": "R_IndexF2",
    "RightIndex3": "R_IndexF3",
    "IndexFinger3_R": "R_IndexF3",
    "RightMiddle1": "R_MiddleF1",
    "MiddleFinger1_R": "R_MiddleF1",
    "RightMiddle2": "R_MiddleF2",
    "MiddleFinger2_R": "R_MiddleF2",
    "RightMiddle3": "R_MiddleF3",
    "MiddleFinger3_R": "R_MiddleF3",
    "RightRing1": "R_RingF1",
    "RingFinger1_R": "R_RingF1",
    "RightRing2": "R_RingF2",
    "RingFinger2_R": "R_RingF2",
    "RightRing3": "R_RingF3",
    "RingFinger3_R": "R_RingF3",
    "RightPinky1": "R_PinkyF1",
    "LittleFinger1_R": "R_PinkyF1",
    "RightPinky2": "R_PinkyF2",
    "LittleFinger2_R": "R_PinkyF2",
    "RightPinky3": "R_PinkyF3",
    "LittleFinger3_R": "R_PinkyF3",
    # 左腿  (Wilds: Thigh -> Knee -> Shin -> Foot -> Instep -> Toe)
    "LeftLeg": "L_Thigh",
    "Left leg": "L_Thigh",
    "LeftKnee": "L_Knee",
    "Left knee": "L_Knee",
    "LeftAnkle": "L_Foot",
    "Left ankle": "L_Foot",
    "LeftToe": "L_Toe",
    "Left toe": "L_Toe",
    # 右腿
    "RightLeg": "R_Thigh",
    "Right leg": "R_Thigh",
    "RightKnee": "R_Knee",
    "Right knee": "R_Knee",
    "RightAnkle": "R_Foot",
    "Right ankle": "R_Foot",
    "RightToe": "R_Toe",
    "Right toe": "R_Toe",
    # 眼
    "LeftEye": "L_Eye",
    "Eye_L": "L_Eye",
    "RightEye": "R_Eye",
    "Eye_R": "R_Eye",
}


BONES_TO_REMOVE = [
    "LeftLegIK", "RightLegIK", "LeftToeIK", "RightToeIK",
    "左足ＩＫ", "右足ＩＫ", "左つま先ＩＫ", "右つま先ＩＫ",
    "腰キャンセル左", "腰キャンセル右",
]


# MMD twist bones are merged into the upstream Wilds bone — Wilds has its
# own `_Twist_HJ_*` joints driven by helper-joint constraints, so MMD's
# extra twist segment isn't needed.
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


# Full Wilds joint list (205 bones) — exported from BStemplefix joints.lua.
# Use this to validate that user-imported armatures look sane and to
# auto-fill the Hunter reference armature when the user hasn't loaded one.
WILDS_FULL_JOINT_LIST = (
    "root", "Hip",
    "Spine_0", "Spine_1", "Spine_2",
    "Neck_0", "Neck_1", "Head",
    "R_Eye", "L_Eye",
    "HeadRX_HJ_01", "Neck_1_HJ_00", "Neck_0_HJ_00",
    # Left arm + fingers + HJ chain
    "L_Shoulder", "L_UpperArm", "L_Forearm", "L_Hand",
    "L_Thumb1", "L_Thumb2", "L_Thumb3",
    "L_Thumb_HJ_02", "L_Thumb_HJ_01", "L_Thumb_HJ_00", "L_Thumb_HJ_03",
    "L_IndexF1", "L_IndexF2", "L_IndexF3",
    "L_IndexF_HJ_03", "L_IndexF_HJ_02", "L_IndexF_HJ_00", "L_IndexF_HJ_01", "L_IndexF_HJ_04",
    "L_MiddleF1", "L_MiddleF2", "L_MiddleF3",
    "L_MiddleF_HJ_03", "L_MiddleF_HJ_02", "L_MiddleF_HJ_00", "L_MiddleF_HJ_01", "L_MiddleF_HJ_04",
    "L_Palm",
    "L_RingF1", "L_RingF2", "L_RingF3",
    "L_RingF_HJ_03", "L_RingF_HJ_02", "L_RingF_HJ_00", "L_RingF_HJ_01", "L_RingF_HJ_04",
    "L_PinkyF1", "L_PinkyF2", "L_PinkyF3",
    "L_PinkyF_HJ_03", "L_PinkyF_HJ_02", "L_PinkyF_HJ_00", "L_PinkyF_HJ_01", "L_PinkyF_HJ_04",
    "L_Hand_HJ_01", "L_HandRZ_HJ_00", "L_Hand_HJ_00",
    "L_ForearmTwist_HJ_02", "L_ForearmRY_HJ_00", "L_ForearmRY_HJ_01",
    "L_ForearmTwist_HJ_01", "L_ForearmTwist_HJ_00",
    "L_Forearm_HJ_00", "L_Elbow_HJ_00",
    "L_UpperArmTwist_HJ_00", "L_UpperArmTwist_HJ_01",
    "L_Triceps_HJ_00", "L_Biceps_HJ_00", "L_Biceps_HJ_01",
    "L_UpperArmTwist_HJ_02", "L_ForearmDouble_HJ_00",
    "L_UpperArm_HJ_00",
    "L_Deltoid_HJ_00", "L_Deltoid_HJ_01", "L_Deltoid_HJ_02",
    "L_Shoulder_HJ_00", "L_UpperArmDouble_HJ_00",
    # Right arm (symmetric)
    "R_Shoulder", "R_UpperArm", "R_Forearm", "R_Hand",
    "R_Thumb1", "R_Thumb2", "R_Thumb3",
    "R_Thumb_HJ_02", "R_Thumb_HJ_01", "R_Thumb_HJ_00", "R_Thumb_HJ_03",
    "R_IndexF1", "R_IndexF2", "R_IndexF3",
    "R_IndexF_HJ_03", "R_IndexF_HJ_02", "R_IndexF_HJ_00", "R_IndexF_HJ_01", "R_IndexF_HJ_04",
    "R_MiddleF1", "R_MiddleF2", "R_MiddleF3",
    "R_MiddleF_HJ_03", "R_MiddleF_HJ_02", "R_MiddleF_HJ_00", "R_MiddleF_HJ_01", "R_MiddleF_HJ_04",
    "R_Palm",
    "R_RingF1", "R_RingF2", "R_RingF3",
    "R_RingF_HJ_03", "R_RingF_HJ_02", "R_RingF_HJ_00", "R_RingF_HJ_01", "R_RingF_HJ_04",
    "R_PinkyF1", "R_PinkyF2", "R_PinkyF3",
    "R_PinkyF_HJ_03", "R_PinkyF_HJ_02", "R_PinkyF_HJ_00", "R_PinkyF_HJ_01", "R_PinkyF_HJ_04",
    "R_Hand_HJ_01", "R_HandRZ_HJ_00", "R_Hand_HJ_00",
    "R_ForearmTwist_HJ_02", "R_ForearmRY_HJ_00", "R_ForearmRY_HJ_01",
    "R_ForearmTwist_HJ_01", "R_ForearmTwist_HJ_00",
    "R_Forearm_HJ_00", "R_Elbow_HJ_00",
    "R_UpperArmTwist_HJ_00", "R_UpperArmTwist_HJ_01",
    "R_Triceps_HJ_00", "R_Biceps_HJ_00", "R_Biceps_HJ_01",
    "R_UpperArmTwist_HJ_02", "R_ForearmDouble_HJ_00",
    "R_UpperArm_HJ_00",
    "R_Deltoid_HJ_00", "R_Deltoid_HJ_01", "R_Deltoid_HJ_02",
    "R_Shoulder_HJ_00", "R_UpperArmDouble_HJ_00",
    # Torso helper joints
    "L_Traps_HJ_00", "L_Traps_HJ_01", "L_Pec_HJ_00", "L_Pec_HJ_01",
    "L_Lats_HJ_00", "L_Lats_HJ_01",
    "R_Traps_HJ_00", "R_Traps_HJ_01", "R_Pec_HJ_00", "R_Pec_HJ_01",
    "R_Lats_HJ_00", "R_Lats_HJ_01",
    "Spine_2_HJ_00",
    "R_Bust_HJ_00", "R_Bust_HJ_01", "L_Bust_HJ_00", "L_Bust_HJ_01",
    "Spine_1_HJ_00", "Spine_0_HJ_00",
    # Legs
    "L_Thigh", "L_Knee", "L_Shin", "L_Foot", "L_Instep", "L_Toe",
    "L_Foot_HJ_00", "L_Calf_HJ_00", "L_Shin_HJ_00", "L_Shin_HJ_01",
    "L_Knee_HJ_00", "L_KneeDouble_HJ_00", "L_KneeRX_HJ_00",
    "L_ThighTwist_HJ_00", "L_ThighTwist_HJ_01", "L_ThighTwist_HJ_02",
    "R_Thigh", "R_Knee", "R_Shin", "R_Foot", "R_Instep", "R_Toe",
    "R_Foot_HJ_00", "R_Calf_HJ_00", "R_Shin_HJ_00", "R_Shin_HJ_01",
    "R_KneeRX_HJ_00", "R_Knee_HJ_00", "R_KneeDouble_HJ_00",
    "R_ThighTwist_HJ_00", "R_ThighTwist_HJ_01", "R_ThighTwist_HJ_02",
    "L_ThighRZ_HJ_00", "L_ThighRZ_HJ_01",
    "R_ThighRZ_HJ_00", "R_ThighRZ_HJ_01",
    "L_Hip_HJ_00", "L_Hip_HJ_01", "R_Hip_HJ_00", "R_Hip_HJ_01",
    "L_ThighRX_HJ_00", "L_ThighRX_HJ_01",
    "R_ThighRX_HJ_00", "R_ThighRX_HJ_01",
    "Hip_HJ_00", "Ground_Angle",
)


def build_full_mmd_to_wilds_map() -> dict:
    """Compose MMD JP + Unity Humanoid + VRM + standard EN -> Wilds dict.

    Walked in priority order: source-format-specific entries first
    (MMD JP, Unity PascalCase, VRM camelCase), then Standard EN entries
    overlay on top so they win for direct Standard EN -> Wilds lookups.
    """
    # Local import keeps data/ modules side-effect free at import time.
    from .humanoid import build_humanoid_to_standard

    humanoid_to_standard = build_humanoid_to_standard()

    full = {}

    # MMD JP -> Wilds (via Standard EN)
    for jp_name, en_name in MMD_BONE_TRANSLATIONS.items():
        if en_name in STANDARD_TO_WILDS_BONE_MAP:
            full[jp_name] = STANDARD_TO_WILDS_BONE_MAP[en_name]

    # Unity Humanoid / VRM / Mixamo -> Wilds (via Standard EN)
    for src_name, en_name in humanoid_to_standard.items():
        if en_name in STANDARD_TO_WILDS_BONE_MAP:
            full[src_name] = STANDARD_TO_WILDS_BONE_MAP[en_name]

    # Standard EN direct lookups last (overlay)
    full.update(STANDARD_TO_WILDS_BONE_MAP)
    return full
