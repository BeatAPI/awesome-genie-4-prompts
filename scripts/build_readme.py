#!/usr/bin/env python3
"""Render the README from the reviewed catalog."""
import json
from html import escape
from pathlib import Path
root = Path(__file__).resolve().parents[1]
items = json.loads((root / 'prompts/catalog.json').read_text())
lines = [
    '<p align="center"><img src="./assets/readme-hero.png" alt="Genie 4: Awesome World Prompts — an explorer overlooking an imagined world" width="100%" /></p>',
    '', '# Awesome Genie 4 Prompts', '',
    f'**{len(items)} official Genie 4 world examples with their original prompts and video recordings.** Explore interactive scenes, cinematic worlds, physical simulations, and more. Curated by [BeatAPI](https://beatapi.io).', '',
    '**[Browse the gallery](https://beatapi.io/genie-4-prompts)** · **[Google DeepMind](https://deepmind.google/models/genie/)** · **[中文说明](./README.zh-CN.md)** · **[Contribute](./CONTRIBUTING.md)**', '',
    '> Genie 4 is a research preview for trusted testers. Google says its published sequences are shortened. These recordings are examples, not playable worlds. Video and preview links point to Google-hosted media.', '',
    '## Prompt gallery', '',
]
for i, item in enumerate(items, 1):
    title = escape(item['title'])
    lines.extend([f'### {i}. {title}', ''])
    if item.get('poster_url'):
        lines.extend([f'<a href="{escape(item["video_url"], quote=True)}"><img src="{escape(item["poster_url"], quote=True)}" alt="Preview of {title}" width="700" /></a>', ''])
    lines.extend(['<details>', '<summary><strong>Full original prompt</strong></summary>', '', '~~~~text', item['prompt'], '~~~~', '', '</details>', '', f'**[Play video]({item["video_url"]})** · [Google DeepMind source]({item["source_url"]})', '', '---', ''])
lines.extend(['## Contributing', '', 'Have an original Genie 4 example with a complete prompt and recording? Please include the original source, creator, model evidence, reference inputs, and media permissions. See [CONTRIBUTING.md](./CONTRIBUTING.md).', '', '## Attribution and rights', '', 'This independent collection is not affiliated with Google. Google and other creators retain their respective rights. The project links to official media; attribution alone does not grant permission to copy or rehost it. Cover artwork is an original illustration and is not a Genie 4 model output.', '', 'The repository software is available under the [MIT License](./LICENSE); this does not grant rights to third-party prompts or media.', ''])
(root / 'README.md').write_text('\n'.join(lines), encoding='utf-8')
print(f'Rendered {len(items)} records')
