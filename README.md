# MMD to Monster Hunter Wilds 模型转换工具 v2

## 概述

这是一套用于将 MMD 模型转换为怪物猎人荒野 MOD 的**增强自动化工具**。

### v2 新功能

- **完整骨骼映射** - 基于CATS插件的数百种骨骼名称变体
- **自动姿态调整** - A-Pose自动转换为T-Pose
- **自动缩放匹配** - 根据目标身高自动缩放模型
- **物理骨骼检测** - 自动识别头发/裙子物理骨骼
- **物理链创建** - 集成RE Chain Editor V12自动创建Chain2物理
- **碰撞胶囊生成** - 自动为头部和腿部创建碰撞

## 基于教程

本工具基于以下教程和开源项目开发：
- [万字教程：从零开始的荒野MMD二次元MOD教程](https://www.caimogu.cc/post/2114547.html)
- [CATS Blender Plugin](https://github.com/absolute-quantum/cats-blender-plugin) - 骨骼映射字典
- [RE Mesh Editor](https://github.com/NSACloud/RE-Mesh-Editor) - 模型导入导出
- [RE Chain Editor](https://github.com/NSACloud/RE-Chain-Editor) - 物理链创建

## 所需软件

### 必需
1. **Blender 4.3.2+** - [下载地址](https://download.blender.org/release/Blender4.3/)
2. **Python 3.10+** (如果单独运行贴图处理)

### Blender 插件（必需）
| 插件 | 版本 | 用途 |
|------|------|------|
| [CATS Blender Plugin](https://github.com/absolute-quantum/cats-blender-plugin) | 0.19.0+ | MMD导入和修复 |
| [RE Mesh Editor](https://github.com/NSACloud/RE-Mesh-Editor) | V0.60+ | RE Engine模型导出 |
| [RE Chain Editor](https://github.com/NSACloud/RE-Chain-Editor) | V12.1+ | 物理链创建 (支持Chain2) |
| 批量插件 (诸葛不太亮) | - | 骨骼吸附和贴图合并 |

### 其他工具
1. **Photoshop** + Intel DDS 插件 - 贴图处理
2. **mdf-manager** - MDF 材质编辑
3. **ree-pak-rs** - 游戏文件解包/封包

## 文件说明

```
mmd_to_wilds_converter/
├── mmd_to_wilds_v2.py     # v2 主转换脚本 (Blender 插件) [推荐]
├── mmd_to_wilds.py        # V1.0 旧版脚本
├── texture_processor.py   # 贴图处理工具 (独立 Python)
└── README.md              # 本文档
```

## 安装

### 1. 安装 Blender 插件

**方法一**: 直接加载
1. 打开 Blender
2. 切换到 Scripting 工作区
3. 打开 `mmd_to_wilds_v2.py`
4. 点击运行

**方法二**: 作为插件安装
1. 编辑 → 偏好设置 → 插件 → 安装
2. 选择 `mmd_to_wilds_v2.py`
3. 启用插件

### 2. 安装贴图处理依赖

```bash
pip install pillow numpy
```

## 使用方法

### 一键转换 (推荐)

1. 打开 Blender
2. 在 3D 视图右侧找到 "MMD2Wilds" 标签
3. 点击 "一键转换" 按钮
4. 选择 MMD 模型文件

### 分步操作

按顺序点击面板中的按钮:
1. **导入MMD模型** - 选择.pmx/.pmd文件
2. **重命名骨骼** - 自动转换为MH Wilds骨骼名
3. **自动缩放** - 调整模型到正确大小
4. **检测物理骨骼** - 识别头发/裙子骨骼
5. **创建物理** - 生成Chain2物理链

## 转换流程

### 自动化步骤

| 步骤 | 描述 |
|------|------|
| 导入 MMD 模型 | 使用 CATS 插件导入 .pmx/.pmd 文件 |
| 修复模型 | 删除锁定顶点组、分离网格 |
| 重命名骨骼 | 将 MMD 日文骨骼名转换为荒野骨骼名 |
| 贴图处理 | 生成 EMI 和 ATOS 贴图 |

### 需要手动操作

| 步骤 | 描述 | 原因 |
|------|------|------|
| 姿态调整 | 调整手臂为 T-Pose，手指并拢 | 每个模型姿态不同 |
| 缩放调整 | 将模型缩放到猎人大小 | 需要视觉对比 |
| 骨骼吸附 | 使用批量插件吸附骨骼 | 需要确认字典类型 |
| 贴图合并 | 将多个贴图合并为一张 | 需要判断部位划分 |
| 物理设置 | 创建物理链和碰撞胶囊 | 需要判断物理类型 |
| MDF 配置 | 设置材质路径和参数 | 路径需要精确匹配 |
| 导出封包 | 导出模型并封包 | 需要检查设置 |

## 骨骼映射表

脚本包含 MMD 到荒野的骨骼映射：

| MMD (日文) | Monster Hunter Wilds |
|-----------|---------------------|
| 全ての親 | root |
| センター | hip_HJ_00 |
| 上半身 | spine_01 |
| 頭 | head |
| 左腕 | arm_L |
| 右腕 | arm_R |
| 左足 | thigh_L |
| 右足 | thigh_R |
| ... | ... |

完整列表见 `mmd_to_wilds.py` 中的 `MMD_TO_WILDS_BONE_MAP`。

## 贴图处理说明

### EMI 贴图 (自发光)

二次元材质使用自发光贴图，需要调整以避免过亮：

- **亮度**: 降低到 70% (0.7)
- **对比度**: 降低到 50% (0.5)
- **饱和度**: 增加到 130% (1.3)
- **曝光**: 降低 (-1.0)

### ATOS 贴图 (透明)

用于半透明材质（黑丝、半透明眼镜等）：

- R 通道存储透明度信息
- 从原图的 Alpha 通道提取

## 常见问题

### Q: 进游戏卡在喝茶界面黑屏

**A**: MDF 贴图路径错误。检查：
- 路径是否完全正确
- 是否有多余或缺少的字符
- 格式是否为 `.tex`

### Q: 模型全黑

**A**: 缺少材质或 MDF 配置错误。

### Q: 物理不工作

**A**: 检查：
- Chain Header 是否设置为 Chain2 格式
- 物理骨骼链是否至少有 2 根骨骼
- Settings 参数是否正确

### Q: 裙子穿模

**A**: 考虑使用绑腿方法而非辅助骨方法，或调整碰撞胶囊。

## 相关资源

- [怪物猎人荒野MOD圈](https://www.caimogu.cc/circle/447.html)
- [MHWS mod制作教程](https://www.caimogu.cc/post/1923741.html)
- [从零开始做外观mod教程](https://www.caimogu.cc/post/1898851.html)
- [B站 MMD 速通荒野教程](https://www.bilibili.com/video/BV1icQ8YLEMy/)
- [Chain2 物理教程](https://www.caimogu.cc/post/1950773.html)

## 免责声明

本工具仅供学习交流使用。请尊重原模型作者的版权。

## 许可证

MIT License
