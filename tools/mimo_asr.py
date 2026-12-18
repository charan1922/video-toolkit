"""Transcribe speech with the paid MiMo ASR model (mimo-v2.5-asr), phrase by phrase, with timings.

Usage:  python -I tools/mimo_asr.py <audio-file> <out.json> [--lang auto|en|zh]

How it works: ffmpeg finds the speech phrases (band-passed loudness), each phrase is cut to a small mp3 and sent
to MiMo; the phrase start/end times come from the audio, the text from MiMo.  The key is read from .env
(MIMO_API_KEY, MIMO_API_URL) and is never printed.  Nothing is downloaded; no local model is needed.
Output text is often romanised (Latin letters) for Indian languages - good enough to follow the meaning.
"""
import base64, json, re, subprocess, sys, tempfile, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
env = dict(l.strip().split("=", 1) for l in (ROOT / ".env").read_text(encoding="utf-8").splitlines() if "=" in l and not l.startswith("#"))
g = lambda k: env[k].strip().strip('"')
audio, out = sys.argv[1], sys.argv[2]
lang = sys.argv[sys.argv.index("--lang") + 1] if "--lang" in sys.argv else "auto"
base = g("MIMO_API_URL").rstrip("/").removesuffix("/anthropic") + "/v1"   # the same host/key as the chat model works for ASR


def phrases(path, gap=0.55, min_len=0.9, max_len=9.0):
    tmp = Path(tempfile.mkdtemp()) / "env.txt"
    # run inside the temp dir: a Windows drive colon in file= breaks ffmpeg's filter parser
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(Path(path).resolve()), "-af", "highpass=f=250,lowpass=f=3400,asetnsamples=n=2400,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=env.txt", "-f", "null", "-"], check=True, cwd=tmp.parent)
    v = [-90.0 if m == "-inf" else float(m) for m in re.findall(r"RMS_level=(-?[\d.]+|-inf)", tmp.read_text())]
    dt = 2400 / 48000
    sm = [sum(v[max(0, i - 2):i + 3]) / len(v[max(0, i - 2):i + 3]) for i in range(len(v))]
    thr = sorted(sm)[int(len(sm) * 0.35)]
    runs, on = [], None
    for i, x in enumerate(sm):
        t = i * dt
        if x > thr and on is None: on = t
        if x <= thr and on is not None: runs.append([on, t]); on = None
    if on is not None: runs.append([on, len(sm) * dt])
    merged = []
    for a, b in runs:
        if merged and a - merged[-1][1] < gap and b - merged[-1][0] <= max_len: merged[-1][1] = b
        else: merged.append([a, b])
    return [(max(0, round(a - 0.1, 2)), round(b + 0.1, 2)) for a, b in merged if b - a >= min_len]


result = []
for i, (a, b) in enumerate(phrases(audio)):
    mp3 = Path(tempfile.mkdtemp()) / "p.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", audio, "-ac", "1", "-ar", "16000", "-b:a", "48k", str(mp3)], check=True)
    body = {"model": "mimo-v2.5-asr", "messages": [{"role": "user", "content": [{"type": "input_audio", "input_audio": {"data": "data:audio/mpeg;base64," + base64.b64encode(mp3.read_bytes()).decode()}}]}], "asr_options": {"language": lang}}
    req = urllib.request.Request(base + "/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "api-key": g("MIMO_API_KEY")})
    try:
        text = json.load(urllib.request.urlopen(req, timeout=120))["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        text = f"[HTTP {e.code}]"
    result.append({"start": a, "end": b, "text": text})
    print(f"{a:6.2f}-{b:6.2f}", text.encode("ascii", "replace").decode()[:80], flush=True)
Path(out).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
