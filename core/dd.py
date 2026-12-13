#!/usr/bin/env python3
"""Ders Defteri core: one state file, one network call, no third-party deps.

The Rainmeter skin this repo started from kept its state in Rainmeter
variables and its notes in per-course .txt files. This core keeps the same
ideas in one JSON file that any frontend can read: the Omarchy shell plugin
today, a macOS or Windows app later. Anything that *changes* state goes
through this CLI so the rules live in one tested place.

    dd.py state                      print state (created on first run)
    dd.py sync                       fetch the Moodle calendar, merge it
    dd.py set moodleUrl <url>        settings: Moodle iCal URL
    dd.py set moodleKey <key>        settings: Moodle mobile service key
    dd.py set bob <true|false>       settings: notebook sways
    dd.py set theme <name>           settings: pembe|mavi|yesil|sari|lila
    dd.py set lang <tr|en>           settings: interface language
    dd.py item add --course ID --kind note|task --text T [--due MS]
    dd.py item text --course ID --item ID --text T
    dd.py item toggle --course ID --item ID
    dd.py item delete --course ID --item ID
    dd.py course add --name NAME [--code CODE]
    dd.py course remove --id ID    drop a course that is not yours
    dd.py md toggle --uid UID        mark a Moodle deadline done / not done

Every mutating command prints {"ok": true, ...} and rewrites the state file;
the frontend then re-reads it. Failures print {"ok": false, "error": ...}
and exit 1, so the last good state is never half-written.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import socket
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SCHEMA = 2
MAX_ICS_BYTES = 4 * 1024 * 1024
MAX_EVENTS = 400
MAX_ITEMS = 600
MAX_TEXT = 400
KEEP_PAST_MS = 30 * 86400 * 1000
ACTION_WINDOW_S = 7 * 86400
ACTION_KEEP_MS = 120 * 86400 * 1000

# Same names the Rainmeter skin offers, so one word means one palette or one
# interface language on every platform.
THEMES = ["pembe", "mavi", "yesil", "sari", "lila"]
LANGS = ["tr", "en"]

PALETTE = [
    "#e58fb1", "#c97b9b", "#f2a7c3", "#b9557f",
    "#eaa0b8", "#d4789c", "#f5b8cf", "#a8607e",
]

# A fresh notebook starts empty. Courses come from the Moodle calendar on the
# first sync, or from `course add` / "+ Ders ekle"; nothing is seeded with
# somebody else's timetable.
CODE_PREFIX = re.compile(r"^\d{4}/\d{4}-\d+\s*")
HIDDEN = re.compile(r"attendance|yoklama", re.I)
OPENS = re.compile(r"\s(opens|açılıyor|başlıyor|başlar)$", re.I)
SUFFIXES = [re.compile(r"\scloses$", re.I), re.compile(r"\sis due$", re.I), re.compile(r"\sdue$", re.I)]
# The dashboard timeline only lists work still to hand in, so a calendar event
# whose title carries one of these words is a real assignment.
ACT = re.compile(r"\s(closes|is due|due|kapanıyor|bitiyor|son teslim)$", re.I)
EVENT_ID = re.compile(r"^\s*(\d+)@")


# --------------------------------------------------------------- locations

def state_dir() -> Path:
    """Where this platform keeps a small app's state."""
    override = os.environ.get("DD_HOME")
    if override:
        return Path(override)
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "DersDefteri"
    if os.name == "nt":
        return Path(os.environ.get("APPDATA") or Path.home()) / "DersDefteri"
    base = os.environ.get("XDG_STATE_HOME") or str(Path.home() / ".local" / "state")
    return Path(base) / "omarchy" / "ders-defteri"


def state_path() -> Path:
    return state_dir() / "state.json"


# ------------------------------------------------------------------- state

def now_ms() -> int:
    return int(time.time() * 1000)


def new_id(seed: str = "") -> str:
    raw = f"{seed}{time.time_ns()}{os.getpid()}"
    return hashlib.sha1(raw.encode()).hexdigest()[:10]


