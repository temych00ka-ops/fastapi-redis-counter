"""Проверки запущенного сервиса без сторонних библиотек."""

import json
import os
import unittest
from urllib.request import urlopen


def get(path):
    port = os.getenv("APP_PORT", "8000")
    with urlopen(f"http://127.0.0.1:{port}{path}", timeout=3) as response:
        return json.load(response)


class CounterTests(unittest.TestCase):
    def test_health(self):
        self.assertEqual(get("/health"), {"status": "ok", "redis": "ok"})

    def test_counter_ignores_health_checks(self):
        before = get("/")["visits"]
        self.assertIsInstance(before, int)
        self.assertGreater(before, 0)
        get("/health")
        self.assertEqual(get("/")["visits"], before + 1)


if __name__ == "__main__":
    unittest.main()
