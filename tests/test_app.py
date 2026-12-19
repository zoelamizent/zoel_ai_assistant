"""Offline tests for the Zoel Desktop App. No API key or internet needed.

Run from the Zoel-Desktop-App folder:   python -m unittest discover -s tests -t .
"""
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
TMP = tempfile.mkdtemp(prefix="zoel-test-")
os.environ["ZOEL_DATA"] = TMP
sys.path.insert(0, str(ROOT / "app"))

import zoel_app as app  # noqa: E402
from local_store import FileTable, protect, unprotect  # noqa: E402


class AppTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = mock.patch("builtins.print"); cls.p.start()
        app.load_settings()
        app.chat._clients["dynamodb"] = FileTable(os.path.join(TMP, "usage.json"))
        app.build_index()
        cls.server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.p.stop()

    def call(self, path, body=None, token=True):
        req = urllib.request.Request(self.url + path, data=json.dumps(body or {}).encode(), method="POST",
                                     headers={"Content-Type": "application/json", **({"X-Zoel-Token": app.TOKEN} if token else {})})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_1_window_page_carries_the_token(self):
        with urllib.request.urlopen(self.url + "/") as r:
            self.assertIn(app.TOKEN, r.read().decode())

    def test_2_other_sites_are_refused(self):
        self.assertEqual(self.call("/api/state", token=False)[0], 403)

    def test_3_sample_content_is_indexed(self):
        s = self.call("/api/state")[1]
        self.assertEqual(s["index"]["documents"], 5)
        self.assertEqual(s["mode"], "local")

    def test_4_sign_up_chat_and_stop_after_ten(self):
        self.assertEqual(self.call("/api/signup", {"name": "Asha", "email": "bad"})[0], 400)
        code, s = self.call("/api/signup", {"name": "Asha Rao", "email": "asha@example.com"})
        self.assertEqual((code, s["remaining"]), (200, 10))
        code, d = self.call("/api/chat", {"question": "What should I do if I smell gas near my oven?"})
        self.assertEqual(code, 200)
        self.assertIn("safety-guide.pdf", d["sources"])
        self.assertIn("windows", d["answer"])
        for _ in range(9):
            d = self.call("/api/chat", {"question": "How much is the inspection visit?"})[1]
        self.assertEqual(d["remaining"], 0)
        d = self.call("/api/chat", {"question": "One more?"})[1]
        self.assertTrue(d["limitReached"])
        self.assertIn("sample", d["answer"])
        # the count survives a restart (it's saved to usage.json)
        self.assertEqual(FileTable(os.path.join(TMP, "usage.json")).items[f"USER#{app.user_id('asha@example.com')}"], 10)
        # reset for testing
        self.assertEqual(self.call("/api/reset-usage")[1]["remaining"], 10)

    def test_5_settings_key_limit_and_model(self):
        self.assertEqual(self.call("/api/settings", {"apiKey": "hello"})[0], 400)
        code, s = self.call("/api/settings", {"apiKey": "sk-ant-api03-test-1234", "limit": 3, "model": "claude-sonnet-5-5", "siteName": "Acme"})
        self.assertEqual((s["mode"], s["keyHint"], s["limit"], s["model"], s["siteName"]), ("live", "…1234", 3, "claude-sonnet-5-5", "Acme"))
        saved = json.loads(Path(TMP, "settings.json").read_text())
        self.assertNotIn("sk-ant-api03-test-1234", json.dumps(saved))  # never saved as plain text
        self.assertEqual(app.chat.ask_claude, app.REAL_ASK)
        self.assertIn("Acme", app.chat.SYSTEM)
        s = self.call("/api/settings", {"removeKey": True, "limit": 10, "model": "claude-haiku-5-5", "siteName": "Brightway Repair"})[1]
        self.assertEqual(s["mode"], "local")

    def test_6_change_content_folder(self):
        folder = Path(tempfile.mkdtemp()) / "c"
        (folder / "content").mkdir(parents=True)
        (folder / "content" / "menu.txt").write_text("Our cafe opens at 7am and serves masala chai for Rs 40.")
        s = self.call("/api/settings", {"contentFolder": str(folder)})[1]
        self.assertEqual(s["index"]["documents"], 1)
        self.assertEqual(self.call("/api/settings", {"contentFolder": "/no/such/folder"})[0], 400)
        self.call("/api/settings", {"contentFolder": str(ROOT / "my-content")})

    def test_7_key_protection_round_trip(self):
        self.assertEqual(unprotect(protect("sk-ant-xyz")), "sk-ant-xyz")


if __name__ == "__main__":
    unittest.main()
