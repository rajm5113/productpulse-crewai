"""Screenshot the running Streamlit app, waiting until it actually renders.

Headless Chrome's --screenshot flag fires before Streamlit finishes rendering over its
websocket, so this drives Chrome via the DevTools Protocol: navigate, poll the DOM text
until the expected content appears, then capture a full-page PNG.

Prereqs: the app is already running (e.g. streamlit on http://localhost:8533), and Chrome
is installed. Uses only stdlib + requests + websocket-client (already in the venv).

Usage:
    .venv\\Scripts\\python.exe scripts\\screenshot_app.py <url> <out.png> [wait_text]
Example:
    .venv\\Scripts\\python.exe scripts\\screenshot_app.py "http://localhost:8533/?demo=1" docs/screenshots/app_demo.png "Red-Team Confidence"
"""

from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import time

import requests
from websocket import create_connection

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9222


def main() -> int:
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8533/?demo=1"
    out = sys.argv[2] if len(sys.argv) > 2 else "docs/screenshots/app_demo.png"
    wait_text = sys.argv[3] if len(sys.argv) > 3 else "Red-Team Confidence"

    proc = subprocess.Popen(
        [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
         f"--remote-debugging-port={PORT}", "--remote-allow-origins=*",
         "--window-size=1500,3000", "about:blank"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        targets = None
        for _ in range(40):
            try:
                targets = requests.get(f"http://127.0.0.1:{PORT}/json", timeout=2).json()
                if targets:
                    break
            except Exception:  # noqa: BLE001
                time.sleep(0.25)
        page = next(t for t in targets if t.get("type") == "page")
        ws = create_connection(page["webSocketDebuggerUrl"], max_size=None)

        counter = {"id": 0}

        def cmd(method, params=None):
            counter["id"] += 1
            mid = counter["id"]
            ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
            while True:
                msg = json.loads(ws.recv())
                if msg.get("id") == mid:
                    return msg

        cmd("Page.enable")
        cmd("Page.navigate", {"url": url})

        rendered = False
        for _ in range(60):  # up to ~30s
            time.sleep(0.5)
            r = cmd("Runtime.evaluate", {"expression": "document.body.innerText", "returnByValue": True})
            text = (r.get("result", {}).get("result", {}).get("value") or "")
            if wait_text in text:
                rendered = True
                break
        time.sleep(1.5)  # let fonts/tables settle

        shot = cmd("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": True, "fromSurface": True})
        data = shot["result"]["data"]
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        with open(out, "wb") as fh:
            fh.write(base64.b64decode(data))
        status = "OK" if rendered else f"WARN(content '{wait_text}' not detected)"
        print(f"{status} -> {out} ({os.path.getsize(out)} bytes)")
        return 0 if rendered else 1
    finally:
        proc.terminate()


if __name__ == "__main__":
    raise SystemExit(main())
