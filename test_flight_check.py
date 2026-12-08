import json
import subprocess
import unittest

from flight_check import flight_check


class FlightCheckTests(unittest.TestCase):
    def test_spam_phrases_and_long_subject(self):
        result = flight_check(
            "<p>Act now. 100% free.</p>",
            "This subject line is definitely longer than forty characters",
            "",
        )
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["spam"]["spamScore"], 30)
        self.assertTrue(result["truncation"]["subject"]["isTruncated"])
        self.assertFalse(result["clipping"]["isClipped"])

    def test_over_clip_limit_fails(self):
        html = "<p>Act now. 100% free. " + ("x" * 110_000) + "</p>"
        result = flight_check(html, "Short", "")
        self.assertEqual(result["status"], "fail")
        self.assertTrue(result["clipping"]["isClipped"])
        self.assertGreater(result["clipping"]["sizeBytes"], 102_400)


class ServerTests(unittest.TestCase):
    def test_stdio_round_trip(self):
        init = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "0"}},
        }
        listing = {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}
        call = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "flight_check",
                "arguments": {"html": "<p>Act now.</p>", "subject": "Hi"},
            },
        }
        raw = "".join(_frame(message) for message in (init, listing, call))
        proc = subprocess.run(
            ["python3", "server.py"],
            input=raw.encode(),
            capture_output=True,
            check=True,
        )
        messages = _parse(proc.stdout)
        self.assertEqual(messages[0]["result"]["serverInfo"]["name"], "mrnewsletter")
        self.assertEqual(messages[1]["result"]["tools"][0]["name"], "flight_check")
        report = json.loads(messages[2]["result"]["content"][0]["text"])
        self.assertEqual(report["spam"]["spamScore"], 15)


def _frame(message: dict) -> str:
    body = json.dumps(message)
    return f"Content-Length: {len(body.encode())}\r\n\r\n{body}"


def _parse(blob: bytes) -> list[dict]:
    messages = []
    index = 0
    while index < len(blob):
        header_end = blob.find(b"\r\n\r\n", index)
        header = blob[index:header_end].decode()
        length = int(header.split(":", 1)[1].strip())
        start = header_end + 4
        messages.append(json.loads(blob[start : start + length]))
        index = start + length
    return messages


if __name__ == "__main__":
    unittest.main()
