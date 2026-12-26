"""Browser parity checks: local files and nested static hosting, no API."""
import json
import functools
from pathlib import Path
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from engine import analyze, CHAMPIONS

ROOT = Path(__file__).parent.resolve()
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

class StaticOnly(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        if path.split("?")[0] in ("/draft-ledger/", "/draft-ledger/index.html"):
            return str(ROOT / "index.html")
        return str(ROOT / "__missing__")
    def log_message(self, *_):
        pass

class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(executable_path=CHROME, headless=True)
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), StaticOnly)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        self.page = self.browser.new_page()
        self.page.set_default_timeout(2500)
        self.requests = []
        self.errors = []
        self.page.on("request", lambda r: self.requests.append(r.url))
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.addCleanup(self.page.close)

    def test_static_entry_file(self):
        self.page.goto((ROOT/"index.html").as_uri())
        self.page.locator("#results article").first.wait_for()
        self.assertIn("Ornn", self.page.locator("#results article").first.inner_text())
        self.assertEqual(self.page.locator("#history option").count(), len(CHAMPIONS))
        self.assertFalse(any("/api/" in url for url in self.requests))
        self.assertFalse(self.errors)

    def test_nested_static_interactions(self):
        self.page.goto(f"http://127.0.0.1:{self.server.server_port}/draft-ledger/")
        self.page.locator("#results article").first.wait_for()
        self.page.locator("#history").select_option(["Ornn"])
        self.page.locator("#bans").select_option(["Shen"])
        self.page.locator("#run").click()
        self.assertEqual(self.page.locator("#results article").count(), 1)
        self.assertIn("Garen", self.page.locator("#results article").inner_text())
        self.page.locator("#picks").select_option(["Ornn"])
        self.page.locator("#run").click()
        self.assertIn("Current pick is unavailable", self.page.locator("#error").inner_text())
        self.assertEqual(self.page.locator("#results article").count(), 0)
        self.page.locator("#picks").select_option([])
        self.page.locator("#lane").select_option("mid")
        self.page.locator("#pressure").fill("100")
        self.page.locator("#teamfight").fill("0")
        self.page.locator("#flex").fill("0")
        self.page.locator("#run").click()
        self.assertIn("Ahri", self.page.locator("#results article").first.inner_text())
        self.page.locator("#pressure").fill("")
        self.page.locator("#run").click()
        self.assertIn("Weights must be", self.page.locator("#error").inner_text())
        self.assertFalse(any("/api/" in url for url in self.requests))
        self.assertFalse(self.errors)

    def test_engine_parity(self):
        self.page.goto((ROOT/"index.html").as_uri())
        cases = []
        for lane in ["top","jungle","mid","bot","support"]:
            for weights in [None, {"pressure":100,"teamfight":0,"flex":0}, {"pressure":0,"teamfight":50,"flex":50}, {"pressure":12.5,"teamfight":17.5,"flex":10}, {"pressure":4,"teamfight":3,"flex":1}]:
                cases.append([[], [], [], lane, weights])
        cases.extend([
            [["Garen"], [], ["Ornn","Shen"], "top", None],
            [[], ["Ornn"], [], "top", None],
            [["Garen"], ["Garen"], [], "top", None],
            [[], [], ["Jinx","Jinx"], "bot", None],
            [["Unknown"], [], [], "top", None],
            [[], [], [], "unknown", None],
            [[], [], [], "top", {"pressure":0,"teamfight":0,"flex":0}],
            [[], [], [], "top", {"pressure":-1,"teamfight":1,"flex":1}],
            [[], [], [], "top", {"pressure":True,"teamfight":1,"flex":1}],
            [[], [], [], "top", {"pressure":1,"teamfight":1}],
            [[], [], [], "top", {"pressure":1,"teamfight":1,"flex":1,"other":3}],
        ])
        for args in cases:
            with self.subTest(args=args):
                try:
                    expected = {"result": analyze(*args)}
                except ValueError as exc:
                    expected = {"error": str(exc)}
                actual = self.page.evaluate("args => { try {return {result: window.DraftLedger.analyze(...args)}} catch(e){return {error:e.message}} }", args)
                self.assertEqual(actual, expected)
        self.assertFalse(self.errors)
