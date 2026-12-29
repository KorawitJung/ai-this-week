"""The clip check refuses anything that could mislead a viewer. No network, no rendering."""

from __future__ import annotations

import copy
import json
import re
import subprocess

import pytest
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CODE / "pipeline"))

import make_clip  # noqa: E402
from make_clip import KINDS, problems, split_beats  # noqa: E402

NEWS = [{"kind": "og_image" if n == 1 else "page_image", "file": f"img/1-{n}.png", "credit": "ภาพ: Example",
         "source_page": "https://example.com/a", **KINDS["og_image"], "on": ("close", *(f"beat{i}" for i in range(4)), *(f"card{i}" for i in range(3)))[n - 1]} for n in range(1, 9)]
AI = [{"kind": "gemini", "file": f"img/gemini-{n}.png", "credit": "สร้างด้วย Gemini", "prompt": f"p{n}",
       **KINDS["gemini"]} for n in (1, 2)]
# A clip under the current rules, a picture for every line. Its date is before Lu Feng, who has a test of his own.
GOOD = {
    "id": "2026-12-26-1",
    "story": {"title_th": "Google เปิดตัว Nano Banana 3", "summary_th": "x", "title_en": "x",
              "url": "https://example.com/a", "source": "Example"},
    "from": "test",
    "title": "Google launches Nano Banana 3",
    "beats": ["Google launches Nano Banana 3", "It splits a picture into layers", "But check what you see",
              "Edit again and again"],
    "caption_th": {"hook": "AI แต่งภาพแบบมี *เลเยอร์* มาแล้ว",
                   "cards": [{"head": "เกิดอะไรขึ้น", "text": "Google เปิดตัว Nano Banana 3"},
                             {"head": "ทำอะไรได้", "text": "แยกภาพเป็นเลเยอร์"},
                             {"head": "ทำไมต้องสนใจ", "text": "แต่งภาพเองง่ายขึ้น"}],
                   "takeaway": "ดูให้ดีก่อนเชื่อ"},
    "images": NEWS + AI,
    "graphics": {k: {"type": "flow", "join": "arrow", "nodes": [{"icon": "camera", "label": "Picture"}, {"icon": "eye", "label": "Layers"}]} for k in ("beat0", "beat1", "beat2", "beat3", "close")},
}


def _voiced():
    """GOOD with a voice: a Thai say line, an English and a Mandarin line for every slot."""
    spec = {**copy.deepcopy(GOOD), "voice": "edge"}
    keys = make_clip.slot_keys(spec)
    spec["say"] = {k: "ภาพไทย" for k in keys} | {"beat2": "แต่ต้องดูให้ดี"}
    spec["say_en"] = {k: "One short line." for k in keys}
    spec["say_zh"] = {k: "这是一句话。" for k in keys}
    return spec


def setup(tmp_path: Path) -> Path:
    img = tmp_path / GOOD["id"] / "img"
    img.mkdir(parents=True)
    for im in GOOD["images"]:
        (tmp_path / GOOD["id"] / im["file"]).write_bytes(b"\x89PNG")
    return tmp_path


def test_a_good_clip_passes(tmp_path):
    assert problems(GOOD, "clip", setup(tmp_path)) == []


