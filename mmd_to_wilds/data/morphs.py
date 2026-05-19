# -*- coding: utf-8 -*-
"""MMD PMX Morph -> Standard EN -> target-style BlendShape name maps.

MMD morphs are organised into four panels:
    1 = 眉 brow
    2 = 目 eye
    3 = リップ lip / mouth
    4 = その他 other

================================================================
IMPORTANT: BlendShape matching in MH Wilds is by INDEX, not name.
================================================================

BStemplefix/expression.lua (the REFramework script that drives custom
armor blendshapes from Player_Face) does this every frame:

    for i = 0, blendShapeCount - 1 do
        weight = faceMesh:call("getBlendShapeWeight", i)
        bodyMesh:call("setBlendShapeWeight", i, weight)
    end

So Wilds custom-armor mesh BlendShapes are matched **by slot index** to
the corresponding Player_Face shape. The names below are useful for
human readability and Blender's Shape Key UI, but the game looks at
*index*: the body-armor mesh's BlendShape array must be in the same
order as Player_Face's.

Practical implication for this converter:
  1) Rename shape keys for clarity (this module).
  2) Reorder them to match Player_Face's index order *before* exporting
     via RE Mesh Editor. Use the `Reorder Shape Keys to Wilds` operator
     (planned, requires the user to import a Player_Face dump first).
"""
from collections import OrderedDict


class MorphPanel:
    EYEBROW = "brow"
    EYE = "eye"
    MOUTH = "mouth"
    OTHER = "other"