def default_state() -> dict:
    return {
        "version": SCHEMA,
        "updatedAt": now_ms(),
        "settings": {
            "moodleUrl": "", "moodleKey": "", "bob": True, "scale": 1.0,
            "theme": "pembe", "lang": "tr",
        },
        "courses": [],
        "moodle": {
            "items": [], "done": {}, "syncedAt": 0, "error": "",
            # The optional key reads the dashboard timeline; `act` is the set
            # of event ids still waiting there, `seen` keeps the ids that once
            # were, so an id leaving `act` means "handed in".
            "act": None, "actFrom": 0, "actTo": 0, "seen": {}, "keyError": "",
        },
    }


def _clean_state(raw) -> dict:
    """Repair anything a hand edit or an older version could have broken."""
    if not isinstance(raw, dict):
        return default_state()
    state = raw
    if not isinstance(state.get("courses"), list):
        state["courses"] = []
    settings = state.get("settings")
    if not isinstance(settings, dict):
        settings = {}
    settings.setdefault("moodleUrl", "")
    settings.setdefault("moodleKey", "")
    settings.setdefault("bob", True)
    settings.setdefault("scale", 1.0)
    settings.setdefault("theme", "pembe")
    settings.setdefault("lang", "tr")
    if settings["theme"] not in THEMES:
        settings["theme"] = "pembe"
    if settings["lang"] not in LANGS:
        settings["lang"] = "tr"
    settings["moodleKey"] = str(settings.get("moodleKey") or "").strip()
    state["settings"] = settings
    moodle = state.get("moodle")
    if not isinstance(moodle, dict):
        moodle = {}
    moodle.setdefault("items", [])
    moodle.setdefault("done", {})
    moodle.setdefault("syncedAt", 0)
    moodle.setdefault("error", "")
    moodle.setdefault("act", None)
    moodle.setdefault("actFrom", 0)
    moodle.setdefault("actTo", 0)
    moodle.setdefault("seen", {})
    moodle.setdefault("keyError", "")
    state["moodle"] = moodle
    state["version"] = SCHEMA
    return state


def load() -> dict:
    path = state_path()
    if not path.exists():
        state = default_state()
        save(state)
        return state
    try:
        return _clean_state(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        # A broken file must not cost her the notebook: keep it aside, start
        # from defaults, and let the next write land in the usual place.
        try:
            path.replace(path.with_suffix(".broken.json"))
        except OSError:
            pass
        state = default_state()
        save(state)
        return state


def save(state: dict) -> None:
    state["updatedAt"] = now_ms()
    path = state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".state-", suffix=".json")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as fh:
            json.dump(state, fh, ensure_ascii=False, indent=1)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def find_course(state: dict, course_id: str):
    for course in state.get("courses", []):
        if course.get("id") == course_id:
            return course
    return None


def all_items(course: dict):
    for topic in course.get("topics", []):
        for item in topic.get("items", []):
            yield topic, item


def add_item(course: dict, kind: str, text: str, due=None) -> dict:
    topics = course.setdefault("topics", [])
    if not topics:
        topics.append({"id": new_id("notlar"), "name": "Notlar", "items": []})
    total = sum(len(t.get("items", [])) for t in topics)
    if total >= MAX_ITEMS:
        raise ValueError("defter doldu: önce birkaç notu sil")
    item = {
        "id": new_id("item"),
        "kind": "task" if kind == "task" else "note",
        "text": clean_text(text),
        "due": int(due) if due else None,
        "done": False,
        "createdAt": now_ms(),
    }
    topics[0].setdefault("items", []).append(item)
    return item


def clean_text(text: str) -> str:
    flat = " ".join(str(text or "").split())
    return flat[:MAX_TEXT]


# --------------------------------------------------------------------- ICS

def unfold(raw: str) -> list:
    body = raw.replace("\r\n", "\n").replace("\r", "\n")
    body = re.sub(r"\n[ \t]", "", body)  # RFC 5545 folding
    return body.split("\n")


def text_of(value: str) -> str:
    """An ICS text value with escapes resolved, wording intact."""
    out = value.replace("\\n", " ").replace("\\N", " ")
    out = re.sub(r"\\([,;\\])", r"\1", out)
    return " ".join(out.split()).strip()