def test_an_ai_image_cannot_carry_a_softer_label(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["images"][-1]["label"] = "ภาพประกอบ"
    assert any("label must be exactly" in p for p in problems(bad, "clip", setup(tmp_path)))


def test_an_unknown_image_kind_is_refused(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["images"][0]["kind"] = "google_search"
    assert any("kind must be one of" in p for p in problems(bad, "clip", setup(tmp_path)))


def test_a_news_image_needs_its_source_page_and_file(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["images"][0]["source_page"] = ""
    bad["images"][0]["file"] = "img/missing.png"
    found = problems(bad, "clip", setup(tmp_path))
    assert any("source_page" in p for p in found) and any("missing" in p for p in found)


def test_long_lines_money_and_blocked_topics_are_refused(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["beats"] = ["ก" * 46, "หุ้น AI ร่วง", "ข่าวเลือกตั้ง", "บรรทัดที่สี่"]
    found = " ".join(problems(bad, "clip", setup(tmp_path)))
    assert "the limit is 45" in found and "money" in found and "kept off the site" in found


def test_beats_split_at_spaces_within_the_limit():
    beats = split_beats("Google เปิดตัวโมเดลสร้างภาพ Nano Banana 3 ในระบบ Gemini โดยแยกวัตถุในภาพและแบ่งภาพเป็นเลเยอร์ได้")
    assert beats and all(len(b) <= 45 for b in beats)
    assert " ".join(beats).split() == "Google เปิดตัวโมเดลสร้างภาพ Nano Banana 3 ในระบบ Gemini โดยแยกวัตถุในภาพและแบ่งภาพเป็นเลเยอร์ได้".split()


def test_dotenv_fills_only_missing_non_empty_keys(tmp_path, monkeypatch):
    from make_clip import load_dotenv
    env = tmp_path / ".env"
    env.write_text("# GEMINI_API_KEY=commented\nGEMINI_API_KEY=from-file\nEMPTY_ONE=\nALREADY=from-file\n", encoding="utf-8")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("EMPTY_ONE", raising=False)
    monkeypatch.setenv("ALREADY", "from-shell")
    load_dotenv(env)
    import os
    assert os.environ["GEMINI_API_KEY"] == "from-file"
    assert "EMPTY_ONE" not in os.environ
    assert os.environ["ALREADY"] == "from-shell"


def test_add_image_labels_a_hand_made_gemini_picture_as_ai_and_is_idempotent(tmp_path, monkeypatch):
    import json
    import make_clip
    from make_clip import add_image
    monkeypatch.setattr(make_clip, "image_width", lambda path: 1530)
    specs, out = tmp_path / "specs", setup(tmp_path / "out")
    specs.mkdir()
    spec = copy.deepcopy(GOOD)
    spec["images"] = spec["images"][:-1]
    (specs / f"{GOOD['id']}.json").write_text(json.dumps(spec), encoding="utf-8")
    pic = tmp_path / "from-app.png"
    pic.write_bytes(b"\x89PNG fake picture")

    add_image(GOOD["id"], pic, "flat illustration of layers", specs, out)
    add_image(GOOD["id"], pic, "flat illustration of layers", specs, out)

    saved = json.loads((specs / f"{GOOD['id']}.json").read_text(encoding="utf-8"))
    added = [im for im in saved["images"] if im.get("prompt") == "flat illustration of layers"]
    assert len(added) == 1 and len(saved["images"]) == 10
    assert added[0]["kind"] == "gemini" and added[0]["label"] == "ภาพสร้างด้วย AI"
    assert problems(saved, "clip", out) == []


def test_add_image_refuses_a_file_that_is_not_a_picture(tmp_path):
    import json
    import pytest
    from make_clip import add_image
    specs = tmp_path / "specs"
    specs.mkdir()
    (specs / f"{GOOD['id']}.json").write_text(json.dumps(GOOD), encoding="utf-8")
    txt = tmp_path / "note.txt"
    txt.write_text("hello", encoding="utf-8")
    with pytest.raises(SystemExit):
        add_image(GOOD["id"], txt, "x", specs, tmp_path / "out")


def test_one_picture_in_two_sizes_counts_once():
    from make_clip import picture_key
    assert picture_key("https://x/i/1920x1080_Sweaters.max-1440x810.png") == picture_key("https://x/i/1920x1080_Sweaters.width-1200.format-webp.webp")
    assert picture_key("https://t/u/image-01.jpeg?resize=1200,680") == picture_key("https://t/u/image-01.jpeg?w=1024")
    assert picture_key("https://t/u/image-01.jpeg") != picture_key("https://t/u/image-02.jpeg")


def test_article_images_skip_avatars_icons_and_anything_outside_the_article():
    from make_clip import article_images
    html = ('<img src="https://v/menu-logo.png"><article>'
            '<img alt="author" sizes="125px" src="https://v/author.jpg">'
            '<img sizes="(max-width: 1200px) 100vw" src="https://v/big.jpg">'
            '<img width="96" src="https://v/icon.png"><img src="https://v/plain.jpg"></article>')
    assert article_images(html) == ["https://v/big.jpg", "https://v/plain.jpg"]


def test_fewer_than_five_images_is_refused_and_points_to_youtube(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["images"] = bad["images"][:4]
    found = " ".join(problems(bad, "clip", setup(tmp_path)))
    assert "needs at least 5" in found and "add-youtube" in found and "prompts" not in found


def test_draft_placeholders_and_a_missing_card_are_refused(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["caption_th"]["takeaway"] = "แก้ในไฟล์นี้ก่อน render"
    bad["caption_th"]["cards"].pop()
    found = " ".join(problems(bad, "clip", setup(tmp_path)))
    assert "takeaway: still the draft placeholder" in found and "exactly 3" in found


def test_prompts_cover_only_the_missing_images_and_never_ask_for_people():
    from make_clip import gemini_prompts
    spec = copy.deepcopy(GOOD)
    spec["images"] = spec["images"][:2]
    prompts = gemini_prompts(spec)
    assert len(prompts) == 3 and len(set(prompts)) == 3
    assert all("No people" in p for p in prompts)


def test_the_caption_keeps_the_ai_note_and_the_first_comment_carries_every_source():
    from make_clip import caption, first_comment
    spec = copy.deepcopy(GOOD)
    spec["images"][1]["source_page"] = "https://example.com/b"
    text, refs = caption(spec), first_comment(spec)
    assert "Made with AI" in text and "*" not in text and "https://" not in text and "ที่มา" not in text
    assert "- https://example.com/a" in refs and "- https://example.com/b" in refs and refs.count("https://example.com/a") == 1


def test_a_caption_note_reaches_the_caption_and_its_source_the_first_comment():
    from make_clip import caption, first_comment
    spec = copy.deepcopy(GOOD)
    spec["caption_note"] = {"text": "สัมภาษณ์เฉพาะผู้ใช้", "source_page": "https://example.com/note"}
    assert "หมายเหตุ: สัมภาษณ์เฉพาะผู้ใช้" in caption(spec) and "https://" not in caption(spec)
    assert "- https://example.com/note" in first_comment(spec)


def test_add_image_refuses_a_thumbnail(tmp_path, monkeypatch):
    import json
    import pytest
    import make_clip
    monkeypatch.setattr(make_clip, "image_width", lambda path: 200)
    specs = tmp_path / "specs"
    specs.mkdir()
    (specs / f"{GOOD['id']}.json").write_text(json.dumps(GOOD), encoding="utf-8")
    pic = tmp_path / "thumb.webp"
    pic.write_bytes(b"RIFF\x00\x00\x00\x00WEBP small")
    with pytest.raises(SystemExit, match="thumbnail"):
        make_clip.add_image(GOOD["id"], pic, "x", specs, tmp_path / "out")


def test_a_commons_image_needs_an_open_licence_and_its_author(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["images"][0] = {"kind": "commons", "file": "img/1-1.png", "credit": "ภาพ: x / Wikimedia Commons",
                        "label": KINDS["commons"]["label"], "license": "CC BY-NC 4.0",
                        "license_url": "https://creativecommons.org/licenses/by-nc/4.0", "author": "",
                        "source_page": "https://commons.wikimedia.org/wiki/File:X.jpg"}
    found = " ".join(problems(bad, "clip", setup(tmp_path)))
    assert "not CC0, public domain, CC BY or CC BY-SA" in found and "commons needs author" in found


def test_add_commons_keeps_author_and_licence_and_refuses_non_commercial(tmp_path, monkeypatch):
    import json
    import pytest
    import make_clip
    specs = tmp_path / "specs"
    specs.mkdir()
    (specs / f"{GOOD['id']}.json").write_text(json.dumps(GOOD), encoding="utf-8")
    monkeypatch.setattr(make_clip, "fetch", lambda url, limit=None: b"\x89PNG\r\n\x1a\n" + b"x" * 100)
    file = {"url": "https://upload.wikimedia.org/x.png", "source_page": "https://commons.wikimedia.org/wiki/File:X.png",
            "author": "Jane Doe", "license": "CC BY-SA 4.0", "license_url": "https://creativecommons.org/licenses/by-sa/4.0"}
    make_clip.add_commons(GOOD["id"], "X.png", specs, tmp_path / "out", lookup=lambda t: file)
    added = json.loads((specs / f"{GOOD['id']}.json").read_text(encoding="utf-8"))["images"][-1]
    assert added["author"] == "Jane Doe" and added["license"] == "CC BY-SA 4.0" and added["label"] == "ภาพจาก Wikimedia Commons"
    with pytest.raises(SystemExit, match="not CC0"):
        make_clip.add_commons(GOOD["id"], "Y.png", specs, tmp_path / "out", lookup=lambda t: {**file, "license": "CC BY-NC 4.0"})


def test_a_gemini_video_must_be_abstract_and_keep_review_frames(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["images"].append({"kind": "gemini_video", "file": "img/video-1.mp4", "credit": "สร้างด้วย Gemini",
                          "prompt": "a realistic news anchor at Google's launch event", **{k: KINDS["gemini_video"][k] for k in ("label", "license")}})
    found = " ".join(problems(bad, "clip", setup(tmp_path)))
    assert "abstract, not photorealistic" in found and "needs review_frames" in found


def test_a_video_or_a_repeated_picture_does_not_count_toward_the_five_pictures():
    from make_clip import stills
    spec = copy.deepcopy(GOOD)
    spec["images"] = spec["images"][:4] + [{"kind": "gemini_video"}, {**spec["images"][0], "on": "beat2"}]
    assert len(stills(spec)) == 4


def test_five_pictures_are_enough_and_one_may_show_on_two_lines(tmp_path):
    spec = copy.deepcopy(GOOD)
    spec["images"] = spec["images"][:5] + [{**spec["images"][0], "on": f"card{i}"} for i in range(3)]
    assert problems(spec, "clip", setup(tmp_path)) == []


def test_a_picture_made_for_the_cover_is_not_one_of_the_five():
    images = [{**im, "on": "cover"} if n == 0 else im for n, im in enumerate(GOOD["images"][:5])]
    assert len(make_clip.stills({"images": images})) == 4


def test_an_infographic_says_which_fact_it_shows(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["images"][-1] = {"kind": "infographic", "file": "img/gemini-2.png", "credit": "ทำโดย Claude",
                         **{k: KINDS["infographic"][k] for k in ("label", "license")}}
    assert any("infographic needs about" in p for p in problems(bad, "clip", setup(tmp_path)))


def test_a_figure_in_the_subtitles_is_one_from_the_story():
    said = "A tracker counted 17151 projects and 24 GWh"
    wrong = lambda **say: " ".join(make_clip.figure_problems(say, "clip", said))  # noqa: E731
    assert wrong(say={"beat0": "กว่า 17,000 โปรเจกต์ ใน 3 วัน"}, say_en={"beat0": "24 GWh"}) == ""
    assert "say beat0: 18000 is not a figure" in wrong(say={"beat0": "กว่า 18,000 โปรเจกต์"})
    assert "say_en close: 25 is not a figure" in wrong(say_en={"close": "25 GWh"})


def _clip(tmp_path):
    import subprocess as sp
    v = tmp_path / "src.mp4"
    sp.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:s=320x180:d=2", str(v)], check=True)
    return v


def test_add_youtube_takes_only_creative_commons_and_keeps_the_channel(tmp_path):
    import json as _json
    from make_clip import add_youtube, caption
    specs, out = tmp_path / "specs", setup(tmp_path)
    specs.mkdir()
    spec = copy.deepcopy(GOOD)
    (specs / f"{spec['id']}.json").write_text(_json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    src = _clip(tmp_path)
    cut = lambda url, a, b, dest: src  # noqa: E731
    std = lambda url: {"id": "abc", "channel": "Google", "channel_id": "UCK8sQmJBp8GCxrOtXWBpyEA", "license": None}  # noqa: E731
    add_youtube(spec["id"], "https://youtu.be/abc", 1, 4, "demo", specs, out, meta=std, cut=cut)
    first = _json.loads((specs / f"{spec['id']}.json").read_text(encoding="utf-8"))["images"][-1]
    assert first["license"].startswith("Standard YouTube licence") and first["author"] == "Google"
    with pytest.raises(SystemExit, match="official list"):
        add_youtube(spec["id"], "https://youtu.be/abc", 1, 4, "demo", specs, out, meta=lambda u: {
            "id": "abc", "channel": "SA Tech", "license": "Creative Commons Attribution license (reuse allowed)"}, cut=cut)
    cc = lambda url: {"id": "abc", "channel": "SA Tech", "channel_id": "UCK8sQmJBp8GCxrOtXWBpyEA",  # noqa: E731
                      "license": "Creative Commons Attribution license (reuse allowed)"}
    import subprocess as sp
    src2 = tmp_path / "src2.mp4"
    sp.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=c=red:s=320x180:d=2", str(src2)], check=True)
    add_youtube(spec["id"], "https://youtu.be/abc", 1, 4, "demo", specs, out, meta=cc, cut=lambda *a: src2)
    saved = _json.loads((specs / f"{spec['id']}.json").read_text(encoding="utf-8"))
    im = saved["images"][-1]
    assert im["kind"] == "youtube" and im["author"] == "SA Tech" and im["license"] == "CC BY 3.0"
    assert len(im["review_frames"]) == 3 and problems(saved, "clip", out) == []
    im["license"] = "anything else"
    assert "must be CC BY 3.0" in " ".join(problems(saved, "clip", out))
    im["license"] = "CC BY 3.0"
    from make_clip import first_comment
    assert "- https://www.youtube.com/watch?v=abc (SA Tech, CC BY 3.0)" in first_comment(saved)


def test_a_voiceover_gives_each_line_its_own_slot_and_starts_it_there():
    from make_clip import timing, voice_lines, voice_starts
    keys = [k for k, _ in voice_lines(GOOD)]
    assert keys[0] == "hook" and keys[-1] == "close" and len(keys) == 1 + 3 + len(GOOD["beats"]) + 1
    assert all("*" not in text for _, text in voice_lines(GOOD))
    t = timing(GOOD, {"hook": 4.0, "card1": 5.0, "beat0": 2.0, "close": 9.0})
    assert t["hook"] == 4.4 and t["card_each"] == [3, 5.3, 3] and t["beat_each"][:2] == [2.3, 3.3] and t["close"] == 9.8
    s = voice_starts(GOOD, t)
    assert s["beat1"] == round(4.4 + 2.3, 2) and s["card1"] == round(4.4 + t["story"] + 3, 2)
    assert s["close"] == round(t["hook"] + t["cards"] + t["story"], 2)
    assert timing(GOOD) == timing(GOOD, {})


def test_spoken_lines_use_say_and_read_names_and_figures_in_thai(tmp_path):
    from make_clip import voice_lines
    spec = copy.deepcopy(GOOD)
    spec["say"] = {"hook": "เอาแล้ว! แยกภาพเป็นเลเยอร์", "card0": "AI แต่งภาพ", "beat0": "Google เปิดตัว Nano Banana 3"}
    lines = dict(voice_lines(spec))
    assert lines["card0"] == "เอไอ แต่งภาพ"
    assert lines["hook"] == "เอาแล้ว! แยกภาพเป็น layer" and lines["beat0"] == "กูเกิล เปิดตัว นาโน Banana สาม"
    spec["say"] = {"beat99": "x"}
    assert "say keys" in " ".join(problems(spec, "clip", setup(tmp_path)))


def test_english_runs_are_split_from_thai_so_they_can_be_read_slower():
    from make_clip import split_english
    assert split_english("เรื่องเป็นยังไง? Google เปิดตัว Nano Banana 3 model ภาพ") == [
        (False, "เรื่องเป็นยังไง?"), (True, "Google"), (False, "เปิดตัว"), (True, "Nano Banana 3 model"), (False, "ภาพ")]


def test_each_line_gets_a_delivery_that_rises_and_falls():
    from make_clip import _rate, mood
    assert mood("hook", "AI มาแล้ว") == "excited" and mood("beat2", "เอาแล้ว!") == "excited"
    assert mood("beat9", "แต่ต้องระวังนะ...") == "serious" and mood("card0", "เรื่องเป็นยังไง?") == "asking"
    assert mood("beat1", "ใช้ได้ในระบบ Gemini") == "bright"
    assert _rate("-20%", 8) == "-12%" and _rate("+0%", -8) == "-8%"


def test_a_gentle_clip_is_never_read_excitedly(tmp_path, monkeypatch):
    import make_clip
    feels = []
    def tts(text, dest, feel="bright"):
        feels.append(feel)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=d=0.5", str(dest)], check=True)
    make_clip.speak({**copy.deepcopy(GOOD), "tone": "gentle", "voice": "x"}, tmp_path, tts)
    assert set(feels) == {"gentle"}


def test_a_story_off_the_brief_cites_all_its_pages_and_keeps_its_own_hashtags():
    from make_clip import HASHTAGS, caption, first_comment
    spec = copy.deepcopy(GOOD)
    spec["story"]["pages"] = ["https://example.com/zoo"]
    spec["hashtags"] = "#punch"
    assert "- https://example.com/zoo" in first_comment(spec)
    assert "#punch" in caption(spec) and HASHTAGS not in caption(spec)


def test_the_clip_shows_the_logo_but_no_headline_tag_or_length_promise():
    from make_clip import ROOT
    page = (ROOT / "pipeline" / "clip.html").read_text(encoding="utf-8")
    for word in ("ข่าว AI", "AI สัปดาห์นี้", "สรุปจบใน", "Comment A or B"):
        assert word not in page, f"the owner removed {word} from the clip screen"
    assert page.count("brand/lockup-paper.svg") == 1 and (ROOT / "pipeline" / "brand" / "lockup-paper.svg").is_file()


def test_a_motion_graphic_cannot_invent_a_number_a_beat_or_a_kind():
    spec = {"beats": ["a"], "graphics": {"beat0": {"type": "dots", "count": 61, "one": "x", "all": "y"},
                                         "beat7": {"type": "stamp", "text": "x"}}}
    found = " ".join(make_clip.graphic_problems(spec, "clip", "a troop of 60"))
    assert "61 is not a figure" in found and "no such line" in found
    spec["graphics"] = {"beat0": {"type": "dots", "count": 60, "one": "x", "all": "y"}}
    assert make_clip.graphic_problems(spec, "clip", "a troop of 60") == []
    spec["graphics"] = {"beat0": {"type": "hologram"}}
    assert "type must be one of" in make_clip.graphic_problems(spec, "clip", "")[0]


def test_a_cued_graphic_appears_when_its_word_is_spoken():
    spec = copy.deepcopy(GOOD)
    spec["say"] = {"beat0": "ต่อได้กับ TikTok แล้วก็ YouTube"}
    spec["graphics"] = {"beat0": {"type": "checklist", "items": ["TikTok", "YouTube"], "cues": ["TikTok", "YouTube"]}}
    assert make_clip.graphic_problems(spec, "clip", "") == []
    first, second = make_clip.cued_graphics(spec, make_clip.timing(spec, {"beat0": 6.0}))["beat0"]["times"]
    assert 0 < first < second < 6
    assert "times" not in spec["graphics"]["beat0"]

    spec["graphics"]["beat0"]["cues"] = ["YouTube", "TikTok"]
    assert "'TikTok' is not in the spoken line" in " ".join(make_clip.graphic_problems(spec, "clip", ""))
    spec["graphics"]["beat0"]["cues"] = ["TikTok"]
    assert "one spoken word for each of its 2 parts" in " ".join(make_clip.graphic_problems(spec, "clip", ""))
    spec["graphics"]["beat0"] = {"type": "stamp", "text": "x", "cues": ["TikTok"]}
    assert "take cues" in " ".join(make_clip.graphic_problems(spec, "clip", ""))


def test_a_chat_graphic_needs_its_request_and_invents_no_number():
    spec = {"beats": ["a"], "graphics": {"beat0": {"type": "chat", "file": "logo.png"}}}
    assert "chat needs ask" in " ".join(make_clip.graphic_problems(spec, "clip", ""))
    spec["graphics"]["beat0"]["ask"] = "ทำวิดีโอ 30 วินาที"
    assert "30 is not a figure" in " ".join(make_clip.graphic_problems(spec, "clip", ""))
    assert make_clip.graphic_problems(spec, "clip", "a 30 second video") == []


def test_a_chat_graphic_says_it_is_a_mock_up():
    js = (CODE / "pipeline" / "graphics.js").read_text(encoding="utf-8")
    assert "Mock-up, not a real screen" in js.split("\n  chat(g, t")[1].split("\n  },")[0]


def test_every_graphic_kind_the_check_allows_is_one_the_template_draws():
    js = "".join((CODE / "pipeline" / f).read_text(encoding="utf-8") for f in ("graphics.js", "kit.js"))
    assert all(f"\n  {kind}(g, t" in js for kind in set(make_clip.GRAPHICS) - {"solo", "page"})
    page = (CODE / "pipeline" / "clip.html").read_text(encoding="utf-8")
    assert 'g.type === "solo"' in page and "castOf(g)" in page and "g.file" in page   # and the kinds a clip may use: solo, ai and versus, character


KIT = {
    "bars": {"rows": [{"label": "Before", "value": "$35"}, {"label": "Now", "value": "$67.50"}]},
    "share": {"value": "1 in 5", "label": "do factory work"},
    "stages": {"stages": [{"label": "Senate", "state": "done"}, {"label": "President", "state": "now"}]},
    "map": {"places": ["US", "China"], "link": True},
    "date": {"dates": [{"top": "DEC", "big": "16", "label": "Photoshop"}]},
    "guard": {"by": "Attackers", "what": "Banks", "held": True},
    "switch": {"label": "Generative AI", "to": "off", "items": ["Expand", "Remove"]},
    "claim": {"who": "Micron's CEO", "says": "2027 HBM is sold out", "level": "claimed"},
    "prop": {"prop": "price_tag", "text": "$67.50", "label": "2GB board", "items": ["$35 before"]},
    "ai": {"who": "Claude", "pose": "hello", "label": "Anthropic's model", "items": ["on Dec 16"]},
    "versus": {"a": {"who": "Gemini", "pose": "win", "label": "Google's Gemini"}, "b": {"who": "Claude", "pose": "fight_guard"}, "lead": "a", "because": "Gemini beats Claude"},
    "solo": {"prop": "folder", "text": "Data"},
    "page": {},
    "cards": {"cards": [{"icon": "money", "label": "Finance"}, {"icon": "robot", "label": "Agents"}, {"icon": "shield", "label": "Defense"}]},
    "path": {"stops": [{"icon": "gavel", "label": "Senate"}, {"icon": "users", "label": "House"}]},
    "click": {"label": "Preferences", "then": "Turn it off"},
    "icons": {"lines": [{"icon": "doc", "label": "Safety Case"}, {"icon": "eye", "label": "Inspections"}]},
    "apps": {"text": "App", "cards": [{"icon": "chat", "label": "Chat"}, {"icon": "mail", "label": "Mail"}]},
}
KIT_FACTS = "A 2GB board was $35 and now costs $67.50. Fewer than one in five, 1 in 5, on Dec 16, for 2027. Gemini beats Claude in one test."


def kit_problems(kind, said=KIT_FACTS, **change):
    return " ".join(make_clip.graphic_problems({**GOOD, "graphics": {"beat0": {"type": kind, **KIT[kind], **change}}}, "clip", said))


def test_every_kind_in_the_motion_kit_has_a_sample_that_passes_and_a_sound():
    import motion_kit
    assert set(KIT) == set(motion_kit.GRAPHICS)
    for kind in KIT:
        assert kit_problems(kind) == "", kind
        assert motion_kit.sounds({"type": kind, **KIT[kind]}), kind


@pytest.mark.parametrize("kind, change, says", [
    ("bars", {"rows": [{"label": "Before", "value": "$35"}, {"label": "Now", "value": "67.50%"}]}, "share one unit"),
    ("bars", {"rows": [{"label": "Before", "value": "$35"}, {"label": "Now", "value": "more"}]}, "needs a figure"),
    ("bars", {"rows": [{"label": "Before", "value": "$35"}]}, "2 to 4 rows"),
    ("bars", {"rows": [{"label": "Before", "value": "$35"}, {"label": "Now", "value": "$99"}]}, "99 is not a figure"),
    ("share", {"value": "many"}, "like '1 in 5' or '74%'"),
    ("share", {"value": "3 in 5"}, "3 is not a figure"),
    ("stages", {"stages": [{"label": "Senate", "state": "passed"}, {"label": "House", "state": "now"}]}, "'passed' must be one of"),
    ("map", {"places": ["Atlantis"]}, "'Atlantis' is not on the map"),
    ("date", {"dates": [{"top": "DECEMBER", "big": "16"}]}, "over 7 characters"),
    ("date", {"dates": [{"top": "DEC", "big": "17"}]}, "17 is not a figure"),
    ("switch", {"to": "maybe"}, "'on' or 'off'"),
    ("claim", {"level": "true"}, "level must be one of"),
    ("claim", {"says": "2028 HBM is sold out"}, "2028 is not a figure"),
    ("prop", {"prop": "rocket"}, "there is no prop 'rocket'"),
    ("prop", {"text": "$99"}, "99 is not a figure"),
    ("prop", {"text": "Far too long"}, "over 10 characters"),
    ("prop", {"prop": "gavel"}, "have a blank face for text"),
    ("prop", {"prop": "flag_china", "text": ""}, "the story never names it"),
    ("prop", {"items": ["a", "b", "c", "d"]}, "up to 3 lines"),
    ("prop", {"prop": "typing_1"}, "there is no prop 'typing_1'"),   # one frame of a prop that moves
    ("ai", {"who": "HAL"}, "there is no AI 'HAL'"),
    ("ai", {"who": "Grok"}, "never name Grok"),
    ("ai", {"pose": "dance"}, "has no pose 'dance'"),
    ("ai", {"pose": "worried"}, "`because` must repeat the story's words"),
    ("ai", {"pose": "fight_strike", "because": "Claude hits back"}, "`because` must repeat the story's words"),
    ("ai", {"items": ["a", "b", "c", "d"]}, "up to 3 lines"),
    ("ai", {"label": "Opus 9"}, "9 is not a figure"),
    ("versus", {"a": "Gemini"}, "a and b each need who and pose"),
    ("versus", {"b": {"who": "Grok", "pose": "work"}}, "never name Grok"),
    ("versus", {"b": {"who": "Claude", "pose": "work", "label": "Opus 9"}}, "9 is not a figure"),
    ("versus", {"because": "Claude lost"}, "set the two against each other"),
    ("versus", {"lead": "Gemini"}, "lead must be 'a' or 'b'"),
    ("versus", {"lead": "b"}, "a wins only as the lead"),
])
def test_the_motion_kit_refuses_what_it_cannot_draw_or_the_story_does_not_say(kind, change, says):
    assert says in kit_problems(kind, **change)


def test_a_pose_that_shows_a_result_is_allowed_on_the_storys_words():
    assert kit_problems("ai", pose="fight_guard", because="Gemini beats Claude") == ""
    assert kit_problems("ai", who="ChatGPT", said="OpenAI said so on Dec 16") == ""   # the company's news may show its product


def test_ai_mascots_are_never_in_a_loss():
    import motion_kit
    ai = lambda n: {f"beat{i}": {"type": "ai", **KIT["ai"]} for i in range(n)}  # noqa: E731
    assert motion_kit.cast_problems({"graphics": ai(4)}, "clip") == []
    assert "gentle clip shows no AI's mascot" in " ".join(motion_kit.cast_problems({"graphics": ai(1), "tone": "gentle"}, "clip"))


def test_a_share_the_story_spells_out_may_be_counted_but_only_that_one():
    assert kit_problems("share", said="almost two-thirds of the total", value="2 in 3") == ""
    assert "is not a figure" in kit_problems("share", said="almost two-thirds of the total", value="1 in 3")


def test_an_icon_that_does_not_exist_is_refused():
    """Two clips of 2026-12-24 went out with blank boxes: their icons were never drawn."""
    drawn = {"type": "flow", "join": "arrow", "nodes": [{"icon": "prop_gavel", "label": "a"}, {"icon": "prop_bill", "label": "b"}]}
    check = lambda g: " ".join(make_clip.graphic_problems({**GOOD, "graphics": {"beat0": g}}, "clip", ""))
    assert check(drawn) == ""
    assert "all of its icons are drawn or none" in check({**drawn, "nodes": [drawn["nodes"][0], {"icon": "doc", "label": "b"}]})
    for g in ({"type": "flow", "join": "arrow", "nodes": [{"icon": "rocket", "label": "a"}, {"icon": "chip", "label": "b"}]},
              {"type": "guard", **KIT["guard"], "icon_a": "rocket"}):
        assert "there is no icon 'rocket'" in " ".join(make_clip.graphic_problems({**GOOD, "graphics": {"beat0": g}}, "clip", ""))


def test_a_figure_that_ends_a_sentence_counts_as_the_storys():
    assert "35.5" not in kit_problems("bars", said="It was $20.1. Now it is $35.5.", rows=[{"label": "a", "value": "$20.1"}, {"label": "b", "value": "$35.5"}])
    assert "5 is not a figure" in kit_problems("share", said="Opus 5.6 and 1 thing", value="1 in 5")


def test_a_drawn_place_must_exist_stand_alone_and_invent_nothing():
    import motion_kit
    check = lambda scenes, **more: " ".join(motion_kit.scene_problems({**GOOD, "images": [], "scenes": scenes, **more}, "clip", "Nano Banana 3"))
    assert check({"beat0": "courtroom", "beat1": {"name": "stage", "text": "Banana 3"}}) == ""
    assert "name must be one of" in check({"beat0": "beach"})
    assert "no such beat" in check({"beat9": "courtroom"})
    assert "would hide it" in check({"beat0": "courtroom"}, images=[{"on": "beat0"}])
    assert check({f"beat{i}": "courtroom" for i in range(4)}) == ""   # no most since 2026-12-28
    assert "gentle clip shows no drawn place" in check({"beat0": "courtroom"}, tone="gentle")
    assert "over 14 characters" in check({"beat0": {"name": "stage", "text": "Far too long a title"}})
    assert "7 is not a figure" in check({"beat0": {"name": "stage", "text": "V7"}})
    assert "only arena, desk, newsroom, stage show text" in check({"beat0": {"name": "courtroom", "text": "Hi"}})
    assert "the story never names it" in check({"beat0": "capitol"})   # the picture is plainly the US Capitol
    assert "never names" not in " ".join(motion_kit.scene_problems({**GOOD, "images": [], "scenes": {"beat0": "capitol"}}, "clip", "The US Senate votes"))


def effect_check(effects, said="It costs $67.50", **more):
    spec = {**copy.deepcopy(GOOD), "effects": effects, **more}
    import motion_kit
    return " ".join(motion_kit.effect_problems(spec, "clip", said) + make_clip.effect_cue_problems(spec, "clip"))


def test_an_effect_must_exist_point_at_something_and_invent_nothing():
    assert effect_check({"beat0": "spark", "beat1": {"name": "circle", "x": 40, "y": 62, "size": 30}, "beat2": {"name": "card", "text": "$67.50"}}) == ""
    assert "name must be one of" in effect_check({"beat0": "explosion"})
    assert "no such beat" in effect_check({"beat9": "spark"})
    assert effect_check({f"beat{i}": "spark" for i in range(4)}) == ""   # no most since 2026-12-28
    for off in ({"tone": "gentle"}, {"fx": False}):
        assert "plays no effects" in effect_check({"beat0": "spark"}, **off)
    assert "needs x, y and size" in effect_check({"beat0": "arrow"})
    assert "x must be a number from 0 to 100" in effect_check({"beat0": {"name": "arrow", "x": 140, "y": 5, "size": 30}})
    assert "never name grok" in effect_check({"beat0": "grok"}).lower() and effect_check({"beat0": "grok"}, said="xAI trains Grok") == ""   # a brand's colours
    assert "note needs text" in effect_check({"beat0": "note"}) and "spark shows no text" in effect_check({"beat0": {"name": "spark", "text": "Hi"}})
    assert "99 is not a figure" in effect_check({"beat0": {"name": "card", "text": "$99"}})
    assert "is not in the spoken line" in effect_check({"beat0": {"name": "spark", "cue": "ไม่มีคำนี้"}})


def test_an_effect_starts_at_its_word():
    spec = copy.deepcopy(GOOD)
    spec["say"] = {"beat0": "ต่อได้กับ TikTok แล้วก็ YouTube"}
    spec["effects"] = {"beat0": {"name": "spark", "cue": "YouTube"}, "beat2": "impact"}
    t = make_clip.timing(spec, {"beat0": 6.0})
    got = make_clip.timed_effects(spec, t)
    assert 2 < got["beat0"]["at"] < 6 and got["beat2"]["at"] == 0.35
    assert ("digital-glitch-subtle", round(make_clip.voice_starts(spec, t)["beat0"] + got["beat0"]["at"], 3)) in make_clip.sound_effects(spec, t)


def test_a_cue_takes_its_second_from_the_voice_when_the_voice_has_word_times():
    words = [[0.0, "ต่อ"], [0.4, "ได้"], [2.5, "TikTok"], [4.1, "แล้ว"], [4.4, "ก็"], [4.9, "YouTube"]]
    assert make_clip.cue_seconds("ต่อได้ TikTok แล้วก็ YouTube", ["TikTok", "YouTube"], 6.0, words) == [2.5, 4.9]
    guess = make_clip.cue_seconds("ต่อได้ TikTok แล้วก็ YouTube", ["TikTok", "YouTube"], 6.0)
    assert 0 < guess[0] < guess[1] < 6 and make_clip.cue_seconds("a", ["b"], 6.0, words) == [None]


def test_word_times_are_read_beside_the_voice_file_and_follow_the_clips_speed(tmp_path):
    (tmp_path / "abc.json").write_text('[[1.0, "x"]]', encoding="utf-8")
    lines = [("beat0", tmp_path / "abc-x1.25-lv2.mp3", 3.0), ("beat1", tmp_path / "old-x1.0-lv2.mp3", 3.0)]
    assert make_clip.word_times({"speed": 1.25}, lines) == {"beat0": [[0.8, "x"]]}


def test_a_whole_screen_beat_stands_alone_and_hands_rest_on_the_story():
    import motion_kit
    solo = {"type": "solo", "prop": "folder", "text": "Data"}
    spec = {"beats": ["a"] * 4, "graphics": {"beat0": solo, "beat2": {"type": "page"}}}
    assert motion_kit.lone_problems(spec, "clip") == [] and make_clip.graphic_problems(spec, "clip", "") == []
    assert motion_kit.shows_drawing(spec)
    crowded = {**spec, "images": [{"on": "beat0"}], "scenes": {"beat2": "soc"}}
    assert sum("takes the whole screen" in p for p in motion_kit.lone_problems(crowded, "clip")) == 2
    found = " ".join(motion_kit.lone_problems({**spec, "graphics": {f"beat{i}": {"type": "page"} for i in range(4)}}, "clip"))
    assert "the most is 3" in found and "one beat at most" in found
    hands = {**solo, "hands": True, "because": "send it out"}
    assert motion_kit.problems(hands, "x", "files send it out") == [] and "handed over" in motion_kit.problems(hands, "x", "files")[0]
    assert "no prop" in motion_kit.problems({"type": "solo", "prop": "hand_give"}, "x")[0]


def test_the_page_and_the_checks_name_the_same_pictures():
    """Every name a spec may use has its picture, and every picture the drawing code asks for exists."""
    import re

    import motion_kit
    js = {f: (CODE / "pipeline" / f).read_text(encoding="utf-8") for f in ("kit.js", "scenes.js", "effects.js")}
    files = {p.stem for p in motion_kit.PICTURES.glob("*.webp")}
    assert set(re.findall(r'pic\("(\w+)"', js["kit.js"])) | motion_kit.FACES | set(motion_kit.ACTS) <= {f[5:] for f in files if f.startswith("prop_")} | motion_kit.FILMS
    assert set(re.findall(r'"(fg_\w+)"', js["scenes.js"])) <= files and motion_kit.TAKES_TEXT <= motion_kit.SCENES
    for name in motion_kit.EFFECTS:
        assert re.search(rf"\n  {name}: |\"{name}\"|\b{name}: \[\"paper", js["effects.js"]), name
    assert {f"fx_{n}_{i}" for n in ("impact", "puff", "spark", "confetti", "crack", "alarm") for i in range(1, 5)} <= files
    assert {f"fx_mark_{m}" for m in motion_kit.MARKS} | {f"fx_paper_{p}" for p in ("wide", "square", "sticky", "tape")} <= files
    assert {f"fx_{n}_{i}" for n in ("claude", "chatgpt", "gemini", "grok", "antigravity", "send", "tokens", "glitch", "levelup", "clash") for i in range(1, 5)} <= files
    assert {f"logo_{who.lower().replace(' ', '')}" for who in motion_kit.AIS} == {f for f in files if f.startswith("logo_")}
    assert all({"hello", "work", "win", "worried"} <= poses for poses in motion_kit.POSES.values()) and sum(map(len, motion_kit.POSES.values())) == sum(f.startswith("ai_") for f in files)
    assert motion_kit.FILMS and all(re.search(rf'(once|round)\("{f}"', js["kit.js"]) for f in motion_kit.FILMS)
    assert sum(p.stat().st_size for p in motion_kit.PICTURES.glob("*.webp")) < 8e6   # they are in the repository


@pytest.mark.parametrize("kind, change, says", [
    ("cards", {"cards": KIT["cards"]["cards"][:2]}, "3 to 5"),
    ("path", {"stops": [{"icon": "gavel", "label": "Senate"}, {"label": "House"}]}, "needs"),
    ("path", {"stops": [{"icon": "prop_gavel", "label": "Senate"}, {"icon": "prop_bill", "label": "House"}]}, "drawn icons are for"),
    ("icons", {"lines": [{"icon": "rocket", "label": "Launch"}, {"icon": "doc", "label": "Paper"}]}, "no icon 'rocket'"),
    ("icons", {"lines": [{"icon": "doc", "label": "Seventeen letters"}] * 4}, "over 16 characters"),
    ("apps", {"text": "A long app name"}, "over 10 characters"),
    ("click", {"then": "Saves $99"}, "99 is not a figure"),
])
def test_the_second_set_of_graphics_refuses_what_it_cannot_draw_or_the_story_never_says(kind, change, says):
    assert says in kit_problems(kind, **change)


def test_a_peek_names_a_drawn_thing_and_a_blur_takes_no_cue():
    import motion_kit
    def wrong(e): return " ".join(motion_kit.effect_problems({"beats": ["a"], "effects": {"beat0": e}}, "clip", "a ruling"))
    assert wrong({"name": "peek", "prop": "gavel"}) == wrong({"name": "peek", "prop": "gavel", "side": "left"}) == wrong("blur") == ""
    assert "peek needs a prop" in wrong("peek") and "side must be" in wrong({"name": "peek", "prop": "gavel", "side": "top"})
    assert "never names it" in wrong({"name": "peek", "prop": "flag_china"})
    assert "takes no cue" in wrong({"name": "blur", "cue": "a"})


def test_a_blur_starts_just_before_its_beat_ends():
    import motion_kit
    spec = {**copy.deepcopy(GOOD), "effects": {"beat0": "blur"}}
    t = make_clip.timing(spec)
    assert make_clip.timed_effects(spec, t)["beat0"]["at"] == round(t["beat_each"][0] - motion_kit.BLUR, 2)
    assert f"T.beat_each[+key.slice(4)] - {motion_kit.BLUR}, {motion_kit.BLUR})" in (CODE / "pipeline" / "clip.html").read_text(encoding="utf-8")


def test_every_mascot_that_says_hello_has_a_hand_to_wave():
    import re
    import motion_kit
    js = (CODE / "pipeline" / "kit.js").read_text(encoding="utf-8").split("const WAVES = {")[1].split("\n};")[0]
    assert set(re.findall(r"^  (\w+): \[\[", js, re.M)) == {who.lower().replace(" ", "") for who, poses in motion_kit.POSES.items() if "hello" in poses}


def test_a_drawn_picture_is_marked_on_screen_and_in_the_caption():
    import motion_kit
    notice = "Made with AI"
    page = (CODE / "pipeline" / "clip.html").read_text(encoding="utf-8")
    assert notice in page and 'panel.includes("pipeline/kit/")' in page and "drawn ||= AI.has(" in page
    plain = copy.deepcopy(GOOD)
    plain["images"] = [{**im, "kind": "official"} for im in plain["images"]]
    plain.pop("graphics", None)
    assert notice not in make_clip.caption(plain) and not motion_kit.shows_drawing(plain)
    for change in ({"scenes": {"beat0": "soc"}}, {"graphics": {"beat0": {"type": "prop", "prop": "gavel", "label": "x"}}},
                   {"graphics": {"beat0": {"type": "ai", **KIT["ai"]}}}, {"graphics": {"beat0": {"type": "versus", **KIT["versus"]}}},
                   {"graphics": {"beat0": {"type": "flow", "nodes": [{"icon": "prop_gavel", "label": "a"}, {"icon": "prop_bill", "label": "b"}]}}}):
        assert notice in make_clip.caption({**plain, **change}), change


def _drawn(tmp_path, **graphic):
    """GOOD with one drawn person on beat 0 and the picture in place; returns what the check says."""
    root, spec = setup(tmp_path), copy.deepcopy(GOOD)
    spec["story"]["facts"] = [{"url": "https://example.com/a", "text": "Sam Altman posted on X, calling for a regulator. "
                               "Sam Altman wrote: \u201cThis is an urgent moment for AI.\u201d He said OpenAI slowed down."}]
    g = {"type": "character", "person": "Sam Altman", "pose": "p29_phone_typing",
         "because": "posted on X, calling", **graphic}
    spec["graphics"]["beat0"] = g
    (root / spec["id"] / make_clip.character_file(g)).write_bytes(b"RIFF")
    return spec, root


def test_a_drawn_person_must_be_in_the_story_and_the_pose_rest_on_its_words(tmp_path):
    spec, root = _drawn(tmp_path)
    assert problems(spec, "clip", root) == []
    for change, said in [({"person": "Elon Musk"}, "never name 'Elon Musk'"), ({"because": "signed the bill"}, "`because` must repeat"),
                         ({"because": "X"}, "`because` must repeat"), ({"because": ""}, "`because` must repeat"),
                         ({"pose": "e15_shocked_stunned"}, "must be a p or ref picture"), ({"pose": "p52_other"}, "is missing; run"),
                         ({"items": ["a", "b", "c", "d"]}, "up to 3 lines"), ({"label": "Slowed 40%"}, "40 is not a figure")]:
        bad = copy.deepcopy(spec)
        bad["graphics"]["beat0"].update(change)
        assert said in " ".join(problems(bad, "clip", root)), change


def test_a_neutral_pose_needs_no_reason_and_a_misdrawn_one_is_refused(tmp_path):
    spec, root = _drawn(tmp_path, pose="p01_neutral_idle", because="")
    assert problems(spec, "clip", root) == []
    spec["story"]["title_en"] = "Mark Zuckerberg"
    spec["graphics"]["beat0"].update(person="Mark Zuckerberg", pose="p04_point_three")
    assert "is drawn wrong" in " ".join(problems(spec, "clip", root))


def test_a_quote_card_holds_only_words_a_page_puts_in_quotation_marks(tmp_path):
    spec, root = _drawn(tmp_path, type="quote", pose="p01_neutral_idle", quote="This is an urgent moment for AI", **{"from": "Post on X"})
    del spec["graphics"]["beat0"]["because"]
    said = spec["story"]["facts"][0]["text"]
    assert make_clip.character_problems(spec, "clip", said, root) == []
    assert "is made of sentences" in " ".join(problems(spec, "clip", root))   # so a clip can't use one now
    for quote in ("OpenAI slowed down", "This is an urgent moment", "This is an urgent moment for OpenAI"):   # a paraphrase, a cut, a change
        spec["graphics"]["beat0"]["quote"] = quote
        assert "these exact words in quotation marks" in " ".join(problems(spec, "clip", root)), quote
    spec["graphics"]["beat0"].update(quote="This is an urgent moment for AI.", pose="p17_table_lean_grill")
    assert "takes a neutral pose" in " ".join(problems(spec, "clip", root))


def test_drawn_people_are_never_in_a_loss_and_always_disclosed(tmp_path):
    spec, root = _drawn(tmp_path)
    assert "Made with AI" in make_clip.caption({**spec, "images": NEWS})
    assert "Made with AI" not in make_clip.caption({**spec, "images": NEWS, "graphics": {}})
    assert "gentle clip shows no drawn person" in " ".join(problems({**spec, "tone": "gentle"}, "clip", root))
    first = spec["graphics"]["beat0"]
    spec["graphics"] = {k: {**first, "pose": f"p{20 + i}_other"} for i, k in enumerate(spec["graphics"])}
    for g in spec["graphics"].values():
        (root / spec["id"] / make_clip.character_file(g)).write_bytes(b"RIFF")
    assert problems(spec, "clip", root) == []   # no maximum


def test_a_person_never_stands_in_the_same_pose_on_two_lines(tmp_path):
    spec, root = _drawn(tmp_path)
    first = spec["graphics"]["beat0"]
    spec["graphics"]["beat1"] = {**first}
    assert "already stands in p29_phone_typing on beat0" in " ".join(problems(spec, "clip", root))
    spec["graphics"]["beat1"]["pose"] = "p30_phone_show_screen"
    (root / spec["id"] / make_clip.character_file(spec["graphics"]["beat1"])).write_bytes(b"RIFF")
    assert problems(spec, "clip", root) == []


def test_a_gemini_drawing_never_stands_in_for_a_news_picture():
    assert make_clip.stills({"images": [{"kind": "gemini", "file": f"img/{i}.png", "on": f"beat{i}"} for i in range(5)]}) == []


def test_characters_copies_only_the_poses_a_clip_names(tmp_path):
    (tmp_path / "lib" / "Sam_Altman").mkdir(parents=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=red:s=200x300,format=rgba,pad=1080:1920:400:1000:color=black@0",
                    "-frames:v", "1", str(tmp_path / "lib" / "Sam_Altman" / "p01_neutral_idle.png")], check=True)
    g = {"type": "character", "person": "Sam Altman", "pose": "p01_neutral_idle", "label": "x"}
    for clip, pose in (("c", "p01_neutral_idle"), ("d", "p99_none")):
        (tmp_path / f"{clip}.json").write_text(json.dumps({"id": clip, "graphics": {"beat0": {**g, "pose": pose}, "beat1": {"type": "stamp"}}}))
    made = make_clip.add_characters("c", specs=tmp_path, out=tmp_path / "out", library=tmp_path / "lib")
    assert made == [tmp_path / "out" / "c" / make_clip.character_file(g)]
    size = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(made[0])],
                          capture_output=True, text=True, check=True).stdout.strip()
    assert size == "540,150"   # half size, full width, the empty rows gone
    with pytest.raises(SystemExit, match="not in the library"):
        make_clip.add_characters("d", specs=tmp_path, out=tmp_path / "out", library=tmp_path / "lib")


def test_a_social_post_needs_the_owners_exception(tmp_path):
    (tmp_path / "c.json").write_text(json.dumps({"id": "c", "images": []}), encoding="utf-8")
    with pytest.raises(SystemExit, match="media_exception"):
        make_clip.add_x("c", "https://x.com/a/status/1", 1, None, None, "a picture", tmp_path, tmp_path, lookup=None)


def test_a_background_fact_backs_a_figure_and_its_page_reaches_the_first_comment(tmp_path):
    from make_clip import first_comment
    spec, root = copy.deepcopy(GOOD), setup(tmp_path)
    spec["say_en"] = {"beat1": "Wait 14 days first"}
    assert "not a figure from the story" in " ".join(problems(spec, "clip", root))
    spec["story"]["facts"] = [{"text": "ทดลองกฎรอ 14 วัน", "url": "https://example.com/report"}]
    assert "not a figure" not in " ".join(problems(spec, "clip", root))
    assert "- https://example.com/report" in first_comment(spec)
    spec["story"]["facts"][0]["url"] = ""
    assert "fact 1: needs text and the https page" in " ".join(problems(spec, "clip", root))


def test_a_clip_shorter_than_45_or_longer_than_70_seconds_is_refused():
    short = {"hook": 3, "cards": 9, "story": 25, "close": 7.9}
    with pytest.raises(SystemExit, match="the least is 45 s"):
        make_clip.require_length("clip", short)
    make_clip.require_length("clip", {**short, "close": 8})
    with pytest.raises(SystemExit, match="the most is 70 s"):
        make_clip.require_length("clip", {**short, "story": 50.2})


def test_check_refuses_a_rendered_clip_over_70_seconds(tmp_path):
    root = setup(tmp_path)
    video = root / GOOD["id"] / "clip.mp4"
    for seconds, ok in ((69, True), (71, False)):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=black:s=16x16:r=1:d={seconds}",
                        str(video)], check=True)
        found = " ".join(problems(GOOD, "clip", root))
        assert ("clip.mp4 runs 71.0 s, the most is 70 s" not in found) == ok, found
    assert problems(GOOD, "clip", root, rendered=False) == []   # render and fit make a new clip.mp4


def test_fit_warns_above_the_67_second_target():
    assert make_clip.fit_warning("c", {"_total_seconds": 67.0}) is None
    assert "over the 67 s target" in make_clip.fit_warning("c", {"_total_seconds": 67.1})


def test_a_clip_before_the_current_rules_is_only_loaded_and_never_rendered(tmp_path, capsys):
    old = tmp_path / "2026-12-17-1.json"
    old.write_text(json.dumps({"id": "2026-12-17-1", "question": {"text": "old"}}), encoding="utf-8")
    assert make_clip.main(["check", str(old)]) == 0
    assert "1 published clip(s) before " + make_clip.CURRENT_FROM + " are frozen" in capsys.readouterr().out
    for command in ("render", "english", "mandarin", "fit"):
        with pytest.raises(SystemExit, match="frozen"):
            make_clip.main([command, str(old)])
    old.write_text("{not json", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        make_clip.main(["check", str(old)])


def test_only_the_subtitles_put_words_on_screen():
    """Owner, 2026-12-28: fewer letters; a motion graphic stays, with the short labels it can't be read without."""
    wrong = lambda **parts: " ".join(make_clip.wordless_problems(parts, "clip"))  # noqa: E731
    assert wrong(graphics={"beat0": {"type": "ai", "who": "Claude", "pose": "hello"}, "beat1": {"type": "solo", "prop": "vault"}},
                 scenes={"beat2": "stage", "beat3": {"name": "desk"}}, effects={"beat2": "spark"}) == ""
    assert wrong(graphics={"beat0": {"type": "bars", **KIT["bars"]}, "beat1": {"type": "path", **KIT["path"]}}) == ""
    assert "claim is made of sentences" in wrong(graphics={"beat0": {"type": "claim", **KIT["claim"]}})
    assert "prop is made of sentences" in wrong(graphics={"beat0": {"type": "prop", **KIT["prop"]}})
    assert "have Thai" in wrong(graphics={"beat0": {"type": "path", "stops": [{"icon": "gavel", "label": "ศาล"}]}})
    assert "too long for 4 nodes" in wrong(graphics={"beat0": {"type": "flow", "nodes": [{"label": "Semiconductor plant"}] * 4}})
    assert "label would put words" in wrong(graphics={"beat0": {"type": "ai", **KIT["ai"]}})
    assert "label would put words" in wrong(graphics={"beat0": {"type": "versus", **KIT["versus"]}})
    assert "scenes beat0: text" in wrong(scenes={"beat0": {"name": "stage", "text": "Opus"}})
    assert "effects beat0: text" in wrong(effects={"beat0": {"name": "note", "text": "Hi"}})
    page = (CODE / "pipeline" / "clip.html").read_text(encoding="utf-8")
    assert not any(f"D.{field}" in page for field in ("title", "hook", "cards", "beats", "topics", "takeaway", "caption_th"))


def test_every_line_has_a_picture_of_its_own():
    assert make_clip.picture_problems(GOOD, "clip") == []
    bare = {**GOOD, "images": [im for im in GOOD["images"] if im.get("on") not in ("beat1", "card2")]}
    assert ["beat1 has" in p or "card2 has" in p for p in make_clip.picture_problems(bare, "clip")] == [True, True]
    assert len(make_clip.picture_problems({**bare, "scenes": {"beat1": "soc"}}, "clip")) == 1


def test_a_beat_may_go_without_a_graphic_the_close_may_not_and_a_recap_line_takes_none():
    flow = GOOD["graphics"]["close"]
    assert make_clip.picture_problems({**GOOD, "graphics": {"close": flow}}, "clip") == []
    assert "the close has no motion graphic" in " ".join(make_clip.picture_problems({**GOOD, "graphics": {"beat0": flow}}, "clip"))
    assert "card1 is a recap line" in " ".join(make_clip.picture_problems({**GOOD, "graphics": {"close": flow, "card1": flow}}, "clip"))
    assert make_clip.picture_problems({**GOOD, "graphics": {"close": flow, "card1": {"type": "ai", **KIT["ai"]}}}, "clip") == []


def test_a_landscape_picture_keeps_its_own_shape(tmp_path):
    for name, size in (("wide", "64x48"), ("tall", "48x64")):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=red:s={size}", "-frames:v", "1", str(tmp_path / f"{name}.png")], check=True)
    assert make_clip.landscape(tmp_path / "wide.png") == 1.3333 and make_clip.landscape(tmp_path / "tall.png") == 0


def test_a_rendered_clip_needs_a_cover_drawn_for_it_that_names_the_story(tmp_path):
    root = setup(tmp_path)
    folder = root / GOOD["id"]
    spec = {**GOOD, "images": GOOD["images"] + [{"file": "img/gemini-9.png", "kind": "gemini", "on": "cover"}]}
    cover = lambda html: (folder / "cover.html").write_text(html, encoding="utf-8") and " ".join(make_clip.cover_problems(spec, "clip", root))  # noqa: E731
    assert "no cover yet" in cover("<p>")
    (folder / "cover.jpg").write_bytes(b"jpg")
    assert cover('<style>b{color:red}</style><!-- the robot starts work --><img src="img/gemini-9.png"><b>หุ่นยนต์เริ่มงาน</b>') == ""
    assert "names the story in Thai" in cover('<img src="img/gemini-9.png">') and "names the story in Thai" in cover("<h1>Robots start work today</h1>")
    assert "no picture drawn for it" in cover('<img src="img/1-1.png"><b>หุ่นยนต์เริ่มงาน</b>')
    assert "nothing credits it" in cover('<div style="background:url(img/other.jpg)">')


def test_the_cover_is_a_tall_picture_with_the_logo_in_its_top_left_corner(tmp_path):
    (tmp_path / "cover.html").write_text("<style>*{margin:0}img{display:none}body{background:#00f}</style>", encoding="utf-8")
    make_clip.shoot_cover(tmp_path)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(tmp_path / "cover.jpg"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    assert len(raw) == 1080 * 1920 * 3
    lime = sum(raw[p] > 170 and raw[p + 1] > 220 and raw[p + 2] < 110 for y in range(0, 120, 4) for p in range(y * 3240, y * 3240 + 1500, 12))
    assert lime > 50 and raw[-1] > 200   # the logo's lime mark, whatever the cover's own styles say, and the art under it
    (tmp_path / "cover.html").write_text('<img src="img/gone.jpg">', encoding="utf-8")
    with pytest.raises(SystemExit, match="could not load"):
        make_clip.shoot_cover(tmp_path)


def test_outliers_compare_a_video_with_its_own_channel():
    videos = [{"title": str(v), "view_count": v} for v in (100, 100, 100, 120, 500)]
    assert [(x, v["title"]) for x, v in make_clip.outliers(videos, 2)] == [(5.0, "500")]
    assert make_clip.outliers(videos[-3:], 2) == []   # too few videos for a median


def test_each_sound_effect_lands_on_its_moment_and_exists():
    spec = copy.deepcopy(GOOD)
    spec["say"] = {"beat2": "แต่ยังไม่จบ"}
    spec["graphics"] = {"beat0": {"type": "character"}, "beat3": {"type": "solo", "prop": "gavel"}}
    spec["graphics"]["beat0"].update(person="Sam Altman", pose="p01_neutral_idle")
    t = make_clip.timing(spec)
    starts, got = make_clip.voice_starts(spec, t), make_clip.sound_effects(spec, t)
    assert got[0] == ("whoosh-fast-soft", round(starts["beat0"] + 0.1, 3)) and got[1] == ("pop-small-in", round(starts["beat0"] + 0.2, 3))
    assert ("impact-medium-soft", starts["beat2"]) in got and ("whoosh-fast-soft", round(starts["beat2"] + 0.1, 3)) not in got   # the turn
    assert ("impact-light-firm", round(starts["beat3"] + 0.75, 3)) in got
    assert ("tone-step-3", starts["card2"]) in got
    assert all(0 <= s < make_clip.scene_seconds(t) for _, s in got)


def test_the_clip_opens_on_its_cover_alone():
    """Owner, 2026-12-28: the cover is the first screen while the hook is said."""
    flow = GOOD["graphics"]["beat0"]
    assert make_clip.picture_problems(GOOD, "clip") == []
    for more in ({"graphics": {**GOOD["graphics"], "hook": flow}}, {"scenes": {"hook": "stage"}}, {"effects": {"hook": "spark"}},
                 {"images": [*GOOD["images"], {**GOOD["images"][0], "on": "hook"}]}):
        assert ["opens on its cover alone" in p for p in make_clip.picture_problems({**GOOD, **more}, "clip")] == [True]


def test_a_graphic_in_the_close_follows_the_voice_and_sounds():
    steps = {"type": "stages", "stages": [{"label": "Now", "state": "now"}, {"label": "Next", "state": "next"}], "cues": ["ภาพ", "ไทย"]}
    spec = {**_voiced(), "graphics": {"beat0": steps, "close": steps}}
    t = make_clip.timing(spec)
    starts, got = make_clip.voice_starts(spec, t), make_clip.sound_effects(spec, t)
    for slot in ("beat0", "close"):
        times = make_clip.cued_graphics(spec, t)[slot]["times"]
        assert len(times) == 2 and all(("pop-small-in", round(starts[slot] + s, 3)) in got for s in times)


def test_every_sound_the_code_names_is_in_the_folder():
    import re
    sounds = json.loads((make_clip.SFX / "sounds.json").read_text(encoding="utf-8"))
    assert {p.stem for p in make_clip.SFX.glob("*.wav")} == set(sounds)
    code = Path(make_clip.__file__).read_text(encoding="utf-8")
    body = code[code.index("def sound_effects"):code.index("def mix_audio")]
    body += (CODE / "pipeline" / "motion_kit.py").read_text(encoding="utf-8")
    named = set(re.findall(r'"((?:whoosh|pop|impact|writing|data|keyboard|click|props|mechanical|appear|digital|celebration|notification|foley)-[a-z-]+)"', body))
    unused = {"pop-medium-in", "keyboard-typing-steady-medium", "writing-pen-tick"}   # a closing question, a typed request, a ticked list: gone from the screen
    assert named | {"tone-step-1", "tone-step-2", "tone-step-3"} == set(sounds) - unused


def test_a_gentle_clip_and_one_with_sfx_off_have_no_sound_effects():
    for change in ({"tone": "gentle"}, {"sfx": False}):
        spec = {**copy.deepcopy(GOOD), **change}
        assert make_clip.sound_effects(spec, make_clip.timing(spec)) == []


def test_mix_audio_puts_the_effect_on_its_second(tmp_path):
    silent, out = tmp_path / "silent.mp4", tmp_path / "clip.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=black:s=64x64:r=24:d=3",
                    str(silent)], check=True)
    make_clip.mix_audio(silent, [], [("impact-medium-soft", 1.5)], 3, out)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(out), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    import array
    wave = array.array("h", raw)
    peak = max(range(len(wave)), key=lambda i: abs(wave[i])) / 8000
    assert abs(peak - 1.5) < 0.05


def _english(spec):
    return {k: "One short line." for k in make_clip.slot_keys(spec)}


def test_a_voiced_clip_needs_an_english_and_a_mandarin_line_for_every_slot(tmp_path):
    root = setup(tmp_path)
    good = _voiced()
    assert problems(good, "clip", root) == []
    for key in ("say_en", "say_zh"):
        bad = copy.deepcopy(good)
        del bad[key]["beat1"]
        assert f"{key} needs" in " ".join(problems(bad, "clip", root))
    assert "say_en hook has Thai" in " ".join(problems({**good, "say_en": {**good["say_en"], "hook": "แก้ภาพ"}}, "clip", root))
    zh = good["say_zh"]
    assert "has no Chinese" in " ".join(problems({**good, "say_zh": {**zh, "hook": "one line"}}, "clip", root))
    assert "say_zh hook has Thai" in " ".join(problems({**good, "say_zh": {**zh, "hook": "这是แก้"}}, "clip", root))


def test_the_english_track_is_as_long_as_the_clip_and_a_long_line_stays_in_its_slot(tmp_path, capsys):
    spec = {**copy.deepcopy(GOOD), "tone": "gentle"}
    spec["say_en"] = {**_english(spec), "beat1": "A long line."}
    t = make_clip.timing(spec)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    f"color=black:s=64x64:r=24:d={make_clip.scene_seconds(t)}", str(tmp_path / "clip.mp4")], check=True)

    def tts(text, dest):
        d = 20 if "long" in text else 1
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=d={d}", str(dest)], check=True)
    track = make_clip.english_track(spec, tmp_path, t, tts)
    assert abs(make_clip.seconds_of(track) - make_clip.seconds_of(tmp_path / "clip.mp4")) < 0.1
    assert "beat1 is read at" in capsys.readouterr().err
    with pytest.raises(SystemExit, match="render it again"):
        make_clip.english_track(spec, tmp_path, {**t, "close": t["close"] + 2}, tts)


def test_a_clip_has_a_thai_voice_and_caption_and_an_english_outline(tmp_path):
    spec = _voiced()
    root = setup(tmp_path)
    assert problems(spec, "clip", root) == []
    text = make_clip.caption(spec)
    assert text.startswith("AI แต่งภาพแบบมี เลเยอร์ มาแล้ว") and "Google launches" not in text and "Made with AI" in text

    for change, message in (({"beats": ["AI มาแล้ว"] * 4}, "beats has Thai"), ({"title": ""}, "title: empty"),
                            ({"caption_th": None}, "caption_th hook: empty"),
                            ({"caption_th": {**spec["caption_th"], "hook": "English"}}, "caption_th hook must be Thai"),
                            ({"say": {k: v for k, v in spec["say"].items() if k != "beat1"}}, "say beat1 needs a Thai line"),
                            ({"say": {**spec["say"], "beat1": "ใช้ Zzyzx ได้"}}, "add them to pipeline/say_th.json"),
                            ({"title": "Thai election news"}, "kept off the site")):
        assert message in " ".join(problems({**spec, **change}, "clip", root)), message


def test_the_turn_follows_the_thai_voice():
    spec = _voiced()
    assert [make_clip.is_turn(spec, i) for i in range(4)] == [False, False, True, False]
    t = make_clip.timing(spec)
    assert ("impact-medium-soft", make_clip.voice_starts(spec, t)["beat2"]) in make_clip.sound_effects(spec, t)


def test_the_mandarin_track_is_its_own_file_as_long_as_the_clip(tmp_path):
    spec = {**copy.deepcopy(GOOD), "tone": "gentle"}
    spec["say_zh"] = {k: "这是一句话。" for k in make_clip.slot_keys(spec)}
    t = make_clip.timing(spec)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    f"color=black:s=64x64:r=24:d={make_clip.scene_seconds(t)}", str(tmp_path / "clip.mp4")], check=True)

    def tts(text, dest):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=d=1", str(dest)], check=True)
    track = make_clip.mandarin_track(spec, tmp_path, t, tts)
    assert track.name == "mandarin.mp3"
    assert abs(make_clip.seconds_of(track) - make_clip.seconds_of(tmp_path / "clip.mp4")) < 0.1


def test_new_clips_have_the_voice_lu_feng_and_older_ones_keep_andrew():
    spec = {**_voiced(), "id": make_clip.LU_FENG_FROM + "-1"}
    says = lambda s: " ".join(make_clip.problems(s, "clip"))  # noqa: E731
    assert "have the voice lufeng" in says(spec) and "voice lufeng" not in says({**spec, "voice": "lufeng"}) and "voice lufeng" not in says(_voiced())
    assert "voice must be" in says({**spec, "voice": "x"}) and "one mood each" in says({**spec, "voice": "lufeng", "feel": {"beat0": "bored"}})


def test_the_new_voice_keeps_names_and_spells_figures():
    import reading
    assert reading.out_loud("ทีม JFrog พบกว่า 40 แห่ง เมื่อ 23 ธันวาคม") == "ทีม JFrog พบกว่าสี่สิบแห่ง เมื่อยี่สิบสามธันวาคม"
    assert reading.out_loud("GPT-5 ลด 9.6% จาก 1,200") == "GPT-5 ลดเก้าจุดหกเปอร์เซ็นต์ จากหนึ่งพันสองร้อย"
    assert make_clip.cue_spots(reading.out_loud("พบกว่า 40 แห่งบน Hugging Face"), ["40", "Hugging Face"])[1] is not None


def test_a_line_not_read_yet_stops_the_render_and_never_falls_back(tmp_path):
    spec = {**_voiced(), "voice": "lufeng"}
    with pytest.raises(SystemExit, match="not read yet: hook"):
        make_clip.speak(spec, tmp_path, lambda *a: pytest.fail("Andrew must not read it"))
    assert make_clip.script_lines(spec)[0][0] == "hook" and make_clip.script_lines(spec)[-1][0] == "close"
    import reading
    assert reading.sheet(make_clip.script_lines(spec, ["beat2"]), make_clip.feels(spec)) == "[serious] แต่ต้องดูให้ดี"


def test_the_voice_is_given_the_names_it_misreads_in_thai():
    """Owner, 2026-12-27. The spoken line itself stays English, so subtitles, cues and voice files do not change."""
    import reading
    line = "Anthropic เจ้าของ Claude! ไม่ใช่ ClaudeBot หรือ GitHub"
    assert reading.sheet([("hook", line)], {"hook": "excited"}) == "[excited] แอนโทรปิก เจ้าของ คล็อด! ไม่ใช่ ClaudeBot หรือ GitHub"
    assert reading.out_loud(line) == line


def test_a_reading_is_cut_at_its_pauses_and_every_word_gets_its_second():
    import reading
    lines = [("hook", "พบ กว่าสี่สิบแห่ง"), ("close", "ยังไม่ยืนยัน")]
    heard = [[0.0, 0.4, "พบ"], [0.5, 1.0, "กว่า"], [1.0, 1.6, " 40"], [1.6, 2.0, "แห่ง"], [3.0, 3.5, "ยัง"], [3.5, 4.5, "ไม่ยืนยัน"]]
    one, two = reading.places(lines, heard, [(0.4, 0.5), (2.1, 3.0)], 4.6)
    assert (one["to"], two["from"], one["heard"]) == (2.18, 2.95, 1.0)
    assert "".join(w for _, w in one["words"]) == lines[0][1] and one["words"][1][0] == 0.5 and two["words"][0][0] == 0.05
    with pytest.raises(SystemExit, match="no pause found"):
        reading.places(lines, heard, [(0.4, 0.5)], 4.6)


def test_nothing_in_the_pipeline_can_call_the_qwen_plan():
    """The plan bans calls from scripts, and the key could be lost."""
    code = "".join(p.read_text(encoding="utf-8") for p in (CODE / "pipeline").glob("*.py")).lower()
    assert not any(word in code for word in ("qwencloud", "token_plan", "dashscope", "sk-sp-"))


def test_the_extra_tracks_are_andrew():
    assert make_clip.VOICE["voice"] == make_clip.EN_VOICE == "en-US-AndrewMultilingualNeural"


def test_the_close_reads_its_own_line_and_the_caption_asks_nothing():
    assert dict(make_clip.voice_lines({**GOOD, "say": {"close": "ดูให้ดีก่อนเชื่อ"}}))["close"] == "ดูให้ดีก่อนเชื่อ"
    assert "A)" not in make_clip.caption(GOOD) and "คอมเมนต์มาคุยกัน" not in make_clip.caption(GOOD)


def test_the_thai_voice_says_figures_and_names_in_thai():
    import thai_accent
    assert thai_accent.accent("422 พันล้าน") == "สี่ร้อยยี่สิบสอง พันล้าน"
    assert thai_accent.accent("Mistral Flash 5") == "มิสทรัล แฟลช ห้า"
    assert thai_accent.accent("ลด 9.6%") == "ลด เก้าจุดหกเปอร์เซ็นต์"
    assert thai_accent.unknown("ใช้ Zzyzx ได้") == ["Zzyzx"]


def test_a_story_already_clipped_is_refused_and_left_out_of_stories(tmp_path, monkeypatch):
    specs = tmp_path / "specs"
    specs.mkdir()
    old = {"id": "2026-12-18-1", "story": {"url": "https://www.example.com/news/a-story/?utm=x",
                                            "title_en": "A Story", "pages": ["https://other.org/b"]}}
    (specs / "2026-12-18-1.json").write_text(json.dumps(old), encoding="utf-8")
    monkeypatch.setattr(make_clip, "SPECS", specs)

    again = {"id": "2026-12-21-1", "story": {"url": "http://example.com/news/a-story", "title_en": "New words"}}
    assert make_clip.repeated(again) == "2026-12-18-1"
    assert make_clip.repeated({"id": "2026-12-21-1", "story": {"url": "https://new.org/x", "title_en": "a  story"}}) == "2026-12-18-1"
    assert make_clip.repeated({"id": "2026-12-21-1", "story": {"url": "https://new.org/x", "title_en": "Fresh"}}) == ""
    assert make_clip.repeated(old) == ""   # a clip never repeats itself

    articles = {"generated": "x", "articles": [
        {"title": "A Story", "source": "S", "url": "https://elsewhere.net/1", "coverage": 3},
        {"title": "Covered once", "source": "S", "url": "https://other.org/b", "coverage": 2},
        {"title": "Fresh", "source": "S", "url": "https://new.org/x", "coverage": 1},
    ]}
    monkeypatch.setattr(make_clip, "fetch_json", lambda url: articles)
    assert [a["title"] for a in make_clip.stories()] == ["Fresh"]
    with pytest.raises(SystemExit, match="already clipped in 2026-12-18-1"):
        make_clip.draft("https://other.org/b", [])


def test_a_spec_can_set_its_own_speed_and_the_rest_keep_the_default():
    assert make_clip.speed_of({}) == make_clip.VOICE_SPEED
    assert make_clip.speed_of({"speed": 1.5}) == 1.5


COMMANDS = {"stories", "draft", "check", "render", "english", "mandarin", "fit", "prompts", "cover", "characters", "outliers", "script", "voice",
            "add-image", "add-video", "add-infographic", "add-youtube", "add-x", "commons"}


def test_help_lists_every_command(capsys):
    with pytest.raises(SystemExit) as stop:
        make_clip.main(["--help"])
    assert stop.value.code == 0
    shown = capsys.readouterr().out
    assert {c for c in COMMANDS if re.search(rf"^    {c}\b", shown, re.M)} == COMMANDS


@pytest.mark.parametrize("argv", [["prompts"], ["draft"], ["english"], ["add-image", "c1", "a.png"], ["no-such-command"], []])
def test_a_command_without_what_it_needs_says_so(argv, capsys):
    with pytest.raises(SystemExit) as stop:
        make_clip.main(argv)
    assert stop.value.code == 2 and "usage:" in capsys.readouterr().err
