# hermes-skills-zh-tw

6 個在 Windows 上實際使用後整理的代理人技能（agent skills）。說明用繁體中文，技能本文是英文，方便各種模型閱讀。

> **English**: Six agent skills that grew out of daily use on Windows. Each is a folder with a `SKILL.md`. The skills are written in English.

| 技能 | 什麼時候用 | 額外需要 |
| --- | --- | --- |
| [x-twitter-reader](skills/x-twitter-reader/SKILL.md) | 讀 X（Twitter）貼文和長文，不用登入 | 網路；會連到第三方服務 FxEmbed |
| [traditional-chinese-hygiene](skills/traditional-chinese-hygiene/SKILL.md) | 找出並修正混進繁體中文檔案的簡體字 | 無 |
| [3d-asset-library](skills/3d-asset-library/SKILL.md) | 搜尋 NVIDIA SimReady 的 3D 素材，匯入 Blender | Python、Pillow、Blender |
| [local-llm-evaluation](skills/local-llm-evaluation/SKILL.md) | 公平比較本機模型、量化版本或提示詞 | 無 |
| [llama-cpp-cuda-windows](skills/llama-cpp-cuda-windows/SKILL.md) | 在 Windows 編譯 CUDA 版 llama.cpp | NVIDIA 顯示卡 |
| [legacy-windows-game-repair](skills/legacy-windows-game-repair/SKILL.md) | 讓舊的光碟遊戲在 Windows 11 跑起來 | 自己擁有的遊戲光碟 |

## 安裝

把需要的技能資料夾整個複製過去，再開新的對話：

- **Hermes（Windows）**：`%LOCALAPPDATA%\hermes\skills\`
- **Claude Code**：`~/.claude/skills/`

安裝前請先讀過 `SKILL.md` 和 `scripts/`。技能會影響代理人的行為，也可能讓它執行指令。

## 測試

```bash
python -E skills/3d-asset-library/scripts/test_assets.py
python tests/test_skills.py
```

## 授權

技能和程式：[MIT](LICENSE)。
`3d-asset-library` 不附任何素材；下載的 NVIDIA SimReady 素材是 CC BY 4.0，使用時要標示出處。
FxEmbed、NVIDIA、Blender、llama.cpp 等都是各自作者的專案，和這個 repo 沒有關係。

這是個人專案，不保證回覆問題。