def strip_suffix(title: str) -> str:
    for pattern in SUFFIXES:
        title = pattern.sub("", title)
    return title.strip()


def field(block: str, key: str):
    match = re.search(r"\n" + key + r"(?:;[^:\r\n]*)?:([^\r\n]*)", "\n" + block)
    return match.group(1) if match else None


def parse_due(value):
    """DTSTART -> epoch ms, local wall time. Date-only means end of day."""
    if not value:
        return None
    stamp = value.strip()
    match = re.match(r"^(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2})(\d{2}))?(Z?)$", stamp)
    if not match:
        return None
    year, month, day, hour, minute, second, zulu = match.groups()
    try:
        parts = (int(year), int(month), int(day),
                 int(hour) if hour else 23,
                 int(minute) if minute else 59,
                 int(second) if second else 0)
    except ValueError:
        return None
    naive = time.mktime(parts + (0, 0, -1))
    if zulu == "Z":
        # UTC stamps are the only case where the machine's offset matters.
        offset = time.mktime(time.localtime()) - time.mktime(time.gmtime())
        naive -= offset
    return int(naive * 1000)


def course_code(category: str) -> str:
    first = (category or "").split(",")[0]
    return CODE_PREFIX.sub("", first).strip()


def parse_ics(raw: str) -> list:
    """VEVENT blocks -> [{uid, id, act, title, due, code}], with the skin's rules."""
    raw = "\n".join(unfold(raw))
    events = []
    for block in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", raw, re.S):
        title = text_of(field(block, "SUMMARY") or "Moodle")
        if not title:
            continue
        due = parse_due(field(block, "DTSTART"))
        if due is None:
            continue
        if HIDDEN.search(title) or OPENS.search(title):
            continue
        # Remembered before stripping: "… is due" marks a real assignment in
        # the dashboard timeline.
        act = bool(ACT.search(title))
        code = course_code(field(block, "CATEGORIES") or "")
        if not code:
            # Canvas and others put the course in brackets at the end of the title
            bracket = re.match(r"^(.*?)\s*\[([^\]]+)\]\s*$", title)
            if bracket:
                title, code = bracket.group(1), course_code(bracket.group(2))
        uid = (field(block, "UID") or "").strip()
        if not uid:
            uid = hashlib.sha1(f"{title}{due}{code}".encode()).hexdigest()[:16]
        found = EVENT_ID.match(uid)
        events.append({
            "uid": uid[:120],
            "id": found.group(1) if found else "",
            "act": act,
            "title": strip_suffix(title)[:MAX_TEXT],
            "due": due,
            "code": code[:60],
        })
        if len(events) >= MAX_EVENTS:
            break
    events.sort(key=lambda e: e["due"])
    return events


# Moodle problems travel as short codes, not sentences: the frontends own the
# words (Model.js maps these to the same text the Rainmeter skin shows), so a
# language switch changes them and the state file stays language-free.
ERR_NO_URL = "noUrl"
ERR_BAD_LINK = "badLink"
ERR_OLD_LINK = "oldLink"
ERR_NO_ANSWER = "noAnswer"
ERR_ERROR = "error"
ERR_KEY = "keyRejected"


def tidy_url(value: str) -> str:
    """A link copied out of a web page can arrive with &amp; instead of &."""
    return str(value or "").replace("&amp;", "&").replace("\u0026amp;", "&").strip()


def fetch(url: str, timeout: int = 15, accept: str = "text/calendar, */*") -> str:
    if not re.match(r"^https?://", url or "", re.I):
        raise ValueError("Moodle bağlantısı https:// ile başlamalı")
    request = urllib.request.Request(url, headers={
        "User-Agent": "DersDefteri/2 (+omarchy)",
        "Accept": accept,
    })
    with urllib.request.urlopen(request, timeout=timeout) as response:
        blob = response.read(MAX_ICS_BYTES + 1)
    if len(blob) > MAX_ICS_BYTES:
        raise ValueError("takvim dosyası çok büyük")
    return blob.decode("utf-8", "replace")


