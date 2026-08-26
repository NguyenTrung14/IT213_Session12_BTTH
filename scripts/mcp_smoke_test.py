"""End-to-end STDIO smoke test for the packaged MCP server."""

from __future__ import annotations

import json
import queue
import subprocess
import sys
import threading
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
JAR = ROOT / "build" / "libs" / "IT213_Session12_LT-0.0.1-SNAPSHOT.jar"


def main() -> int:
    if not JAR.exists():
        print(f"Missing JAR: {JAR}", file=sys.stderr)
        return 2

    process = subprocess.Popen(
        ["java", "-jar", str(JAR), "--spring.profiles.active=mcp-server,demo"],
        cwd=ROOT,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        bufsize=1,
    )
    messages: queue.Queue[dict] = queue.Queue()

    def read_stdout() -> None:
        assert process.stdout is not None
        for line in process.stdout:
            line = line.strip()
            if line:
                messages.put(json.loads(line))

    threading.Thread(target=read_stdout, daemon=True).start()

    def send(payload: dict) -> None:
        assert process.stdin is not None
        process.stdin.write(json.dumps(payload, ensure_ascii=False) + "\n")
        process.stdin.flush()

    def request(request_id: int, method: str, params: dict | None = None) -> dict:
        payload = {"jsonrpc": "2.0", "id": request_id, "method": method}
        if params is not None:
            payload["params"] = params
        send(payload)
        while True:
            response = messages.get(timeout=30)
            if response.get("id") == request_id:
                if "error" in response:
                    raise RuntimeError(response["error"])
                return response["result"]

    try:
        initialized = request(1, "initialize", {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "it213-smoke-test", "version": "1.0.0"},
        })
        send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        resources = request(2, "resources/list")
        inventory = request(3, "resources/read", {"uri": "books://inventory"})
        tools = request(4, "tools/list")
        report = request(5, "tools/call", {"name": "export_books_report", "arguments": {}})

        print(json.dumps({
            "protocolVersion": initialized.get("protocolVersion"),
            "resources": [item["uri"] for item in resources.get("resources", [])],
            "inventory": inventory,
            "tools": [item["name"] for item in tools.get("tools", [])],
            "report": report,
        }, ensure_ascii=False, indent=2))
        return 0
    finally:
        if process.stdin:
            process.stdin.close()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.terminate()
            process.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