# {jp_morph_name: (standard_en_name, panel_category)}
MMD_MORPH_TRANSLATIONS: "OrderedDict[str, tuple]" = OrderedDict({
    # --- 口型 ---
    "あ": ("A", MorphPanel.MOUTH),
    "い": ("I", MorphPanel.MOUTH),
    "う": ("U", MorphPanel.MOUTH),
    "え": ("E", MorphPanel.MOUTH),
    "お": ("O", MorphPanel.MOUTH),
    "ん": ("N", MorphPanel.MOUTH),
    "▲": ("Triangle", MorphPanel.MOUTH),
    "∧": ("Caret", MorphPanel.MOUTH),
    "ω": ("Omega", MorphPanel.MOUTH),
    "ω□": ("OmegaBox", MorphPanel.MOUTH),
    "ワ": ("Wa", MorphPanel.MOUTH),
    "口角上げ": ("MouthCornerUp", MorphPanel.MOUTH),
    "口角下げ": ("MouthCornerDown", MorphPanel.MOUTH),
    "口横広げ": ("MouthWiden", MorphPanel.MOUTH),
    "歯無し下": ("NoTeethLower", MorphPanel.MOUTH),
    "歯無し上": ("NoTeethUpper", MorphPanel.MOUTH),
    "にやり": ("Smirk", MorphPanel.MOUTH),
    "にやり2": ("Smirk2", MorphPanel.MOUTH),
    "にっこり": ("Smile", MorphPanel.MOUTH),
    "ぺろっ": ("TongueOut", MorphPanel.MOUTH),
    "てへぺろ": ("TonguePlayful", MorphPanel.MOUTH),
    "てへぺろ2": ("TonguePlayful2", MorphPanel.MOUTH),
    "口開け": ("MouthOpen", MorphPanel.MOUTH),
    "ふくれ": ("CheekPuff", MorphPanel.MOUTH),
    "頬膨れ": ("CheekPuff", MorphPanel.MOUTH),
    "頬すぼめ": ("CheekSuck", MorphPanel.MOUTH),
    "ニコッ": ("Grin", MorphPanel.MOUTH),
    "あー": ("Aah", MorphPanel.MOUTH),
    "あ2": ("A2", MorphPanel.MOUTH),
    "い2": ("I2", MorphPanel.MOUTH),
    "う2": ("U2", MorphPanel.MOUTH),
    # --- 眼 ---
    "まばたき": ("Blink", MorphPanel.EYE),
    "笑い": ("BlinkHappy", MorphPanel.EYE),
    "ウィンク": ("WinkLeft", MorphPanel.EYE),
    "ウインク": ("WinkLeft", MorphPanel.EYE),
    "ウィンク右": ("WinkRight", MorphPanel.EYE),
    "ウインク右": ("WinkRight", MorphPanel.EYE),
    "ウィンク2": ("WinkLeft2", MorphPanel.EYE),
    "ウインク2": ("WinkLeft2", MorphPanel.EYE),
    "ウィンク２": ("WinkLeft2", MorphPanel.EYE),
    "ｳｨﾝｸ2右": ("WinkRight2", MorphPanel.EYE),
    "ウィンク2右": ("WinkRight2", MorphPanel.EYE),
    "ウインク２右": ("WinkRight2", MorphPanel.EYE),
    "なごみ": ("Relaxed", MorphPanel.EYE),
    "はぅ": ("EyesClosedSurprise", MorphPanel.EYE),
    "びっくり": ("EyesWideOpen", MorphPanel.EYE),
    "じと目": ("EyesNarrow", MorphPanel.EYE),
    "ジト目": ("EyesNarrow", MorphPanel.EYE),
    "ｷﾘｯ": ("EyesSharp", MorphPanel.EYE),
    "キリッ": ("EyesSharp", MorphPanel.EYE),
    "はぁと": ("HeartEyes", MorphPanel.EYE),
    "星目": ("StarEyes", MorphPanel.EYE),
    "丸目": ("RoundEyes", MorphPanel.EYE),
    "瞳小": ("PupilSmall", MorphPanel.EYE),
    "瞳大": ("PupilBig", MorphPanel.EYE),
    "瞳縦潰れ": ("PupilVerticalSquish", MorphPanel.EYE),
    "ハイライト消": ("HighlightOff", MorphPanel.EYE),
    "光下": ("LightDown", MorphPanel.EYE),
    "恐ろしい子！": ("DreadfulChild", MorphPanel.EYE),
    "目開け": ("EyesOpen", MorphPanel.EYE),
    "目細め": ("EyesNarrow2", MorphPanel.EYE),
    "目大": ("EyesBig", MorphPanel.EYE),
    "上瞼上": ("UpperLidUp", MorphPanel.EYE),
    "上瞼下": ("UpperLidDown", MorphPanel.EYE),
    "下瞼上": ("LowerLidUp", MorphPanel.EYE),
    "下瞼下": ("LowerLidDown", MorphPanel.EYE),
    # --- 眉 ---
    "真面目": ("BrowSerious", MorphPanel.EYEBROW),
    "困る": ("BrowTroubled", MorphPanel.EYEBROW),
    "にこり": ("BrowHappy", MorphPanel.EYEBROW),
    "怒り眉": ("BrowAngry", MorphPanel.EYEBROW),
    "怒り": ("BrowAngry", MorphPanel.EYEBROW),
    "上": ("BrowUp", MorphPanel.EYEBROW),
    "下": ("BrowDown", MorphPanel.EYEBROW),
    "眉上": ("BrowUp", MorphPanel.EYEBROW),
    "眉下": ("BrowDown", MorphPanel.EYEBROW),
    "前": ("BrowFront", MorphPanel.EYEBROW),
    # --- 其他 ---
    "照れ": ("Blush", MorphPanel.OTHER),
    "頬染め": ("Blush", MorphPanel.OTHER),
    "ホッペ赤くなる": ("BlushDeep", MorphPanel.OTHER),
    "青ざめ": ("PalePanic", MorphPanel.OTHER),
    "髪影消": ("HairShadowOff", MorphPanel.OTHER),
    "涙": ("Tears", MorphPanel.OTHER),
    "なみだ": ("Tears", MorphPanel.OTHER),
    "汗": ("Sweat", MorphPanel.OTHER),
    "怒りマーク": ("AngerMark", MorphPanel.OTHER),
    "！": ("Exclamation", MorphPanel.OTHER),
    "？": ("Question", MorphPanel.OTHER),
})


