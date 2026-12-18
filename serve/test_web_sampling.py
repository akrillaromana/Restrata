"""serve/test_web_sampling.py - the web page always sends its shown generation parameters.

The page used to send temperature 0.6 / top_p 0.95 / top_k 20 with every request, then later stopped sending
untouched defaults so model-card defaults could apply.  The fork's web UI is now explicit: the browser sends the
selected tuple on every request, including max_tokens 0 and the reasoning budget.  Pins, with node, the page's own
functions.  Skipped without node.

    python -m unittest serve.test_web_sampling -v
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parent / "web" / "app.js"


def slice_between(src: str, start: str, end: str) -> str:
    a = src.index(start)
    return src[a:src.index(end, a)]


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class WebSampling(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        src = APP.read_text(encoding="utf-8")
        cls.defaults = slice_between(src, "const DEFAULTS", "let settings")
        cls.shared = slice_between(src, "function sharedDefaults", "async function saveShared")
        cls.body = slice_between(src, "  Object.assign(body, {temperature:", "  if (settings.seed)")

    def run_js(self, settings: dict, pieces: str):
        js = (self.defaults + "function projectionLoaded() { return false; }\n"
              "function reasoningBudgetTokens() { return 102400; }\n" + self.shared +
              f"\nconst settings = {json.dumps(settings)};\nconst body = {{}};\n{pieces}\n"
              "console.log(JSON.stringify({body, shared: sharedDefaults(settings)}));")
        out = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=30)
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)

    def sampling(self, **kw):
        s = {"thinking": "high", "temperature": 0.7, "top_p": 0.9, "top_k": 20, "min_p": 0.1, "max": "0", "seed": "", "esp": True}
        s.update(kw)
        r = self.run_js(s, self.body)
        return r["body"], r["shared"]

    def test_defaults_are_sent(self):
        for t in (0.7, 0.6):
            body, shared = self.sampling(temperature=t)
            self.assertEqual(body, {"temperature": t, "top_p": 0.9, "top_k": 20, "min_p": 0.1})
            self.assertEqual(shared["reasoning_budget_tokens"], 102400)
            self.assertEqual(shared["max_tokens"], 0)
            self.assertEqual(shared["temperature"], t)
            self.assertEqual(shared["top_p"], 0.9)
            self.assertEqual(shared["top_k"], 20)
            self.assertEqual(shared["min_p"], 0.1)

    def test_changed_values_are_sent_whole(self):
        body, shared = self.sampling(temperature=0.3)
        self.assertEqual(body, {"temperature": 0.3, "top_p": 0.9, "top_k": 20, "min_p": 0.1})
        self.assertEqual(shared["temperature"], 0.3)
        body, _ = self.sampling(top_k=40)
        self.assertEqual(body, {"temperature": 0.7, "top_p": 0.9, "top_k": 40, "min_p": 0.1})
        body, _ = self.sampling(temperature=0.6, top_p=0.8)
        self.assertEqual(body["temperature"], 0.6)
        self.assertEqual(body["top_p"], 0.8)

    def test_zero_is_greedy(self):
        body, shared = self.sampling(temperature=0)
        self.assertEqual(body, {"temperature": 0, "top_p": 0.9, "top_k": 20, "min_p": 0.1})
        self.assertEqual(shared["temperature"], 0)

    def test_max_tokens_zero_is_sent(self):
        body, shared = self.sampling(max="0")
        self.assertEqual(body, {"temperature": 0.7, "top_p": 0.9, "top_k": 20, "min_p": 0.1})
        self.assertEqual(shared["max_tokens"], 0)

    def test_the_old_default_is_shown_as_the_new_one(self):
        src = APP.read_text(encoding="utf-8")
        self.assertRegex(src, r"if \(samplingUntouched\(settings\)\) settings\.temperature = DEFAULTS\.temperature;")
        self.assertIsNone(re.search(r"temperature: 0\.6", src))


if __name__ == "__main__":
    unittest.main()
