"""Narration with the paid MiMo TTS models: one wav per line, so each line can be placed on its shot.

    python -I tools/mimo_tts.py <lines.json> <outdir> [--model mimo-v2.5-tts-voicedesign] [--voice "<description>"]

lines.json: [{"id": "gate", "text": "Everyone comes to a fair, looking for something."}, ...]
Writes <outdir>/<id>.wav (24 kHz mono) and <outdir>/durations.json. The key is read from .env (never printed).
Model ids come from GET <base>/v1/models: mimo-v2.5-tts, mimo-v2.5-tts-voicedesign, mimo-v2.5-tts-voiceclone.
Format (verified): POST /v1/chat/completions, messages = [user: voice/style description, assistant: the text to speak],
audio = {"format": "wav"}; the audio comes back base64 in choices[0].message.audio.data.
"""
import base64, json, sys, time, urllib.error, urllib.request, wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
env = dict(l.strip().split("=", 1) for l in (ROOT / ".env").read_text(encoding="utf-8").splitlines() if "=" in l and not l.startswith("#"))
g = lambda k: env[k].strip().strip('"')
base = g("MIMO_API_URL").rstrip("/").removesuffix("/anthropic") + "/v1"

args = sys.argv[1:]
opt = lambda name, default: args[args.index(name) + 1] if name in args else default
lines = json.loads(Path(args[0]).read_text(encoding="utf-8"))
out = Path(args[1]); out.mkdir(parents=True, exist_ok=True)
model = opt("--model", "mimo-v2.5-tts-voicedesign")
voice = opt("--voice", "A warm, calm narrator with a clear voice, unhurried, with gentle pauses.")


def tighten(path, thr_db=-42.0, keep=0.32, pad=0.06):
    """Trim leading/trailing silence and cap every internal pause at `keep` seconds (the model pads its output)."""
    with wave.open(str(path)) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)
    hop = int(sr * 0.01)
    n = len(x) // hop
    rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1)) / 32768 + 1e-9
    loud = 20 * np.log10(rms) > thr_db
    idx = np.flatnonzero(loud)
    if len(idx) == 0:
        return
    a, b = max(0, idx[0] - int(pad / 0.01)), min(n, idx[-1] + 1 + int(pad / 0.01))
    out, run = [], 0
    for i in range(a, b):
        if loud[i]:
            run = 0
        else:
            run += 1
            if run * 0.01 > keep:
                continue
        out.append(x[i * hop:(i + 1) * hop])
    y = np.concatenate(out)
    fade = min(len(y) // 4, int(0.02 * sr))
    y[:fade] *= np.linspace(0, 1, fade); y[-fade:] *= np.linspace(1, 0, fade)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.astype("<i2").tobytes())

durs = {}
for ln in lines:
    body = {"model": model, "messages": [{"role": "user", "content": voice}, {"role": "assistant", "content": ln["text"]}], "audio": {"format": "wav"}}
    for attempt in range(3):
        req = urllib.request.Request(base + "/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "api-key": g("MIMO_API_KEY")})
        try:
            m = json.load(urllib.request.urlopen(req, timeout=180))["choices"][0]["message"]
            data = base64.b64decode(m["audio"]["data"])
            break
        except urllib.error.HTTPError as e:
            print(ln["id"], "HTTP", e.code, e.read()[:200].decode("utf-8", "replace")); data = None; time.sleep(2)
        except Exception as e:
            print(ln["id"], "ERR", type(e).__name__, str(e)[:150]); data = None; time.sleep(2)
    if not data:
        sys.exit(f"failed: {ln['id']}")
    p = out / f"{ln['id']}.wav"; p.write_bytes(data)
    if "--raw" not in args: tighten(p)
    with wave.open(str(p)) as w: durs[ln["id"]] = round(w.getnframes() / w.getframerate(), 3)
    print(f"{ln['id']:10s} {durs[ln['id']]:5.2f}s  {ln['text']}")
(out / "durations.json").write_text(json.dumps(durs, indent=1), encoding="utf-8")
