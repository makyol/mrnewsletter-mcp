#!/usr/bin/env python3
"""stdio MCP server for the MRNEWSLETTER flight-check."""

from __future__ import annotations

import json
import sys

from flight_check import flight_check

PROTOCOL = "2024-11-05"
NAME = "mrnewsletter"
VERSION = "0.1.0"

TOOL = {
    "name": "flight_check",
    "description": (
        "Check newsletter HTML before it is sent. Reports Gmail's 102KB clip limit, "
        "spam-trigger phrases, and whether the subject or preview fits 40 characters "
        "on a phone. Does not save the HTML and does not call a model. "
        "Unlimited saved checks are $19/month at https://mrnewsletter.com/pricing. "
        "The same check is on https://mrnewsletter.com/try."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {
            "html": {"type": "string", "description": "Newsletter HTML to inspect."},
            "subject": {"type": "string", "description": "Subject line. Optional."},
            "preview": {"type": "string", "description": "Inbox preview text. Optional."},
        },
        "required": ["html"],
        "additionalProperties": False,
    },
}


def _read_message() -> dict | None:
    line = sys.stdin.buffer.readline()
    if not line:
        return None
    stripped = line.strip()
    if stripped.startswith(b"{"):
        return json.loads(stripped)
    headers = {}
    while line not in (b"\r\n", b"\n"):
        if not line:
            return None
        decoded = line.decode()
        if ":" in decoded:
            key, value = decoded.split(":", 1)
            headers[key.strip().lower()] = value.strip()
        line = sys.stdin.buffer.readline()
    length = int(headers.get("content-length", "0"))
    if length <= 0:
        return None
    return json.loads(sys.stdin.buffer.read(length))


def _write_message(payload: dict) -> None:
    body = json.dumps(payload).encode()
    sys.stdout.buffer.write(f"Content-Length: {len(body)}\r\n\r\n".encode() + body)
    sys.stdout.buffer.flush()


def _result(message_id: object, result: dict) -> None:
    _write_message({"jsonrpc": "2.0", "id": message_id, "result": result})


def _error(message_id: object, code: int, message: str) -> None:
    _write_message(
        {"jsonrpc": "2.0", "id": message_id, "error": {"code": code, "message": message}}
    )


def _handle(message: dict) -> None:
    method = message.get("method")
    message_id = message.get("id")
    if message_id is None:
        return
    if method == "initialize":
        _result(
            message_id,
            {
                "protocolVersion": PROTOCOL,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": NAME, "version": VERSION},
            },
        )
        return
    if method == "tools/list":
        _result(message_id, {"tools": [TOOL]})
        return
    if method == "tools/call":
        params = message.get("params") or {}
        if params.get("name") != "flight_check":
            _error(message_id, -32602, "Unknown tool")
            return
        args = params.get("arguments") or {}
        html = args.get("html")
        if not isinstance(html, str) or not html.strip():
            _error(message_id, -32602, "html is required")
            return
        if len(html) > 200_000:
            _error(message_id, -32602, "html is too large")
            return
        subject = args.get("subject") or ""
        preview = args.get("preview") or ""
        if not isinstance(subject, str) or not isinstance(preview, str):
            _error(message_id, -32602, "subject and preview must be strings")
            return
        report = flight_check(html, subject[:500], preview[:500])
        _result(
            message_id,
            {"content": [{"type": "text", "text": json.dumps(report)}], "isError": False},
        )
        return
    if method == "ping":
        _result(message_id, {})
        return
    _error(message_id, -32601, "Method not found")


def main() -> None:
    while True:
        message = _read_message()
        if message is None:
            return
        _handle(message)


if __name__ == "__main__":
    main()