# ============================================================
# VRM / VRChat morph -> Standard EN
# ============================================================
# VRM 0 expressions are uppercase; VRM 1.0 are camelCase; VRChat visemes
# are lowercase (sil/pp/ff/.../aa/e/i/o/u). All three normalize to the
# same Standard EN intermediate that MMD morphs use.
VRM_VRC_MORPH_TO_STANDARD: "dict[str, tuple]" = {
    # --- VRM 0 expression presets (Blink/Joy/etc. — UPPERCASE) ---
    "NEUTRAL": ("Neutral", MorphPanel.OTHER),
    "BLINK": ("Blink", MorphPanel.EYE),
    "BLINK_L": ("WinkLeft", MorphPanel.EYE),
    "BLINK_R": ("WinkRight", MorphPanel.EYE),
    "JOY": ("Smile", MorphPanel.MOUTH),
    "FUN": ("Grin", MorphPanel.MOUTH),
    "ANGRY": ("BrowAngry", MorphPanel.EYEBROW),
    "SORROW": ("BrowTroubled", MorphPanel.EYEBROW),
    "SURPRISED": ("EyesWideOpen", MorphPanel.EYE),
    "RELAXED": ("Relaxed", MorphPanel.EYE),
    "A": ("A", MorphPanel.MOUTH),
    "I": ("I", MorphPanel.MOUTH),
    "U": ("U", MorphPanel.MOUTH),
    "E": ("E", MorphPanel.MOUTH),
    "O": ("O", MorphPanel.MOUTH),
    "LOOKUP": ("EyesLookUp", MorphPanel.EYE),
    "LOOKDOWN": ("EyesLookDown", MorphPanel.EYE),
    "LOOKLEFT": ("EyesLookLeft", MorphPanel.EYE),
    "LOOKRIGHT": ("EyesLookRight", MorphPanel.EYE),
    # --- VRM 1.0 expressions (camelCase) ---
    "aa": ("A", MorphPanel.MOUTH),
    "ih": ("I", MorphPanel.MOUTH),
    "ou": ("U", MorphPanel.MOUTH),
    "ee": ("E", MorphPanel.MOUTH),
    "oh": ("O", MorphPanel.MOUTH),
    "blink": ("Blink", MorphPanel.EYE),
    "blinkLeft": ("WinkLeft", MorphPanel.EYE),
    "blinkRight": ("WinkRight", MorphPanel.EYE),
    "happy": ("Smile", MorphPanel.MOUTH),
    "sad": ("BrowTroubled", MorphPanel.EYEBROW),
    "angry": ("BrowAngry", MorphPanel.EYEBROW),
    "surprised": ("EyesWideOpen", MorphPanel.EYE),
    "relaxed": ("Relaxed", MorphPanel.EYE),
    "neutral": ("Neutral", MorphPanel.OTHER),
    "lookUp": ("EyesLookUp", MorphPanel.EYE),
    "lookDown": ("EyesLookDown", MorphPanel.EYE),
    "lookLeft": ("EyesLookLeft", MorphPanel.EYE),
    "lookRight": ("EyesLookRight", MorphPanel.EYE),
    # --- VRChat 15 visemes (lowercase, case-sensitive) ---
    # https://wiki.vrchat.com/wiki/Visemes
    "sil": ("VisemeSil", MorphPanel.MOUTH),
    "pp": ("VisemePP", MorphPanel.MOUTH),
    "ff": ("VisemeFF", MorphPanel.MOUTH),
    "th": ("VisemeTH", MorphPanel.MOUTH),
    "dd": ("VisemeDD", MorphPanel.MOUTH),
    "kk": ("VisemeKK", MorphPanel.MOUTH),
    "ch": ("VisemeCH", MorphPanel.MOUTH),
    "ss": ("VisemeSS", MorphPanel.MOUTH),
    "nn": ("N", MorphPanel.MOUTH),     # nn collapses to MMD N
    "rr": ("VisemeRR", MorphPanel.MOUTH),
    # vrc.* prefixed (community convention)
    "vrc.v_aa": ("A", MorphPanel.MOUTH),
    "vrc.v_ih": ("I", MorphPanel.MOUTH),
    "vrc.v_ou": ("U", MorphPanel.MOUTH),
    "vrc.v_E": ("E", MorphPanel.MOUTH),
    "vrc.v_oh": ("O", MorphPanel.MOUTH),
    "vrc.v_nn": ("N", MorphPanel.MOUTH),
    "vrc.v_sil": ("VisemeSil", MorphPanel.MOUTH),
    "vrc.v_PP": ("VisemePP", MorphPanel.MOUTH),
    "vrc.v_FF": ("VisemeFF", MorphPanel.MOUTH),
    "vrc.v_TH": ("VisemeTH", MorphPanel.MOUTH),
    "vrc.v_DD": ("VisemeDD", MorphPanel.MOUTH),
    "vrc.v_kk": ("VisemeKK", MorphPanel.MOUTH),
    "vrc.v_CH": ("VisemeCH", MorphPanel.MOUTH),
    "vrc.v_SS": ("VisemeSS", MorphPanel.MOUTH),
    "vrc.v_RR": ("VisemeRR", MorphPanel.MOUTH),
    "vrc.blink": ("Blink", MorphPanel.EYE),
    "vrc.blink_left": ("WinkLeft", MorphPanel.EYE),
    "vrc.blink_right": ("WinkRight", MorphPanel.EYE),
    "vrc.lowerlid_left": ("LowerLidUp", MorphPanel.EYE),
    "vrc.lowerlid_right": ("LowerLidUp", MorphPanel.EYE),
}


