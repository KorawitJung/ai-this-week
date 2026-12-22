"""Uploading to YouTube: only merged clips, public by default, never twice. No network."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))

import upload_youtube as yt  # noqa: E402

SPEC = {"id": "2026-12-18-1", "hook": "AI gets better", "caption_th": {"hook": "AI *เก่งขึ้น*"}}
CAPTION = "หัวเรื่อง\n\nที่มาอยู่ในคอมเมนต์แรก\n\n#ข่าวAI #AI\n"


def test_the_description_has_only_licence_credits_and_the_default_is_public():
    m = yt.metadata(SPEC, CAPTION, "ที่มา\n- https://news.example/n\n- https://a.example/z (Bo, CC0)\n"
                                   "- https://a.example/x (<b>Ann</b>, CC BY-SA 4.0)\n")
    d = m["snippet"]["description"]
    assert m["snippet"]["title"] == "AI เก่งขึ้น"
    assert "https://a.example/x" in d and "คอมเมนต์แรก" not in d and "<" not in d and ">" not in d
    assert "news.example" not in d and "a.example/z" not in d and "ที่มา" not in d
    assert "เครดิต" not in yt.metadata(SPEC, CAPTION, "ที่มา\n- https://news.example/n\n")["snippet"]["description"]
    assert m["snippet"]["tags"] == ["ข่าวAI", "AI"]
    assert m["status"] == {"privacyStatus": "public", "selfDeclaredMadeForKids": False}


def test_the_title_stays_thai_when_the_screen_is_english():
    assert yt.metadata(SPEC, CAPTION, "")["snippet"]["title"] == "AI เก่งขึ้น"


def test_a_manual_upload_is_public_unless_the_owner_names_another_setting(monkeypatch):
    got = []
    monkeypatch.setattr(yt, "load_dotenv", lambda: None)
    monkeypatch.setattr(yt, "upload", lambda clip_id, privacy, dry_run: got.append(privacy))
    yt.main(["upload", "c1"])
    yt.main(["upload", "c1", "--privacy", "private"])
    assert got == ["public", "private"]


def test_too_long_a_description_is_refused():
    with pytest.raises(SystemExit, match="5000"):
        yt.metadata(SPEC, "x" * 5001, "")


@pytest.mark.parametrize("shape", [(1920, 1080, 50), (1080, 1920, 181)])
def test_what_would_not_be_a_short_is_refused(shape):
    with pytest.raises(SystemExit, match="not a Short"):
        yt.require_short("c1", *shape)


def test_only_the_version_merged_to_main_goes_up(tmp_path):
    origin, repo = tmp_path / "origin.git", tmp_path / "repo"
    git = lambda *a: subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *a],   # noqa: E731
                                    check=True, capture_output=True)
    subprocess.run(["git", "init", "-q", "--bare", str(origin)], check=True)
    subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    git("remote", "add", "origin", str(origin))
    git("commit", "--allow-empty", "-m", "start")
    git("push", "-q", "origin", "main")
    (repo / "content/clips").mkdir(parents=True)
    (repo / "clips/c1").mkdir(parents=True)
    for f in ("content/clips/c1.json", "clips/c1/clip.mp4", "clips/c1/caption.txt", "clips/c1/comment.txt"):
        (repo / f).write_text("x")
    with pytest.raises(SystemExit, match="merge"):   # never committed
        yt.require_merged("c1", repo)
    git("add", ".")
    git("commit", "-m", "clip")
    with pytest.raises(SystemExit, match="merge"):   # committed, not on main
        yt.require_merged("c1", repo)
    git("push", "-q", "origin", "main")
    yt.require_merged("c1", repo)
    (repo / "clips/c1/clip.mp4").write_text("rendered again")
    with pytest.raises(SystemExit, match="merge"):
        yt.require_merged("c1", repo)


class FakeYouTube:
    """Takes 4 bytes, drops the connection, then answers the status question."""

    def __init__(self, lost_reply: bool):
        self.got, self.sessions, self.dropped, self.lost_reply = b"", 0, False, lost_reply

    def __call__(self, url, method, headers, data=b""):
        if method == "POST":
            self.sessions += 1
            return 200, {"Location": "https://session"}, b""
        if data:
            start = int(headers["Content-Range"].split()[1].split("-")[0])
            assert start == len(self.got)
            if not self.dropped:
                self.dropped = True
                self.got += data if self.lost_reply else data[:4]
                raise ConnectionResetError
            self.got += data
        if len(self.got) == 10:
            return 201, {}, json.dumps({"id": "vid"}).encode()
        return 308, {"Range": f"bytes=0-{len(self.got) - 1}"}, b""


@pytest.mark.parametrize("lost_reply", [False, True])
def test_a_dropped_connection_resumes_and_never_uploads_twice(lost_reply):
    fake = FakeYouTube(lost_reply)
    assert yt.send_video({}, b"0123456789", "t", fake, lambda s: None) == {"id": "vid"}
    assert fake.got == b"0123456789" and fake.sessions == 1


def test_login_keeps_the_other_keys_in_env(tmp_path):
    f = tmp_path / ".env"
    f.write_text("OTHER=1\nYOUTUBE_REFRESH_TOKEN=old\n", encoding="utf-8")
    yt.save_env("YOUTUBE_REFRESH_TOKEN", "new", f)
    assert f.read_text(encoding="utf-8") == "OTHER=1\nYOUTUBE_REFRESH_TOKEN=new\n"


@pytest.fixture
def uploaded(tmp_path, monkeypatch):
    """Two uploaded clips; c2 already has its cover."""
    for c, extra in (("c1", {}), ("c2", {"thumbnail": True})):
        (tmp_path / c).mkdir()
        (tmp_path / c / "cover.jpg").write_bytes(b"jpg")
        (tmp_path / c / "youtube.json").write_text(json.dumps({"url": "u", "video_id": f"v-{c}", **extra}))
    monkeypatch.setattr(yt, "OUT", tmp_path)
    monkeypatch.setattr(yt, "require_merged", lambda *a, **k: None)
    monkeypatch.setattr(yt, "env", lambda k: "x")
    monkeypatch.setattr(yt, "token_call", lambda **k: {"access_token": "t"})
    return tmp_path


def test_a_cover_goes_up_once_and_an_early_pass_is_repeated(uploaded):
    sent = []

    def send(url, method, headers, data=b""):
        sent.append((url.split("videoId=")[1], method, headers["Content-Type"], data))
        return 200, {}, b"{}"

    run = lambda final: yt.set_thumbnails(["c1", "c2", "never-uploaded"], uploaded, final, send)   # noqa: E731
    assert run(False) == run(True) == run(True) == []
    assert sent == [("v-c1", "POST", "image/jpeg", b"jpg")] * 2
    assert json.loads((uploaded / "c1/youtube.json").read_text()) == {"url": "u", "video_id": "v-c1", "thumbnail": True}


@pytest.mark.parametrize("reply", [(403, {}, b"no"), (500, {}, b"no"), OSError("down")])
def test_a_refused_cover_is_reported_and_never_stops_the_queue(uploaded, reply):
    def send(*a):
        if isinstance(reply, OSError):
            raise reply
        return reply

    problems = yt.set_thumbnails(["c1"], uploaded, True, send)
    assert len(problems) == 1 and problems[0].startswith("c1: cover not set")
    assert "thumbnail" not in json.loads((uploaded / "c1/youtube.json").read_text())