# -------------------------------------------------------------------- sync

def ensure_course(state: dict, code: str) -> dict:
    if not code:
        return {}
    for course in state["courses"]:
        haystack = [course.get("code", ""), course.get("name", "")] + list(course.get("aliases") or [])
        if any(squash(value) == squash(code) for value in haystack):
            if not course.get("code"):
                course["code"] = code
            return course
    course = {
        "id": new_id(code),
        "name": code,
        "code": code,
        "color": PALETTE[len(state["courses"]) % len(PALETTE)],
        "aliases": [],
        "topics": [{"id": new_id("notlar"), "name": "Notlar", "items": []}],
    }
    state["courses"].append(course)
    return course


def squash(value: str) -> str:
    text = str(value or "").lower().replace("ı", "i").replace("İ", "i")
    return CODE_PREFIX.sub("", text).replace(" ", "")


def apply_events(state: dict, events: list) -> dict:
    now = now_ms()
    done = state["moodle"].get("done") or {}
    keep = []
    for event in events:
        if event["due"] < now - KEEP_PAST_MS and event["uid"] not in done:
            continue
        keep.append(event)
        ensure_course(state, event["code"])
    state["moodle"]["items"] = keep
    state["moodle"]["done"] = {k: v for k, v in done.items() if any(e["uid"] == k for e in keep)}
    state["moodle"]["syncedAt"] = now
    state["moodle"]["error"] = ""
    return state


def site_root(url: str) -> str:
    """https://moodle.school/calendar/export_execute.php?… -> https://moodle.school"""
    match = re.match(r"^(https?://.*?)/calendar/export_execute\.php", url or "")
    return match.group(1) if match else ""


def fetch_actions(state: dict) -> None:
    """Read the dashboard timeline with the mobile key; ids that left it were
    handed in. Anything else (network, JSON) leaves the last answer standing."""
    moodle = state["moodle"]
    key = str(state["settings"].get("moodleKey") or "").replace(" ", "")
    site = site_root(str(state["settings"].get("moodleUrl") or ""))
    if not key or not site:
        return
    since = int(time.time()) - ACTION_WINDOW_S
    events: list = []
    after = ""
    full = False
    # Moodle answers 50 at a time and attendance sessions fill pages fast,
    # so follow lastid until a short page comes back.
    for _page in range(9):
        target = (
            site + "/webservice/rest/server.php?moodlewsrestformat=json"
            "&wsfunction=core_calendar_get_action_events_by_timesort"
            f"&limitnum=50&timesortfrom={since}"
            + (f"&aftereventid={after}" if after else "")
            + f"&wstoken={urllib.parse.quote(key, safe='')}"
        )
        try:
            raw = fetch(target, accept="application/json")
            payload = json.loads(raw)
        except (ValueError, urllib.error.URLError, OSError, socket.timeout):
            return
        if not isinstance(payload, dict) or payload.get("exception") or payload.get("errorcode"):
            moodle["keyError"] = ERR_KEY
            moodle["act"] = None
            return
        page = payload.get("events")
        if not isinstance(page, list):
            return
        events.extend(page)
        full = len(page) >= 50
        after = str(payload.get("lastid") or "")
        if not full or not after.isdigit():
            break
    ids = [str(event.get("id")) for event in events if str(event.get("id", "")).isdigit()]
    moodle["keyError"] = ""
    moodle["act"] = ids
    moodle["actFrom"] = (since + 3600) * 1000
    # A full page may have cut the list short, so events due after its last
    # timesort could still be pending: no upper bound then (0 means "none").
    moodle["actTo"] = (max(int(event.get("timesort") or 0) for event in events) * 1000
                       if full and events else 0)
    seen = moodle.get("seen") if isinstance(moodle.get("seen"), dict) else {}
    now = now_ms()
    for event_id in ids:
        seen.setdefault(event_id, now)
    old = now - ACTION_KEEP_MS
    moodle["seen"] = {k: v for k, v in seen.items() if int(v or 0) >= old}