def build_full_morph_to_standard():
    """All source-format morph names -> (Standard EN, panel) tuples."""
    full: dict = {}
    full.update(MMD_MORPH_TRANSLATIONS)
    full.update(VRM_VRC_MORPH_TO_STANDARD)
    return full


# Standard EN -> Apple ARKit (52 blendshape) — '+' joins multi-shape blends
STANDARD_TO_ARKIT = {
    "Blink": "eyeBlink_L+eyeBlink_R",
    "WinkLeft": "eyeBlink_L",
    "WinkRight": "eyeBlink_R",
    "WinkLeft2": "eyeSquint_L",
    "WinkRight2": "eyeSquint_R",
    "EyesWideOpen": "eyeWide_L+eyeWide_R",
    "EyesNarrow": "eyeSquint_L+eyeSquint_R",
    "EyesNarrow2": "eyeSquint_L+eyeSquint_R",
    "BlinkHappy": "eyeBlink_L+eyeBlink_R",
    "A": "jawOpen+mouthFunnel",
    "I": "mouthSmile_L+mouthSmile_R",
    "U": "mouthFunnel",
    "E": "mouthSmile_L+mouthSmile_R+jawOpen",
    "O": "mouthFunnel+jawOpen",
    "N": "mouthClose",
    "MouthOpen": "jawOpen",
    "Smile": "mouthSmile_L+mouthSmile_R",
    "Smirk": "mouthSmile_L",
    "Grin": "mouthSmile_L+mouthSmile_R",
    "MouthCornerUp": "mouthSmile_L+mouthSmile_R",
    "MouthCornerDown": "mouthFrown_L+mouthFrown_R",
    "MouthWiden": "mouthStretch_L+mouthStretch_R",
    "CheekPuff": "cheekPuff",
    "Blush": "cheekSquint_L+cheekSquint_R",
    "BrowUp": "browInnerUp",
    "BrowDown": "browDown_L+browDown_R",
    "BrowAngry": "browDown_L+browDown_R",
    "BrowTroubled": "browOuterUp_L+browOuterUp_R",
    "BrowHappy": "browOuterUp_L+browOuterUp_R",
    "TongueOut": "tongueOut",
    # VRM-style names
    "Neutral": "",
    "Relaxed": "eyeSquint_L+eyeSquint_R",
    "EyesLookUp": "eyeLookUp_L+eyeLookUp_R",
    "EyesLookDown": "eyeLookDown_L+eyeLookDown_R",
    "EyesLookLeft": "eyeLookOut_L+eyeLookIn_R",
    "EyesLookRight": "eyeLookIn_L+eyeLookOut_R",
    # Visemes — ARKit has no direct equivalent, approximate to closest
    "VisemeSil": "mouthClose",
    "VisemePP": "mouthClose",
    "VisemeFF": "mouthFunnel",
    "VisemeTH": "tongueOut",
    "VisemeDD": "mouthClose",
    "VisemeKK": "jawOpen",
    "VisemeCH": "mouthFunnel",
    "VisemeSS": "mouthSmile_L+mouthSmile_R",
    "VisemeRR": "mouthFunnel",
}


