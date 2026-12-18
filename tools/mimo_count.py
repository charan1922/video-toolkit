"""Ask MiMo (vision) how many people are in each photo — a cross-check for shot ordering.

Usage: python mimo_count.py <cards_dir> <out_json>
Uses MIMO_API_URL (Anthropic-compatible) / MIMO_API_KEY / MIMO_API_MODEL from the .env file in the repo root (copy .env.example).
The key is never printed.
"""
import base64
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ENV = Path(__file__).resolve().parent.parent / ".env"
PROMPT = (
    "Count every person visible in this photo, including people partly visible or in the background. "
    "Reply with only one integer."
)


def load_env() -> dict:
    env = {}
    for line in ENV.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def ask(env: dict, img: Path) -> str:
    body = {
        "model": env["MIMO_API_MODEL"],
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": [
            {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(img.read_bytes()).decode()}},
            {"type": "text", "text": PROMPT},
        ]}],
    }
    req = urllib.request.Request(env["MIMO_API_URL"].rstrip("/") + "/v1/messages", data=json.dumps(body).encode(), method="POST", headers={
        "content-type": "application/json",
        "x-api-key": env["MIMO_API_KEY"],
        "anthropic-version": "2023-06-01",
    })
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.load(r)
    return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")


def main() -> None:
    env = load_env()
    out = {}
    for img in sorted(Path(sys.argv[1]).glob("*.jpg")):
        try:
            text = ask(env, img)
            m = re.findall(r"\d+", text)
            out[img.stem] = int(m[-1]) if m else None
        except urllib.error.HTTPError as e:
            out[img.stem] = None
            print(img.stem, "HTTP", e.code, e.read().decode(errors="replace")[:300], flush=True)
            if e.code in (401, 403, 404):
                break
        print(img.stem, out[img.stem], flush=True)
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