def handed_in(state: dict, item: dict) -> bool:
    """True when the timeline once listed this assignment and no longer does."""
    moodle = state["moodle"]
    if not str(state["settings"].get("moodleKey") or "").strip():
        return False
    act = moodle.get("act")
    if not isinstance(act, list) or not item.get("id"):
        return False
    if item["id"] in act:
        return False
    seen = moodle.get("seen") if isinstance(moodle.get("seen"), dict) else {}
    if not (seen.get(item["id"]) or item.get("act")):
        return False
    due = int(item.get("due") or 0)
    if due < int(moodle.get("actFrom") or 0):
        return False
    upper = int(moodle.get("actTo") or 0)
    return upper == 0 or due <= upper


def recompute_sent(state: dict) -> None:
    for item in state["moodle"].get("items", []):
        item["sent"] = handed_in(state, item)


def sync_fail(state: dict, message: str) -> dict:
    state["moodle"]["error"] = message
    save(state)
    return {"ok": False, "error": message, "count": len(state["moodle"]["items"])}


def sync(state: dict) -> dict:
    url = tidy_url(state["settings"].get("moodleUrl"))
    if url != str(state["settings"].get("moodleUrl") or ""):
        state["settings"]["moodleUrl"] = url
    if not url:
        return sync_fail(state, ERR_NO_URL)
    # Any iCal link works (Moodle, Canvas, Blackboard…), but a Moodle page
    # (course, calendar view or export page) is not a calendar link.
    if not re.match(r"^https?://", url) or (".php" in url and "export_execute.php" not in url):
        return sync_fail(state, ERR_BAD_LINK)

    try:
        raw = fetch(url)
    except urllib.error.HTTPError:
        return sync_fail(state, ERR_OLD_LINK)
    except (TimeoutError, socket.timeout):
        return sync_fail(state, ERR_NO_ANSWER)
    except (urllib.error.URLError, OSError) as exc:
        # A DNS failure and a refused connection mean the same thing to her.
        if isinstance(getattr(exc, "reason", None), (TimeoutError, socket.timeout)):
            return sync_fail(state, ERR_NO_ANSWER)
        return sync_fail(state, ERR_ERROR)
    except ValueError:
        return sync_fail(state, ERR_BAD_LINK)

    if raw.strip() == "":
        return sync_fail(state, ERR_ERROR)
    lowered = raw[:4000].lower()
    if "<html" in lowered or "<!doctype" in lowered or "BEGIN:VCALENDAR" not in raw:
        return sync_fail(state, ERR_OLD_LINK)

    try:
        events = parse_ics(raw)
    except ValueError:
        return sync_fail(state, ERR_OLD_LINK)

    apply_events(state, events)
    # Only with a key: the calendar alone never says what was handed in.
    fetch_actions(state)
    recompute_sent(state)
    save(state)
    return {"ok": True, "error": "", "count": len(state["moodle"]["items"])}


# --------------------------------------------------------------------- CLI