# Standard EN -> RE Engine BlendShape (Capcom convention)
STANDARD_TO_RE_ENGINE = {
    # Eye
    "Blink": "BS_Eye_Close",
    "WinkLeft": "BS_Eye_Close_L",
    "WinkRight": "BS_Eye_Close_R",
    "WinkLeft2": "BS_Eye_Squint_L",
    "WinkRight2": "BS_Eye_Squint_R",
    "EyesWideOpen": "BS_Eye_Wide",
    "EyesNarrow": "BS_Eye_Squint",
    "EyesNarrow2": "BS_Eye_Squint",
    "EyesSharp": "BS_Eye_Sharp",
    "Relaxed": "BS_Eye_Relax",
    "BlinkHappy": "BS_Eye_Happy",
    "EyesClosedSurprise": "BS_Eye_Surprise",
    "EyesBig": "BS_Eye_Big",
    "EyesOpen": "BS_Eye_Open",
    "PupilSmall": "BS_Pupil_Small",
    "PupilBig": "BS_Pupil_Big",
    "PupilVerticalSquish": "BS_Pupil_VerticalSquish",
    "HeartEyes": "BS_Eye_Heart",
    "StarEyes": "BS_Eye_Star",
    "RoundEyes": "BS_Eye_Round",
    "HighlightOff": "BS_Eye_Highlight_Off",
    "LightDown": "BS_Eye_LightDown",
    "DreadfulChild": "BS_Eye_DreadfulChild",
    "UpperLidUp": "BS_EyeLid_U_Up",
    "UpperLidDown": "BS_EyeLid_U_Down",
    "LowerLidUp": "BS_EyeLid_D_Up",
    "LowerLidDown": "BS_EyeLid_D_Down",
    # Brow
    "BrowUp": "BS_Brow_Up",
    "BrowDown": "BS_Brow_Down",
    "BrowAngry": "BS_Brow_Angry",
    "BrowTroubled": "BS_Brow_Sad",
    "BrowHappy": "BS_Brow_Happy",
    "BrowSerious": "BS_Brow_Serious",
    "BrowFront": "BS_Brow_Front",
    # Mouth
    "A": "BS_Mouth_A",
    "I": "BS_Mouth_I",
    "U": "BS_Mouth_U",
    "E": "BS_Mouth_E",
    "O": "BS_Mouth_O",
    "N": "BS_Mouth_N",
    "Aah": "BS_Mouth_Aah",
    "A2": "BS_Mouth_A2",
    "I2": "BS_Mouth_I2",
    "U2": "BS_Mouth_U2",
    "Triangle": "BS_Mouth_Triangle",
    "Caret": "BS_Mouth_Caret",
    "Omega": "BS_Mouth_Omega",
    "OmegaBox": "BS_Mouth_OmegaBox",
    "Wa": "BS_Mouth_Wa",
    "Smile": "BS_Mouth_Smile",
    "Smirk": "BS_Mouth_Smirk",
    "Smirk2": "BS_Mouth_Smirk2",
    "Grin": "BS_Mouth_Grin",
    "MouthOpen": "BS_Mouth_Open",
    "MouthCornerUp": "BS_Mouth_Corner_Up",
    "MouthCornerDown": "BS_Mouth_Corner_Down",
    "MouthWiden": "BS_Mouth_Widen",
    "CheekPuff": "BS_Cheek_Puff",
    "CheekSuck": "BS_Cheek_Suck",
    "TongueOut": "BS_Tongue_Out",
    "TonguePlayful": "BS_Tongue_Playful",
    "TonguePlayful2": "BS_Tongue_Playful2",
    "NoTeethLower": "BS_Teeth_LowerOff",
    "NoTeethUpper": "BS_Teeth_UpperOff",
    # Other
    "Blush": "BS_Cheek_Blush",
    "BlushDeep": "BS_Cheek_Blush_Deep",
    "PalePanic": "BS_Face_Pale",
    "HairShadowOff": "BS_HairShadow_Off",
    "Tears": "BS_Tear",
    "Sweat": "BS_Sweat",
    "AngerMark": "BS_Anger_Mark",
    "Exclamation": "BS_Mark_Exclaim",
    "Question": "BS_Mark_Question",
    # VRM extras
    "Neutral": "BS_Face_Neutral",
    "EyesLookUp": "BS_Eye_LookUp",
    "EyesLookDown": "BS_Eye_LookDown",
    "EyesLookLeft": "BS_Eye_LookLeft",
    "EyesLookRight": "BS_Eye_LookRight",
    # Visemes mapped to Wilds AIUEO + dedicated viseme slots where present
    "VisemeSil": "BS_Mouth_Sil",
    "VisemePP": "BS_Mouth_PP",
    "VisemeFF": "BS_Mouth_FF",
    "VisemeTH": "BS_Mouth_TH",
    "VisemeDD": "BS_Mouth_DD",
    "VisemeKK": "BS_Mouth_KK",
    "VisemeCH": "BS_Mouth_CH",
    "VisemeSS": "BS_Mouth_SS",
    "VisemeRR": "BS_Mouth_RR",
}


