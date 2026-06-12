# Sprite Gen — AI-Powered RPG Character Sprite Generator

Claude Code skill for generating top-down pixel-art RPG character movement sprites
(4-directional / 8-directional walking cycles) via cloud AI APIs.

## Installation

### 1. Copy to your project

```bash
cp -r sprite-gen /your-game-project/.claude/skills/
```

For user-level (all projects):
```bash
cp -r sprite-gen ~/.claude/skills/
```

### 2. Install Python dependencies

```bash
pip install -r /your-game-project/.claude/skills/sprite-gen/requirements.txt
```

### 3. Add to .gitignore

```bash
echo "sprites/" >> /your-game-project/.gitignore
```

## Supported APIs

| API | Provider | Prompt Language | Setup |
|-----|----------|----------------|--------|
| OpenAI (DALL-E 3) | OpenAI | English | Get key at https://platform.openai.com |
| 即梦 (Jimeng) | ByteDance | Chinese | Get key from 火山引擎 console |

## First Use

Invoke the skill in Claude Code (`/sprite-gen` or describe your character).
Claude will guide you through API key configuration on first use.

API keys are saved to `~/.claude/sprite-gen-config.json` — never in git.

## Direct CLI Usage

You can also run the pipeline directly without Claude:

```bash
python -m sprite_gen.main \
    --api openai \
    --character "young knight with silver armor and blue cape" \
    --character-cn "银甲蓝披风的年轻骑士" \
    --directions ALL8 \
    --frames 8 \
    --size 48 \
    --output-format both \
    --output-dir ./sprites
```

## Output

```
sprites/{character}-{date}/
├── frames/           # Individual PNG frames (S_01.png, SW_01.png, ...)
├── sprite_sheet.png  # Assembled sprite sheet
├── preview.gif       # Animated preview (first direction)
└── manifest.json     # Generation parameters
```

## File Structure

```
sprite-gen/
├── SKILL.md                    # Claude Code skill definition
├── main.py                     # CLI orchestrator
├── requirements.txt
├── adapters/
│   ├── base.py                 # Abstract API adapter
│   ├── openai_image.py         # OpenAI DALL-E adapter
│   └── jimeng.py               # 即梦 adapter (⚠️ URL placeholder)
├── postprocess/
│   ├── pipeline.py             # Post-process orchestrator
│   ├── background.py           # Background removal (rembg + chroma-key)
│   ├── pixelize.py             # Color quantization + hard edges
│   └── sheet.py                # Sprite sheet + GIF assembly
├── prompts/
│   ├── ir.py                   # Data structures
│   ├── templates_cn.py         # Chinese prompt templates
│   └── templates_en.py         # English prompt templates
└── utils/
    ├── config.py               # API key management
    └── output.py               # Folder creation + naming
```

## ⚠️ 即梦 API Note

The Jimeng adapter's endpoint URL and model name are **placeholders** until
confirmed against actual 即梦 API documentation. Update these values in
`adapters/jimeng.py`:
- `JIMENG_IMAGE_URL`
- Model name in `generate()` payload
- Response JSON path

## License

MIT