def fail(message: str) -> int:
    print(json.dumps({"ok": False, "error": message}, ensure_ascii=False))
    return 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="dd.py", description="Ders Defteri core")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("state")
    # Where the state file lives, for hosts (the QML plugin) that must read it
    # directly instead of shelling out for every render.
    sub.add_parser("path")
    sub.add_parser("sync")

    setting = sub.add_parser("set")
    setting.add_argument("key", choices=["moodleUrl", "moodleKey", "bob", "scale", "theme", "lang"])
    setting.add_argument("value")

    item = sub.add_parser("item")
    item.add_argument("action", choices=["add", "toggle", "delete", "text"])
    item.add_argument("--course", required=True)
    item.add_argument("--item", default="")
    item.add_argument("--kind", default="note", choices=["note", "task"])
    item.add_argument("--text", default="")
    item.add_argument("--due", type=int, default=None)

    course = sub.add_parser("course")
    course.add_argument("action", choices=["add", "remove"])
    course.add_argument("--name", default="")
    course.add_argument("--code", default="")
    course.add_argument("--id", default="")

    moodle = sub.add_parser("md")
    moodle.add_argument("action", choices=["toggle"])
    moodle.add_argument("--uid", required=True)

    args = parser.parse_args(argv)
    state = load()

    if args.command == "state":
        print(json.dumps(state, ensure_ascii=False))
        return 0

    if args.command == "path":
        # The hosts read the file directly, so this is where a fresh install
        # gets its first notebook on disk.
        load()
        print(str(state_path()))
        return 0

    if args.command == "sync":
        result = sync(state)
        print(json.dumps(result, ensure_ascii=False))
        return 0 if result["ok"] else 1

    if args.command == "set":
        value = args.value
        if args.key == "bob":
            value = str(value).lower() in ("1", "true", "yes", "on")
        elif args.key == "scale":
            try:
                value = max(0.7, min(1.6, float(value)))
            except ValueError:
                return fail("ölçek sayı olmalı")
        elif args.key == "theme":
            value = str(value).strip().lower()
            if value not in THEMES:
                return fail("tema şunlardan biri olmalı: " + ", ".join(THEMES))
        elif args.key == "lang":
            value = str(value).strip().lower()
            if value not in LANGS:
                return fail("dil tr ya da en olmalı")
        elif args.key == "moodleKey":
            # Keys are pasted from a web page: spaces and newlines are noise.
            value = "".join(str(value).split())
            if value != str(state["settings"].get("moodleKey") or ""):
                # A new key has not been checked yet; forget the old answer.
                state["moodle"]["act"] = None
                state["moodle"]["keyError"] = ""
        elif args.key == "moodleUrl":
            value = tidy_url(value)
            if value and not re.match(r"^https?://", value, re.I):
                return fail("bağlantı https:// ile başlamalı")
        state["settings"][args.key] = value
        recompute_sent(state)
        save(state)
        print(json.dumps({"ok": True, "settings": state["settings"]}, ensure_ascii=False))
        return 0

    if args.command == "item":
        target = find_course(state, args.course)
        if target is None:
            return fail("ders bulunamadı")
        if args.action == "add":
            text = clean_text(args.text)
            if not text:
                return fail("boş not eklenmez")
            added = add_item(target, args.kind, text, args.due)
            save(state)
            print(json.dumps({"ok": True, "item": added}, ensure_ascii=False))
            return 0
        for _, entry in all_items(target):
            if entry.get("id") != args.item:
                continue
            if args.action == "toggle":
                entry["done"] = not entry.get("done", False)
            elif args.action == "delete":
                target["topics"] = [
                    dict(topic, items=[i for i in topic.get("items", []) if i.get("id") != args.item])
                    for topic in target["topics"]
                ]
            else:
                text = clean_text(args.text)
                if not text:
                    return fail("boş metin")
                entry["text"] = text
            save(state)
            print(json.dumps({"ok": True}, ensure_ascii=False))
            return 0
        return fail("not bulunamadı")

    if args.command == "course":
        if args.action == "remove":
            target = find_course(state, args.id)
            if target is None:
                return fail("ders bulunamadı")
            state["courses"] = [c for c in state["courses"] if c.get("id") != args.id]
            save(state)
            print(json.dumps({"ok": True}, ensure_ascii=False))
            return 0
        name = clean_text(args.name)
        if not name:
            return fail("ders adı boş")
        added = {
            "id": new_id(name),
            "name": name,
            "code": clean_text(args.code),
            "color": PALETTE[len(state["courses"]) % len(PALETTE)],
            "aliases": [],
            "topics": [{"id": new_id("notlar"), "name": "Notlar", "items": []}],
        }
        state["courses"].append(added)
        save(state)
        print(json.dumps({"ok": True, "course": added}, ensure_ascii=False))
        return 0

    if args.command == "md":
        done = state["moodle"].setdefault("done", {})
        if done.get(args.uid):
            done.pop(args.uid, None)
        else:
            for item in state["moodle"].get("items", []):
                if item.get("uid") == args.uid and item.get("sent"):
                    return fail("bu ödev Moodle'da teslim edildi")
            done[args.uid] = True
        save(state)
        print(json.dumps({"ok": True}, ensure_ascii=False))
        return 0

    return fail("bilinmeyen komut")


if __name__ == "__main__":
    sys.exit(main())