# Standard EN -> VRChat (visemes + general)
STANDARD_TO_VRCHAT = {
    "A": "vrc.v_aa",
    "I": "vrc.v_ih",
    "U": "vrc.v_ou",
    "E": "vrc.v_E",
    "O": "vrc.v_oh",
    "N": "vrc.v_nn",
    "Blink": "vrc.blink",
    "WinkLeft": "vrc.blink_left",
    "WinkRight": "vrc.blink_right",
    "Smile": "vrc.v_E",
    "MouthOpen": "vrc.v_aa",
    # Direct visemes -> VRChat lowercase canonical names
    "VisemeSil": "sil",
    "VisemePP": "pp",
    "VisemeFF": "ff",
    "VisemeTH": "th",
    "VisemeDD": "dd",
    "VisemeKK": "kk",
    "VisemeCH": "ch",
    "VisemeSS": "ss",
    "VisemeRR": "rr",
    "Neutral": "",
    "Relaxed": "vrc.v_E",
    "EyesLookUp": "",
    "EyesLookDown": "",
    "EyesLookLeft": "",
    "EyesLookRight": "",
}


STYLE_MAPS = {
    "arkit": STANDARD_TO_ARKIT,
    "vrchat": STANDARD_TO_VRCHAT,
    "re_engine": STANDARD_TO_RE_ENGINE,
    "standard": None,        # use standard EN names (no further mapping)
    "keep_japanese": False,  # do not rename at all
}


def get_style_map(style: str):
    """Returns the style map; None means 'use Standard EN as final';
    False means 'do not rename at all'."""
    return STYLE_MAPS.get(style)


# Side-token swaps used to detect L/R counterparts on shape key names.
SYMMETRY_TOKEN_PAIRS = [
    ("_L", "_R"),
    ("Left", "Right"),
    ("_l", "_r"),
    ("左", "右"),
    (".L", ".R"),
    (".l", ".r"),
]
