"""Print a Top 5 file as Markdown, for the pull request's job summary, so it reads like the site."""

from __future__ import annotations

import sys
from pathlib import Path

from common import read_json, utf8_output


def render(top: dict) -> str:
    out = [f"## Top 5 · week of {top['week_start']}", "", f"### {top['cover_th']}", f"_{top['cover_en']}_", ""]
    if top.get("intro_th"):
        out += [top["intro_th"], "", f"_{top.get('intro_en', '')}_", ""]
    for i, it in enumerate(top["items"], 1):
        out += [f"#### {i}. {it['title_th']}", f"_{it['title_en']}_", "",
                f"**เกิดอะไรขึ้น** {it['what_th']}", "", f"**เกี่ยวกับเรายังไง** {it['why_th']}", ""]
        if it.get("term"):
            out += [f"**ศัพท์น่ารู้: {it['term']['word']}** {it['term']['th']}", ""]
        if it.get("money"):
            out += ["> ⚠️ shows the money warning", ""]
        out += [f"<details><summary>English</summary>\n\n{it['what_en']}\n\n{it['why_en']}\n\n</details>", ""]
        out += [" · ".join(f"[source {n}]({u})" for n, u in enumerate(it["links"], 1)), ""]
    out += ["Slides: download the **preview-site-and-slides** artifact below (folder `carousel/`).", ""]
    return "\n".join(out)


if __name__ == "__main__":
    utf8_output()
    for arg in sys.argv[1:]:
        print(render(read_json(Path(arg))))
