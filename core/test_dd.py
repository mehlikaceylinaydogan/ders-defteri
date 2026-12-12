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

    def test_first_run_creates_an_empty_notebook(self):
        state = dd.load()
        self.assertTrue(dd.state_path().exists())
        # Nothing is seeded: a stranger must not meet somebody else's courses.
        self.assertEqual(state["courses"], [])
        self.assertEqual(state["moodle"]["items"], [])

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
        self.assertEqual(len({c["code"] for c in state["courses"]}), 4)  # the fixture's four codes, no duplicates

    def test_sync_without_url_is_a_clean_error(self):
        state = dd.load()
        result = dd.sync(state)
        self.assertFalse(result["ok"])
        self.assertEqual(state["moodle"]["error"], dd.ERR_NO_URL)

    def test_sync_rejects_a_link_that_is_not_a_calendar_export(self):
        state = dd.load()
        state["settings"]["moodleUrl"] = "https://moodle.example/course/view.php?id=4"
        dd.sync(state)
        self.assertEqual(state["moodle"]["error"], dd.ERR_BAD_LINK)

    def test_sync_accepts_a_calendar_link_from_another_system(self):
        state = dd.load()
        state["settings"]["moodleUrl"] = "https://canvas.example/feeds/calendars/user_abc.ics"
        dd.sync(state)   # cannot fetch here, but the link itself is not refused
        self.assertNotEqual(state["moodle"]["error"], dd.ERR_BAD_LINK)

    def test_course_in_brackets_when_there_is_no_category(self):
        raw = ("BEGIN:VCALENDAR\nBEGIN:VEVENT\nUID:event-assignment-1\nSUMMARY:Lab Report 2 [CHEM 101]\n"
               "DTSTART:20261220T235900Z\nEND:VEVENT\nEND:VCALENDAR\n")
        event = dd.parse_ics(raw)[0]
        self.assertEqual((event["code"], event["title"]), ("CHEM 101", "Lab Report 2"))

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
        self.assertEqual(state["moodle"]["error"], dd.ERR_OLD_LINK)

    def test_empty_answer_points_at_the_connection(self):
        state = dd.load()
        state["settings"]["moodleUrl"] = "https://moodle.example/calendar/export_execute.php?x=1"
        original = dd.fetch
        dd.fetch = lambda url, timeout=15: ""
        try:
            dd.sync(state)
        finally:
            dd.fetch = original
        self.assertEqual(state["moodle"]["error"], dd.ERR_ERROR)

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
        self.assertEqual(dd.main(["course", "add", "--name", "Çeviri Atölyesi", "--code", "TR 300.01"]), 0)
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

    def test_a_course_can_be_added_and_removed_again(self):
        self.assertEqual(dd.main(["course", "add", "--name", "CET 401.01"]), 0)
        added = dd.load()["courses"][0]
        self.assertEqual(added["name"], "CET 401.01")
        self.assertEqual(dd.main(["course", "remove", "--id", added["id"]]), 0)
        self.assertEqual(dd.load()["courses"], [])
        self.assertEqual(dd.main(["course", "remove", "--id", added["id"]]), 1)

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


ACTION_ICS = """BEGIN:VCALENDAR
BEGIN:VEVENT
UID:555@moodle.example
SUMMARY:Essay draft is due
DTSTART:20261220T170000
CATEGORIES:2026/2027-1 ENGL105.02
END:VEVENT
BEGIN:VEVENT
UID:777@moodle.example
SUMMARY:Reading response
DTSTART:20261221T170000
CATEGORIES:2026/2027-1 ENGL105.02
END:VEVENT
END:VCALENDAR
"""


class HandedInTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["DD_HOME"] = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop("DD_HOME", None)

    def calendar_state(self):
        state = dd.load()
        state["settings"]["moodleUrl"] = "https://moodle.example/calendar/export_execute.php?x=1"
        state["settings"]["moodleKey"] = "secret"
        dd.apply_events(state, dd.parse_ics(ACTION_ICS))
        dd.save(state)
        return dd.load()

    def test_calendar_tells_event_ids_and_real_assignments_apart(self):
        events = dd.parse_ics(ACTION_ICS)
        self.assertEqual([event["id"] for event in events], ["555", "777"])
        self.assertEqual([event["act"] for event in events], [True, False])
        self.assertEqual([event["title"] for event in events], ["Essay draft", "Reading response"])

    def test_an_id_leaving_the_timeline_means_handed_in(self):
        state = self.calendar_state()
        state["moodle"]["seen"] = {"555": 1, "777": 1}
        state["moodle"]["act"] = ["555"]
        state["moodle"]["actFrom"] = 0
        state["moodle"]["actTo"] = 0
        dd.recompute_sent(state)
        sent = {item["id"]: item["sent"] for item in state["moodle"]["items"]}
        self.assertEqual(sent, {"555": False, "777": True})

    def test_without_a_key_nothing_counts_as_handed_in(self):
        state = self.calendar_state()
        state["settings"]["moodleKey"] = ""
        state["moodle"]["seen"] = {"555": 1, "777": 1}
        state["moodle"]["act"] = []
        dd.recompute_sent(state)
        self.assertFalse(any(item["sent"] for item in state["moodle"]["items"]))

    def test_an_assignment_outside_the_timeline_window_is_not_hidden(self):
        state = self.calendar_state()
        state["moodle"]["seen"] = {"777": 1}
        state["moodle"]["act"] = []
        state["moodle"]["actFrom"] = 0
        state["moodle"]["actTo"] = state["moodle"]["items"][0]["due"] - 1
        dd.recompute_sent(state)
        sent = {item["id"]: item["sent"] for item in state["moodle"]["items"]}
        self.assertEqual(sent, {"555": False, "777": False})

    def test_a_rejected_key_says_so_and_hides_nothing(self):
        state = self.calendar_state()
        original = dd.fetch
        dd.fetch = lambda url, timeout=15, accept="": json.dumps(
            {"exception": "invalidtoken", "errorcode": "invalidtoken"})
        try:
            dd.fetch_actions(state)
            dd.recompute_sent(state)
        finally:
            dd.fetch = original
        self.assertEqual(state["moodle"]["keyError"], dd.ERR_KEY)
        self.assertIsNone(state["moodle"]["act"])
        self.assertFalse(any(item["sent"] for item in state["moodle"]["items"]))

    def test_the_timeline_answer_drives_act_and_seen(self):
        state = self.calendar_state()
        payload = {"events": [{"id": 555, "timesort": 1797000000}, {"id": 999, "timesort": 1797000100}]}
        original = dd.fetch
        dd.fetch = lambda url, timeout=15, accept="": json.dumps(payload)
        try:
            dd.fetch_actions(state)
        finally:
            dd.fetch = original
        self.assertEqual(state["moodle"]["act"], ["555", "999"])
        self.assertEqual(state["moodle"]["keyError"], "")
        self.assertGreater(state["moodle"]["actFrom"], 0)
        self.assertEqual(state["moodle"]["actTo"], 0)  # short page: no upper bound
        self.assertEqual(sorted(state["moodle"]["seen"]), ["555", "999"])
        self.assertEqual(state["moodle"]["seen"]["555"], state["moodle"]["seen"]["999"])

    def test_changing_the_key_forgets_the_old_answer(self):
        state = self.calendar_state()
        state["moodle"]["act"] = ["555"]
        state["moodle"]["keyError"] = dd.ERR_KEY
        dd.save(state)
        self.assertEqual(dd.main(["set", "moodleKey", " new key\n"]), 0)
        reloaded = dd.load()
        self.assertEqual(reloaded["settings"]["moodleKey"], "newkey")
        self.assertIsNone(reloaded["moodle"]["act"])
        self.assertEqual(reloaded["moodle"]["keyError"], "")

    def test_theme_and_language_are_validated(self):
        self.assertEqual(dd.main(["set", "theme", "lila"]), 0)
        self.assertEqual(dd.main(["set", "lang", "en"]), 0)
        self.assertEqual(dd.main(["set", "theme", "turkuaz"]), 1)
        self.assertEqual(dd.main(["set", "lang", "de"]), 1)
        settings = dd.load()["settings"]
        self.assertEqual(settings["theme"], "lila")
        self.assertEqual(settings["lang"], "en")

    def test_sync_reads_the_timeline_after_the_calendar(self):
        state = dd.load()
        state["settings"]["moodleUrl"] = "https://moodle.example/calendar/export_execute.php?x=1"
        state["settings"]["moodleKey"] = "secret"
        dd.save(state)

        answers = [{"events": [{"id": 555, "timesort": 1797000000},
                               {"id": 777, "timesort": 1797100000}]},
                   {"events": [{"id": 555, "timesort": 1797000000}]}]
        original = dd.fetch

        def fake(url, timeout=15, accept="text/calendar, */*"):
            if "export_execute.php" in url:
                return ACTION_ICS
            return json.dumps(answers.pop(0))

        dd.fetch = fake
        try:
            self.assertTrue(dd.sync(dd.load())["ok"])       # both still pending
            first = {i["id"]: i["sent"] for i in dd.load()["moodle"]["items"]}
            self.assertEqual(first, {"555": False, "777": False})
            self.assertTrue(dd.sync(dd.load())["ok"])       # 777 left the timeline
        finally:
            dd.fetch = original

        state = dd.load()
        self.assertEqual(state["moodle"]["act"], ["555"])
        self.assertEqual({i["id"]: i["sent"] for i in state["moodle"]["items"]},
                         {"555": False, "777": True})

    def test_a_handed_in_deadline_cannot_be_ticked_by_hand(self):
        state = self.calendar_state()
        state["moodle"]["seen"] = {"777": 1}
        state["moodle"]["act"] = []
        dd.recompute_sent(state)
        dd.save(state)
        uid = next(i["uid"] for i in state["moodle"]["items"] if i["sent"])
        self.assertEqual(dd.main(["md", "toggle", "--uid", uid]), 1)
        self.assertEqual(dd.load()["moodle"]["done"], {})


if __name__ == "__main__":
    unittest.main()
