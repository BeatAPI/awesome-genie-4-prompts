#!/usr/bin/env python3
"""Render README.md, README.zh-CN.md, and 19 prompt detail pages from prompts/catalog.json."""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UTM = 'utm_source=github&utm_medium=referral&utm_campaign=awesome-genie-4-prompts'
GALLERY_EN = f'https://beatapi.io/gallery?{UTM}'
GALLERY_ZH = f'https://beatapi.io/zh/gallery?{UTM}'
PRICING_EN = f'https://beatapi.io/pricing?{UTM}'
PRICING_ZH = f'https://beatapi.io/zh/pricing?{UTM}'
DOCS_URL = 'https://beatapi.io/docs/quick-guide'

ZH_TITLES = {
    'google-01': '雪地冠鹤',
    'google-02': '彩色玻璃世界',
    'google-03': '第一人称高山滑雪',
    'google-04': '睡莲池木舟',
    'google-05': '音乐剧后台化妆间',
    'google-06': '山坡丝巾之河',
    'google-07': '庭院石台西瓜',
    'google-08': '南极热气球视角',
    'google-09': '溪流双只六角恐龙',
    'google-10': '机械臂移液实验',
    'google-11': '第一人称魔术师沙龙',
    'google-12': '皇家歌剧院散场',
    'google-13': '黎明跨海大桥摩托',
    'google-14': '第一人称飞龙竞速',
    'google-15': '湖中浮台萨克斯独奏',
    'google-16': '1980年代日本乡村车站',
    'google-17': '白狐互动世界演示',
    'google-18': '手绘插画城市街道',
    'google-19': '飘落草地的枫树种子',
}


