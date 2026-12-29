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
        self.assertIn("Top B", self.page.locator("#results article").first.inner_text())
        self.assertEqual(self.page.locator("#history option").count(), len(CHAMPIONS))
        self.assertFalse(any("/api/" in url for url in self.requests))
        self.assertFalse(self.errors)

    def test_nested_static_interactions(self):
        self.page.goto(f"http://127.0.0.1:{self.server.server_port}/draft-ledger/")
        self.page.locator("#results article").first.wait_for()
        self.page.locator("#history").select_option(["Top B"])
        self.page.locator("#bans").select_option(["Top C"])
        self.page.locator("#run").click()
        self.assertEqual(self.page.locator("#results article").count(), 1)
        self.assertIn("Top A", self.page.locator("#results article").inner_text())
        self.page.locator("#picks").select_option(["Top B"])
        self.page.locator("#run").click()
        self.assertIn("Current pick is unavailable", self.page.locator("#error").inner_text())
        self.assertEqual(self.page.locator("#results article").count(), 0)
        self.page.locator("#picks").select_option([])
        self.page.locator("#lane").select_option("mid")
        self.page.locator("#pressure").fill("100")
        self.page.locator("#teamfight").fill("0")
        self.page.locator("#flex").fill("0")
        self.page.locator("#run").click()
        self.assertIn("Mid A", self.page.locator("#results article").first.inner_text())
        self.page.locator("#pressure").fill("")
        self.page.locator("#run").click()
        self.assertIn("Weights must be", self.page.locator("#error").inner_text())
        self.assertFalse(any("/api/" in url for url in self.requests))
        self.assertFalse(self.errors)

    def test_series_ledger_transitions(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.goto((ROOT/"index.html").as_uri())
        self.page.locator("#history").select_option(["Top A"])
        self.page.locator("#picks").select_option(["Top B"])
        self.page.locator("#bans").select_option(["Top C"])
        self.page.locator("#run").click()
        self.assertIn("Top A: Used in game 1", self.page.locator("#exclusions").inner_text())
        self.assertIn("Top B: Current pick", self.page.locator("#exclusions").inner_text())
        self.page.locator("#advance").click()
        self.assertEqual(self.page.locator("#game-number").inner_text(), "Game 3")
        self.assertIn("Top B: Used in game 2", self.page.locator("#exclusions").inner_text())
        self.assertNotIn("Current ban", self.page.locator("#exclusions").inner_text())
        self.assertIn("Top C", self.page.locator("#results article").inner_text())
        self.page.locator("#picks").select_option(["Top A"])
        self.page.locator("#advance").click()
        self.assertIn("Current pick is unavailable", self.page.locator("#error").inner_text())
        self.assertEqual(self.page.locator("#game-number").inner_text(), "Game 3")
        self.page.locator("#reset-series").click()
        self.assertEqual(self.page.locator("#game-number").inner_text(), "Game 1")
        self.assertEqual(self.page.locator("#results article").count(), 3)
        self.assertEqual(self.page.locator("#exclusions li").count(), 0)
        self.assertEqual(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"), True)
        self.assertFalse(any(url.startswith("http") for url in self.requests))
        self.assertFalse(self.errors)

    def test_invalid_weights_cannot_commit_game(self):
        self.page.goto((ROOT/"index.html").as_uri())
        self.page.locator("#picks").select_option(["Top A"])
        self.page.locator("#pressure").fill("")
        self.page.locator("#advance").click()
        self.assertIn("Weights must be", self.page.locator("#error").inner_text())
        self.page.locator("#pressure").fill("40")
        self.page.locator("#run").click()
        self.assertEqual(self.page.locator("#game-number").inner_text(), "Game 1")
        self.assertEqual(self.page.locator("#series-games").inner_text(), "No completed games yet.")
        self.assertEqual(self.page.locator("#picks").input_value(), "Top A")
        self.page.locator("#advance").click()
        self.assertEqual(self.page.locator("#game-number").inner_text(), "Game 2")
        self.assertIn("Top A", self.page.locator("#series-games").inner_text())

    def test_export_fresh_series_snapshot(self):
        from engine import analyze_series
        import json
        self.page.goto((ROOT/"index.html").as_uri())
        self.page.locator("#history").select_option(["Top A"])
        self.page.locator("#picks").select_option(["Top B"])
        self.page.locator("#advance").click()
        self.page.locator("#lane").select_option("top")
        self.page.locator("#bans").select_option(["Top C"])
        with self.page.expect_download() as downloaded:
            self.page.locator("#export").click()
        payload=json.loads(downloaded.value.path().read_text(encoding="utf-8"))
        self.assertEqual(payload["schema"], "draft-ledger-snapshot-v1")
        self.assertEqual(payload["dataKind"], "synthetic")
        self.assertEqual(payload["games"], [["Top A"], ["Top B"]])
        self.assertEqual(payload["picks"], [])
        self.assertEqual(payload["bans"], ["Top C"])
        self.assertEqual(payload["lane"], "top")
        self.assertEqual(payload["analysis"], analyze_series(payload["games"], payload["picks"], payload["bans"], payload["lane"], payload["weights"]))
        self.assertEqual(payload["analysis"]["candidates"], [])
        self.assertFalse(any(url.startswith("http") for url in self.requests))
        self.assertFalse(self.errors)

    def test_invalid_export_does_not_download(self):
        self.page.goto((ROOT/"index.html").as_uri())
        downloads=[]
        self.page.on("download", lambda download: downloads.append(download))
        self.page.locator("#pressure").fill("")
        self.page.locator("#export").click()
        self.assertIn("Weights must be", self.page.locator("#error").inner_text())
        self.page.wait_for_timeout(300)
        self.assertEqual(downloads, [])

    def test_engine_parity(self):
        self.page.goto((ROOT/"index.html").as_uri())
        cases = []
        for lane in ["top","jungle","mid","bot","support"]:
            for weights in [None, {"pressure":100,"teamfight":0,"flex":0}, {"pressure":0,"teamfight":50,"flex":50}, {"pressure":12.5,"teamfight":17.5,"flex":10}, {"pressure":4,"teamfight":3,"flex":1}]:
                cases.append([[], [], [], lane, weights])
        cases.extend([
            [["Top A"], [], ["Top B","Top C"], "top", None],
            [[], ["Top B"], [], "top", None],
            [["Top A"], ["Top A"], [], "top", None],
            [[], [], ["Bot C","Bot C"], "bot", None],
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
