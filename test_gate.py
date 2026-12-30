import threading
import unittest
from gate import decide, run
from service import server


class ReleaseTest(unittest.TestCase):
    def endpoint(self, fault=False):
        app = server("127.0.0.1", 0, fault)
        threading.Thread(target=app.serve_forever, daemon=True).start()
        self.addCleanup(app.server_close)
        self.addCleanup(app.shutdown)
        return f"http://127.0.0.1:{app.server_port}/ready"

    def test_release(self):
        result = run(self.endpoint(), self.endpoint())
        self.assertEqual(result["decision"], "PASS")

    def test_regression(self):
        result = run(self.endpoint(), self.endpoint(True))
        self.assertEqual(result["candidate"]["errors"], 2)
        self.assertEqual(result["decision"], "BLOCK")

    def test_bad_baseline(self):
        self.assertEqual(run(self.endpoint(True), self.endpoint())["decision"], "INCONCLUSIVE")

    def test_latency_boundary(self):
        good = dict(errors=0, max_ms=1000)
        self.assertEqual(decide(good, good), "PASS")
        self.assertEqual(decide(good, dict(errors=0, max_ms=1001)), "BLOCK")
