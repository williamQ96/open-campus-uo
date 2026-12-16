# 校园氛围资产来源档案

[English](README.md) | **简体中文**

2026-10-31 审核。保留原始下载、作者、许可、下载地址和修改说明，详见 [sources.json](sources.json)；所有归档和运行文件的实际大小、SHA-256 见[总清单](../manifest.json)。

- **松鼠**：[Innerscene Tree squirrel](https://www.innerscene.com/tools/library/3d-parts/tree-squirrel-6499352e)，CC0。原始 `tree-squirrel.glb` 未修改；改编版合并静态部件、简化至约 900 面、使用单一棕色平面材质、规范至 0.55 米，不使用原始纹理。保留 Blender 源和可导出 GLB。路线移动、停顿和轻微弹跳由程序实现，并非骨骼动画，也不是校内物种调查记录。
- **当前配乐**：《A Walk Down 13th》，Open Campus contributors 原创，CC BY 4.0。D 大调，100 BPM，96 秒，24 kHz、16 位立体声 FLAC。音符尾音和房间反射延续到下一轮，无第三方采样。使用 NumPy、SciPy 和 FFmpeg，运行 `python scripts/generate-campus-score.py` 重建。
- **旧版音乐**：[Overworld (BGM)](https://opengameart.org/content/overworld-bgm)，IntelligentGene，作者建议可选署名 **Another Page Studio**，CC0。原始 `overworld.mp3` 与运行副本完全一致；作者描述为轻松、简约的循环 BGM。
- **脚步声**：Open Campus contributors 原创确定性噪声和音调合成，输出 WAV 以 CC0 提供，不包含第三方录音。生成脚本 `scripts/generate-footstep.py`。

[CC0 协议文本](CC0-1.0.txt) 随档案保存。CC0 原始资产保持 CC0；松鼠原创改编贡献为 CC BY 4.0，署名 Zhongyi “William” Qiu 和 Open Campus contributors；脚本为 Apache-2.0。重建命令、导出路径及校验步骤见英文版。重建后须重新审核二进制哈希，不自动改写历史记录。不包含专有地图模型、Google 影像或限制开源导出的市场资产。
