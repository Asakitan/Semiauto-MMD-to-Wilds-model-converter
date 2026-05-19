# -*- coding: utf-8 -*-
"""VRChat / VRM humanoid bone names mapped to our Standard EN intermediate.

VRC / VRM avatars come in two main flavours:
  - Unity Humanoid (used by VRChat .fbx avatars): PascalCase names like
    `Hips`, `LeftUpperArm`, `LeftThumbProximal`, etc. Fingers are 4-segment
    (Metacarpal/Proximal/Intermediate/Distal).
  - VRM 1.0 (UniVRM): camelCase names like `hips`, `leftUpperArm`,
    `leftThumbProximal`. Same hierarchy as Unity but different casing.

Once translated to Standard EN, the bone goes through the same
STANDARD_TO_WILDS_BONE_MAP as MMD-sourced bones.

Sources:
  - VRChat rig requirements (creators.vrchat.com / hazre/VRC2NeosBones)
  - vrm-c/vrm-specification VRMC_vrm-1.0/humanoid.md
"""
from collections import OrderedDict


# ============================================================
# Unity Humanoid (VRChat avatars)
# ============================================================
UNITY_HUMANOID_TO_STANDARD: "OrderedDict[str, str]" = OrderedDict({
    # Torso
    "Hips": "Hips",
    "Spine": "Spine",
    "Chest": "Chest",
    "UpperChest": "UpperChest",
    "Neck": "Neck",
    "Head": "Head",
    "Jaw": "Jaw",
    "LeftEye": "LeftEye",
    "RightEye": "RightEye",
    # Arms
    "LeftShoulder": "LeftShoulder",
    "LeftUpperArm": "LeftArm",
    "LeftLowerArm": "LeftElbow",
    "LeftHand": "LeftWrist",
    "RightShoulder": "RightShoulder",
    "RightUpperArm": "RightArm",
    "RightLowerArm": "RightElbow",
    "RightHand": "RightWrist",
    # Legs
    "LeftUpperLeg": "LeftLeg",
    "LeftLowerLeg": "LeftKnee",
    "LeftFoot": "LeftAnkle",
    "LeftToes": "LeftToe",
    "RightUpperLeg": "RightLeg",
    "RightLowerLeg": "RightKnee",
    "RightFoot": "RightAnkle",
    "RightToes": "RightToe",
    # Fingers — Unity Humanoid has 4 segments (Metacarpal optional, Proximal/Intermediate/Distal).
    # We collapse to MMD's 3-segment Thumb0/1/2 and Index/Middle/Ring/Pinky 1/2/3.
    "LeftThumbProximal": "LeftThumb0",
    "LeftThumbIntermediate": "LeftThumb1",
    "LeftThumbDistal": "LeftThumb2",
    "LeftIndexProximal": "LeftIndex1",
    "LeftIndexIntermediate": "LeftIndex2",
    "LeftIndexDistal": "LeftIndex3",
    "LeftMiddleProximal": "LeftMiddle1",
    "LeftMiddleIntermediate": "LeftMiddle2",
    "LeftMiddleDistal": "LeftMiddle3",
    "LeftRingProximal": "LeftRing1",
    "LeftRingIntermediate": "LeftRing2",
    "LeftRingDistal": "LeftRing3",
    "LeftLittleProximal": "LeftPinky1",
    "LeftLittleIntermediate": "LeftPinky2",
    "LeftLittleDistal": "LeftPinky3",
    "RightThumbProximal": "RightThumb0",
    "RightThumbIntermediate": "RightThumb1",
    "RightThumbDistal": "RightThumb2",
    "RightIndexProximal": "RightIndex1",
    "RightIndexIntermediate": "RightIndex2",
    "RightIndexDistal": "RightIndex3",
    "RightMiddleProximal": "RightMiddle1",
    "RightMiddleIntermediate": "RightMiddle2",
    "RightMiddleDistal": "RightMiddle3",
    "RightRingProximal": "RightRing1",
    "RightRingIntermediate": "RightRing2",
    "RightRingDistal": "RightRing3",
    "RightLittleProximal": "RightPinky1",
    "RightLittleIntermediate": "RightPinky2",
    "RightLittleDistal": "RightPinky3",
})