def slugify(title: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')


def render_grid(items: list[dict], lang: str) -> str:
    cn = lang == 'zh'
    visual_items = [item for item in items if item.get('poster_url')]
    video_only_items = [item for item in items if not item.get('poster_url')]
    rows = []
    for i in range(0, len(visual_items), 3):
        chunk = visual_items[i:i + 3]
        cells = []
        for item in chunk:
            slug = slugify(item['title'])
            title_text = ZH_TITLES.get(item['id'], item['title']) if cn else item['title']
            title_esc = escape(title_text)
            case_href = f'./prompts/{slug}.md'
            vid_esc = escape(item['video_url'], quote=True)
            img_esc = escape(item['poster_url'], quote=True)
            prompt_label = '提示词' if cn else 'Prompt'
            video_label = '视频' if cn else 'Video'
            sub_label = 'Genie 4 · BeatAPI 画廊' if cn else 'Genie 4 · BeatAPI Gallery'
            cell = '\n'.join([
                '    <td width="33%" valign="top">',
                f'      <a href="{case_href}"><img src="{img_esc}" alt="{title_esc}" width="100%" /></a><br />',
                f'      <strong><a href="{case_href}">{title_esc}</a></strong><br />',
                f'      Google DeepMind · <a href="{case_href}">{prompt_label}</a> · <a href="{vid_esc}">{video_label}</a><br />',
                f'      <sub>{sub_label}</sub>',
                '    </td>',
            ])
            cells.append(cell)
        while len(cells) < 3:
            cells.append('    <td width="33%" valign="top"></td>')
        rows.append('  <tr>\n' + '\n'.join(cells) + '\n  </tr>')
    html = '<table>\n' + '\n'.join(rows) + '\n</table>'
    if video_only_items:
        if cn:
            hdr = '\n\n### 无独立封面官方视频演示\n\n| ID | 世界名称 | 来源 | 详情与视频 |\n| --- | --- | --- | --- |'
        else:
            hdr = '\n\n### Video-Only Official Excerpt (No Standalone Poster Published)\n\n| ID | World | Source | Prompt & Video |\n| --- | --- | --- | --- |'
        vrows = []
        for item in video_only_items:
            slug = slugify(item['title'])
            title_text = ZH_TITLES.get(item['id'], item['title']) if cn else item['title']
            p_lbl = '完整提示词' if cn else 'Full Prompt'
            v_lbl = '播放 WebM' if cn else 'Play WebM'
            vrows.append(
                f'| `{item["id"]}` | [{title_text}](./prompts/{slug}.md) | [Google DeepMind]({item["source_url"]}) | [{p_lbl}](./prompts/{slug}.md) · [{v_lbl}]({item["video_url"]}) |'
            )
        html += hdr + '\n' + '\n'.join(vrows)
    return html


def render_detail(item: dict) -> str:
    title = item['title']
    zh_title = ZH_TITLES.get(item['id'], '')
    lines = [
        f'# {title}',
        '',
    ]
    if zh_title:
        lines.extend([f'> {zh_title}', ''])
    lines.extend([
        f'**[Back to Gallery](../README.md)** · **[Play Video (WebM)]({item["video_url"]})** · **[Google DeepMind Source]({item["source_url"]})** · **[BeatAPI Gallery]({GALLERY_EN})**',
        '',
    ])
    if item.get('poster_url'):
        lines.extend([
            f'<a href="{escape(item["video_url"], quote=True)}"><img src="{escape(item["poster_url"], quote=True)}" alt="Preview of {escape(title)}" width="720" /></a>',
            '',
        ])
    else:
        lines.extend([
            f'> Official DeepMind blog video excerpt (no separate static poster published): **[Play WebM Video]({item["video_url"]})**',
            '',
        ])
    lines.extend([
        '## Metadata',
        '',
        '| Field | Value |',
        '| :--- | :--- |',
        f'| **Record ID** | `{item["id"]}` |',
        f'| **Model** | {item["model"]} |',
        f'| **Attribution** | [Google DeepMind]({item["source_url"]}) |',
        f'| **Recording Status** | {item.get("recording_status", "Official published excerpt")} |',
        f'| **Media Mode** | `{item.get("media_mode", "link-only")}` |',
        f'| **Video SHA-256** | `{item["video_sha256"]}` |',
        '',
        '## Full Original Prompt',
        '',
        '~~~~text',
        item['prompt'],
        '~~~~',
        '',
        '---',
        '',
        f'Curated by [BeatAPI]({GALLERY_EN}) · [Pricing]({PRICING_EN}) · [API Docs]({DOCS_URL})',
        '',
    ])
    return '\n'.join(lines)


def render_en(items: list[dict]) -> str:
    grid = render_grid(items, 'en')
    return f'''<p align="center">
  <a href="{GALLERY_EN}">
    <img src="./assets/readme-hero.png" alt="Genie 4: Awesome World Prompts — an explorer overlooking an imagined world" width="100%" />
  </a>
</p>

# Awesome Genie 4 Prompts

**{len(items)} official Google DeepMind Genie 4 world examples** with original prompts, preview frames, and direct video recordings — curated by [BeatAPI]({GALLERY_EN}).

**[Explore BeatAPI Gallery]({GALLERY_EN})** · **[Pricing]({PRICING_EN})** · **[API Docs]({DOCS_URL})** · **[Google DeepMind](https://deepmind.google/models/genie/)** · **[简体中文](./README.zh-CN.md)** · **[Contribute](./CONTRIBUTING.md)**

## Visual Prompt Gallery ({len(items)} Worlds)

{grid}

## Research Preview Notice

> Genie 4 is a research preview for trusted testers. Google notes that published demo sequences are shortened. The linked WebM recordings show official interactive world examples rather than playable worlds; all preview and video links point directly to Google-hosted media.

## Contributing

Have an original Genie 4 example with a complete prompt and recording? Please include the original source, creator, model evidence, reference inputs, and media permissions. See [CONTRIBUTING.md](./CONTRIBUTING.md).

## Attribution and Rights

This independent collection is maintained by [BeatAPI]({GALLERY_EN}) and is not affiliated with Google. Google and respective creators retain all rights to their prompts and recordings. This repository links directly to official media; attribution alone does not grant permission to copy or rehost it. Cover artwork is an original illustration and not a Genie 4 output.

Repository code is available under the [MIT License](./LICENSE).
'''


def render_zh(items: list[dict]) -> str:
    grid = render_grid(items, 'zh')
    return f'''<p align="center">
  <a href="{GALLERY_ZH}">
    <img src="./assets/readme-hero.png" alt="Genie 4 交互世界提示词画廊 — BeatAPI" width="100%" />
  </a>
</p>

# Awesome Genie 4 Prompts

收录 **{len(items)} 条 Google DeepMind 官方 Genie 4 交互世界示例**，附完整原始提示词、预览封面与官方演示视频直链，由 [BeatAPI]({GALLERY_ZH}) 独立整理维护。

**[浏览 BeatAPI 提示词画廊]({GALLERY_ZH})** · **[查看价格]({PRICING_ZH})** · **[API 文档]({DOCS_URL})** · **[Google DeepMind 官方页](https://deepmind.google/models/genie/)** · **[English](./README.md)** · **[贡献案例](./CONTRIBUTING.md)**

## 视觉提示词画廊（{len(items)} 个世界）

{grid}

## 研究预览说明

> Genie 4 目前仅向受信任测试者提供研究预览。Google 官方说明公开演示片段经过缩短；上述链接指向 Google 托管的演示视频录像，并非可直接在线交互的世界。

## 贡献与版权声明

欢迎提交附完整原始提示词、视频来源与权限说明的 Genie 4 案例，详见 [CONTRIBUTING.md](./CONTRIBUTING.md)。

本项目由 [BeatAPI]({GALLERY_ZH}) 独立整理，与 Google 无官方关联。原始视频、提示词及其他素材的权利归各自权利人所有，本仓库仅保留官方媒体外链而不擅自转存；封面插画为原创设计，非 Genie 4 生成。仓库脚本遵循 [MIT License](./LICENSE)。
'''


def main() -> None:
    items = json.loads((ROOT / 'prompts/catalog.json').read_text(encoding='utf-8'))
    prompts_dir = ROOT / 'prompts'
    prompts_dir.mkdir(parents=True, exist_ok=True)
    for item in items:
        slug = slugify(item['title'])
        (prompts_dir / f'{slug}.md').write_text(render_detail(item), encoding='utf-8')
    (ROOT / 'README.md').write_text(render_en(items), encoding='utf-8')
    (ROOT / 'README.zh-CN.md').write_text(render_zh(items), encoding='utf-8')
    print(f'Rendered README.md, README.zh-CN.md, and {len(items)} detail pages under prompts/*.md')


if __name__ == '__main__':
    main()
