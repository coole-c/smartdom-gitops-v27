import json
import threading
import unittest
import urllib.request

from app import create_server


class TestAlertsService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def _get(self, path: str):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}") as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def test_health_live(self):
        status, body = self._get("/health/live")
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "alive")
        self.assertEqual(body["app"], "alerts")

    def test_health_ready(self):
        status, body = self._get("/health/ready")
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "ready")

    def test_root_info(self):
        status, body = self._get("/")
        self.assertEqual(status, 200)
        self.assertEqual(body["service"], "alerts")
        self.assertEqual(body["variant"], 27)
        self.assertEqual(body["port"], 8107)


if __name__ == "__main__":
    unittest.main()
