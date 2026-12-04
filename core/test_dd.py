"""Core contract tests. Run: python3 -m unittest discover -s core -v"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import dd  # noqa: E402

FIXTURE = Path(__file__).parent / "fixtures" / "moodle.ics"


class CoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["DD_HOME"] = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop("DD_HOME", None)

    def test_first_run_creates_state_with_her_courses(self):
        state = dd.load()
        self.assertTrue(dd.state_path().exists())
        codes = [course["code"] for course in state["courses"]]
        self.assertEqual(codes, [code for code, _ in dd.DEFAULT_COURSES])
        self.assertTrue(all(course["topics"][0]["items"] == [] for course in state["courses"]))

    def test_parse_ics_keeps_deadlines_and_drops_noise(self):
        events = dd.parse_ics(FIXTURE.read_text())
        titles = [event["title"] for event in events]
        self.assertIn("Essay draft", titles)                 # " is due" stripped
        self.assertIn("Quiz: belirsiz integral", titles)
        self.assertIn("Kompozisyon: gazel incelemesi", titles)
        self.assertNotIn("Attendance", titles)               # yoklama noise
        self.assertNotIn("Translation workshop opens", titles)
        codes = {event["code"] for event in events}
        self.assertEqual(codes, {"ENGL105.02", "SPA 201.01", "TR 203.03", "TR 407.01"})
        self.assertEqual([event["due"] for event in events], sorted(e["due"] for e in events))

    def test_folded_line_is_unfolded(self):
        events = dd.parse_ics(FIXTURE.read_text())
        folded = [e for e in events if e["uid"] == "evt-folded"]
        self.assertEqual(folded[0]["title"], "Uzun bir başlık devam ediyor ve ikinci satırda bitiyor")

    def test_date_only_start_means_end_of_day(self):
        due = dd.parse_due("20261212")
        self.assertEqual(dd.parse_ics(FIXTURE.read_text())[-1]["due"], dd.parse_due("20261212T235900"))
        self.assertTrue(due > dd.parse_due("20261212T000000"))

    def test_sync_merges_and_keeps_done_flags(self):
        state = dd.load()
        events = dd.parse_ics(FIXTURE.read_text())
        dd.apply_events(state, events)
        first = state["moodle"]["items"][0]["uid"]
        state["moodle"]["done"][first] = True
        dd.apply_events(state, events)
        self.assertEqual(len(state["moodle"]["items"]), len(events))
        self.assertTrue(state["moodle"]["done"][first])
        self.assertEqual(len({c["code"] for c in state["courses"]}), 6)  # no duplicate courses

    def test_sync_without_url_is_a_clean_error(self):
        state = dd.load()
        result = dd.sync(state)
        self.assertFalse(result["ok"])
        self.assertEqual(state["moodle"]["error"], dd.TXT_NO_URL)

    def test_sync_rejects_a_link_that_is_not_a_calendar_export(self):
        state = dd.load()
        state["settings"]["moodleUrl"] = "https://moodle.example/course/view.php?id=4"
        dd.sync(state)
        self.assertEqual(state["moodle"]["error"], dd.TXT_BAD_LINK)

    def test_pasted_ampersand_link_is_repaired_and_kept(self):
        state = dd.load()
        state["settings"]["moodleUrl"] = (
            "https://moodle.example/calendar/export_execute.php?userid=9&amp;authtoken=abc"
        )
        dd.sync(state)   # fails to fetch, but the link on disk must be clean
        self.assertEqual(
            state["settings"]["moodleUrl"],
            "https://moodle.example/calendar/export_execute.php?userid=9&authtoken=abc",
        )

    def test_login_page_gets_its_own_message(self):
        state = dd.load()
        state["settings"]["moodleUrl"] = "https://moodle.example/calendar/export_execute.php?x=1"
        original = dd.fetch
        dd.fetch = lambda url, timeout=15: "<!DOCTYPE html><html><body>Giriş</body></html>"
        try:
            dd.sync(state)
        finally:
            dd.fetch = original
        self.assertEqual(state["moodle"]["error"], dd.TXT_OLD_LINK)

    def test_empty_answer_points_at_the_connection(self):
        state = dd.load()
        state["settings"]["moodleUrl"] = "https://moodle.example/calendar/export_execute.php?x=1"
        original = dd.fetch
        dd.fetch = lambda url, timeout=15: ""
        try:
            dd.sync(state)
        finally:
            dd.fetch = original
        self.assertEqual(state["moodle"]["error"], dd.TXT_ERROR)

    def test_path_command_creates_the_notebook(self):
        self.assertFalse(dd.state_path().exists())
        self.assertEqual(dd.main(["path"]), 0)
        self.assertTrue(dd.state_path().exists())

    def test_refuses_non_http_url(self):
        with self.assertRaises(ValueError):
            dd.fetch("file:///etc/passwd")

    def test_events_are_capped(self):
        block = "BEGIN:VEVENT\nSUMMARY:t\nDTSTART:20261207T170000\nUID:{}\nEND:VEVENT\n"
        raw = "BEGIN:VCALENDAR\n" + "".join(block.format(i) for i in range(dd.MAX_EVENTS + 50))
        self.assertEqual(len(dd.parse_ics(raw)), dd.MAX_EVENTS)

    def test_item_lifecycle(self):
        state = dd.load()
        course = state["courses"][0]
        item = dd.add_item(course, "note", "  zincir   kuralı  ")
        self.assertEqual(item["text"], "zincir kuralı")
        dd.save(state)
        self.assertEqual(dd.main(["item", "toggle", "--course", course["id"], "--item", item["id"]]), 0)
        reloaded = dd.load()
        self.assertTrue(reloaded["courses"][0]["topics"][0]["items"][0]["done"])
        self.assertEqual(dd.main(["item", "delete", "--course", course["id"], "--item", item["id"]]), 0)
        self.assertEqual(dd.load()["courses"][0]["topics"][0]["items"], [])

    def test_unknown_course_is_an_error_and_state_is_untouched(self):
        dd.load()
        before = dd.state_path().read_text()
        self.assertEqual(dd.main(["item", "add", "--course", "nope", "--text", "x"]), 1)
        self.assertEqual(dd.state_path().read_text(), before)

    def test_broken_file_is_kept_aside(self):
        dd.load()
        dd.state_path().write_text("{not json")
        state = dd.load()
        self.assertEqual(state["version"], dd.SCHEMA)
        self.assertTrue(dd.state_path().with_suffix(".broken.json").exists())

    def test_settings_round_trip_and_validation(self):
        self.assertEqual(dd.main(["set", "moodleUrl", "ftp://x"]), 1)
        self.assertEqual(dd.main(["set", "bob", "false"]), 0)
        self.assertEqual(dd.main(["set", "scale", "9"]), 0)
        settings = dd.load()["settings"]
        self.assertFalse(settings["bob"])
        self.assertEqual(settings["scale"], 1.6)

    def test_state_json_is_valid_and_utf8(self):
        dd.main(["course", "add", "--name", "Çeviri Atölyesi"])
        payload = json.loads(dd.state_path().read_text(encoding="utf-8"))
        self.assertEqual(payload["courses"][-1]["name"], "Çeviri Atölyesi")


if __name__ == "__main__":
    unittest.main()
