"""Posting to Instagram: only merged clips, never twice, sources as comments. No network."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))

import post_instagram as ig  # noqa: E402

CAPTION = "AI เก่งขึ้น\n\nที่มาอยู่ในคอมเมนต์แรก\n\n#ข่าวAI #AI\n"


class FakeInstagram:
    accounts = [{"id": "other", "username": "someone"}, {"id": "acct", "username": ig.USERNAME}]

    def __init__(self, posts=(), fail=(), states=("IN_PROGRESS", "FINISHED")):
        self.posts, self.fail, self.states, self.calls = list(posts), set(fail), list(states), []

    def __call__(self, method, path, **fields):
        self.calls.append((method, path, fields))
        name = path.rsplit("/", 1)[-1]
        if name in self.fail:
            raise SystemExit(f"Instagram refused {path}")
        if path == "me/assigned_instagram_accounts":
            return {"data": self.accounts}
        if (method, name) == ("GET", "media"):
            return {"data": self.posts}
        if (method, name) == ("POST", "media"):
            return {"id": "box"}
        if path == "box":
            return {"status_code": self.states.pop(0) if len(self.states) > 1 else self.states[0]}
        if name == "media_publish":
            self.posts.insert(0, {"id": "m1", "caption": CAPTION, "permalink": "https://ig/m1"})
            return {"id": "m1"}
        if path == "m1":
            return {"permalink": "https://ig/m1"}
        return {"id": "c"}

    def count(self, name):
        return sum(m == "POST" and p.endswith(name) for m, p, _ in self.calls)


@pytest.fixture
def clip(tmp_path, monkeypatch):
    specs, out = tmp_path / "specs", tmp_path / "clips"
    (out / "c1").mkdir(parents=True)
    specs.mkdir()
    (specs / "c1.json").write_text(json.dumps({"id": "c1", "images": [], "voice": {}}), encoding="utf-8")
    (out / "c1/clip.mp4").write_bytes(b"x")
    (out / "c1/caption.txt").write_text(CAPTION, encoding="utf-8")
    (out / "c1/comment.txt").write_text("ที่มา\n- https://a.example/x\n", encoding="utf-8")
    monkeypatch.setattr(ig, "SPECS", specs)
    monkeypatch.setattr(ig, "OUT", out)
    monkeypatch.setattr(ig, "require_merged", lambda i: None)
    monkeypatch.setattr(ig, "main_commit", lambda: "abc")
    monkeypatch.setattr(ig.time, "sleep", lambda s: None)
    return out / "c1/instagram.json"


def test_a_clip_is_posted_with_its_sources_and_not_twice(clip):
    api = FakeInstagram()
    ig.post("c1", api)
    ig.post("c1", api)
    assert api.count("media_publish") == 1 and api.count("comments") == 1
    sent = next(f for m, p, f in api.calls if (m, p) == ("POST", "acct/media"))
    assert sent["video_url"].endswith("/abc/clips/c1/clip.mp4") and sent["is_ai_generated"] == "true"
    assert sent["caption"] == "AI เก่งขึ้น\n\n#ข่าวAI #AI"     # no line about the sources (owner, 2026-12-14)
    assert json.loads(clip.read_text(encoding="utf-8"))["url"] == "https://ig/m1"


def test_an_unmerged_clip_is_refused(clip, monkeypatch):
    def refuse(i):
        raise SystemExit("merge first")
    monkeypatch.setattr(ig, "require_merged", refuse)
    api = FakeInstagram()
    with pytest.raises(SystemExit, match="merge"):
        ig.post("c1", api)
    assert not api.calls


def test_a_clip_the_owner_posted_by_hand_is_recorded_and_left_alone(clip):
    api = FakeInstagram([{"id": "old", "caption": "AI เก่งขึ้น\nแก้เอง", "permalink": "https://ig/old"}])
    ig.post("c1", api)
    assert api.count("media") == api.count("media_publish") == api.count("comments") == 0
    assert json.loads(clip.read_text(encoding="utf-8"))["url"] == "https://ig/old"


def test_a_failed_comment_is_retried_without_posting_again(clip):
    api = FakeInstagram(fail=["comments"])
    with pytest.raises(SystemExit):
        ig.post("c1", api)
    api.fail.clear()
    ig.post("c1", api)
    assert api.count("media_publish") == 1
    assert json.loads(clip.read_text(encoding="utf-8"))["comments_left"] == []


def test_a_lost_publish_reply_never_posts_again(clip):
    api = FakeInstagram(fail=["media_publish"])
    with pytest.raises(SystemExit):
        ig.post("c1", api)
    api.fail.clear()
    api.states = ["PUBLISHED"]          # it did arrive, but the account's list does not show it yet
    with pytest.raises(SystemExit, match="already"):
        ig.post("c1", api)
    assert api.count("media_publish") == 1
    api.posts = [{"id": "m1", "caption": CAPTION, "permalink": "https://ig/m1"}]
    ig.post("c1", api)                  # now it shows: record it and add the sources
    assert api.count("media_publish") == 1 and api.count("comments") == 1


def test_a_video_instagram_cannot_read_is_not_published(clip):
    api = FakeInstagram(states=["ERROR"])
    with pytest.raises(SystemExit, match="ERROR"):
        ig.post("c1", api)
    assert api.count("media_publish") == 0


def test_long_sources_are_split_between_lines():
    text = "\n".join(f"- https://a.example/{n}/" + "x" * 80 for n in range(40))
    parts = ig.split_comment(text)
    assert len(parts) > 1 and all(len(p) <= ig.COMMENT_LIMIT for p in parts)
    assert "\n".join(parts) == text


def test_a_caption_over_the_limit_is_refused():
    with pytest.raises(SystemExit, match="2200"):
        ig.check_caption("c1", "x" * 2201)


def test_an_error_never_prints_the_token():
    assert "SECRET" not in ig.hide("bad token SECRET in url", "SECRET")


def test_the_report_shows_hand_posted_clips_and_posts_nothing(clip, capsys):
    api = FakeInstagram([{"id": "a", "caption": CAPTION, "permalink": "https://ig/a"},
                         {"id": "b", "caption": "พาดหัวอื่น", "permalink": "https://ig/b"}])
    ig.report("acct", api)
    matched, other = capsys.readouterr().out.split("match no clip")
    assert "c1: https://ig/a" in matched and "https://ig/b" in other and "https://ig/a" not in other
    assert all(method == "GET" for method, _, _ in api.calls)


def test_a_token_for_another_account_posts_nothing(clip):
    api = FakeInstagram()
    api.accounts = [{"id": "other", "username": "someone"}]
    with pytest.raises(SystemExit, match="someone"):
        ig.post("c1", api)
    assert all(method == "GET" for method, _, _ in api.calls)


def test_the_owner_can_add_the_sources_by_hand(clip):
    api = FakeInstagram()
    ig.post("c1", api, sources=False)
    ig.post("c1", api)                  # a later run does not add them either
    assert api.count("media_publish") == 1 and api.count("comments") == 0


@pytest.mark.parametrize("method, asked", [("GET", 4), ("POST", 1)])
def test_only_a_read_is_tried_again_when_the_network_drops(monkeypatch, method, asked):
    seen = []

    def drop(req, timeout):
        seen.append(req.get_method())
        raise OSError("timed out")
    monkeypatch.setenv(ig.TOKEN, "SECRET")
    monkeypatch.setattr(ig.urllib.request, "urlopen", drop)
    monkeypatch.setattr(ig.time, "sleep", lambda s: None)
    with pytest.raises(SystemExit, match="no clear answer"):
        ig.call(method, "x")
    assert len(seen) == asked