# Common alternative naming conventions used by VRChat avatars in the wild.
UNITY_HUMANOID_ALIASES: "OrderedDict[str, str]" = OrderedDict({
    # Some avatars use suffix style
    "UpperLeg_L": "LeftLeg", "UpperLeg_R": "RightLeg",
    "LowerLeg_L": "LeftKnee", "LowerLeg_R": "RightKnee",
    "Foot_L": "LeftAnkle", "Foot_R": "RightAnkle",
    "Toes_L": "LeftToe", "Toes_R": "RightToe",
    "Shoulder_L": "LeftShoulder", "Shoulder_R": "RightShoulder",
    "UpperArm_L": "LeftArm", "UpperArm_R": "RightArm",
    "LowerArm_L": "LeftElbow", "LowerArm_R": "RightElbow",
    "Hand_L": "LeftWrist", "Hand_R": "RightWrist",
    # Mixamo-derived avatars (common when avatar was Mixamo-rigged then humanoid'd)
    "mixamorig:Hips": "Hips",
    "mixamorig:Spine": "Spine",
    "mixamorig:Spine1": "Chest",
    "mixamorig:Spine2": "UpperChest",
    "mixamorig:Neck": "Neck",
    "mixamorig:Head": "Head",
    "mixamorig:LeftShoulder": "LeftShoulder",
    "mixamorig:LeftArm": "LeftArm",
    "mixamorig:LeftForeArm": "LeftElbow",
    "mixamorig:LeftHand": "LeftWrist",
    "mixamorig:RightShoulder": "RightShoulder",
    "mixamorig:RightArm": "RightArm",
    "mixamorig:RightForeArm": "RightElbow",
    "mixamorig:RightHand": "RightWrist",
    "mixamorig:LeftUpLeg": "LeftLeg",
    "mixamorig:LeftLeg": "LeftKnee",
    "mixamorig:LeftFoot": "LeftAnkle",
    "mixamorig:LeftToeBase": "LeftToe",
    "mixamorig:RightUpLeg": "RightLeg",
    "mixamorig:RightLeg": "RightKnee",
    "mixamorig:RightFoot": "RightAnkle",
    "mixamorig:RightToeBase": "RightToe",
})


# ============================================================
# VRM 1.0 humanoid (camelCase)
# ============================================================
VRM_HUMANOID_TO_STANDARD: "OrderedDict[str, str]" = OrderedDict({
    # Torso
    "hips": "Hips",
    "spine": "Spine",
    "chest": "Chest",
    "upperChest": "UpperChest",
    "neck": "Neck",
    "head": "Head",
    "jaw": "Jaw",
    "leftEye": "LeftEye",
    "rightEye": "RightEye",
    # Arms
    "leftShoulder": "LeftShoulder",
    "leftUpperArm": "LeftArm",
    "leftLowerArm": "LeftElbow",
    "leftHand": "LeftWrist",
    "rightShoulder": "RightShoulder",
    "rightUpperArm": "RightArm",
    "rightLowerArm": "RightElbow",
    "rightHand": "RightWrist",
    # Legs
    "leftUpperLeg": "LeftLeg",
    "leftLowerLeg": "LeftKnee",
    "leftFoot": "LeftAnkle",
    "leftToes": "LeftToe",
    "rightUpperLeg": "RightLeg",
    "rightLowerLeg": "RightKnee",
    "rightFoot": "RightAnkle",
    "rightToes": "RightToe",
    # Fingers (VRM uses Metacarpal+Proximal+Distal for thumb, Proximal+Intermediate+Distal for others)
    "leftThumbMetacarpal": "LeftThumb0",
    "leftThumbProximal": "LeftThumb1",
    "leftThumbDistal": "LeftThumb2",
    "leftIndexProximal": "LeftIndex1",
    "leftIndexIntermediate": "LeftIndex2",
    "leftIndexDistal": "LeftIndex3",
    "leftMiddleProximal": "LeftMiddle1",
    "leftMiddleIntermediate": "LeftMiddle2",
    "leftMiddleDistal": "LeftMiddle3",
    "leftRingProximal": "LeftRing1",
    "leftRingIntermediate": "LeftRing2",
    "leftRingDistal": "LeftRing3",
    "leftLittleProximal": "LeftPinky1",
    "leftLittleIntermediate": "LeftPinky2",
    "leftLittleDistal": "LeftPinky3",
    "rightThumbMetacarpal": "RightThumb0",
    "rightThumbProximal": "RightThumb1",
    "rightThumbDistal": "RightThumb2",
    "rightIndexProximal": "RightIndex1",
    "rightIndexIntermediate": "RightIndex2",
    "rightIndexDistal": "RightIndex3",
    "rightMiddleProximal": "RightMiddle1",
    "rightMiddleIntermediate": "RightMiddle2",
    "rightMiddleDistal": "RightMiddle3",
    "rightRingProximal": "RightRing1",
    "rightRingIntermediate": "RightRing2",
    "rightRingDistal": "RightRing3",
    "rightLittleProximal": "RightPinky1",
    "rightLittleIntermediate": "RightPinky2",
    "rightLittleDistal": "RightPinky3",
})


def build_humanoid_to_standard() -> dict:
    """Return merged Unity + VRM + alias -> Standard EN dictionary."""
    full = {}
    full.update(VRM_HUMANOID_TO_STANDARD)
    full.update(UNITY_HUMANOID_TO_STANDARD)
    full.update(UNITY_HUMANOID_ALIASES)
    return full
