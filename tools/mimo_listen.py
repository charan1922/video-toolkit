"""Ask the paid MiMo chat model to LISTEN to each clip's audio and describe it as JSON:
singing vs talking, which song, language, quality, best moments with times.

Usage: python -E -P tools/mimo_listen.py <wav_dir> <out.json> [workers=4] ["context: where and what was filmed"]
Key from the repo-root .env (MIMO_API_URL / MIMO_API_KEY / MIMO_API_MODEL); never printed.
Times from the model are hints only - confirm against the audio envelope.
"""
import base64, json, re, subprocess, sys, tempfile, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ENV = Path(__file__).resolve().parent.parent / ".env"
env = {}
for line in ENV.read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.lstrip().startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")

CONTEXT = sys.argv[4] if len(sys.argv) > 4 else "a phone video filmed at a social get-together"
PROMPT = f"""You are listening to the audio track of {CONTEXT}.
Describe what you HEAR. Reply with ONLY a JSON object, no prose:
{{
 "main": "singing" | "speech" | "cheering" | "music_playing" | "mixed" | "quiet",
 "singing": true/false,
 "song_title_guess": "<song name and film/artist if you recognise it, else null>",
 "language": "<language of singing or speech>",
 "singers": "<e.g. one male solo, group chorus, female solo>",
 "instrument": "<e.g. keyboard, guitar, none, background track>",
 "lyrics_heard": "<the lines you hear sung, romanised>",
 "singing_quality": 1-5 (5 = beautiful, in tune, clear),
 "best_moments": [{{"start_s": number, "end_s": number, "what": "<e.g. full chorus, everyone joins, applause, laughter, toast>"}}],
 "mood": "<few words>",
 "summary": "<one sentence>"
}}"""


def ask(wav: Path) -> dict:
    mp3 = Path(tempfile.mkdtemp()) / "a.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-ac", "1", "-ar", "16000", "-b:a", "40k", str(mp3)], check=True)
    body = {"model": env["MIMO_API_MODEL"], "max_tokens": 2048, "messages": [{"role": "user", "content": [
        {"type": "audio", "source": {"type": "base64", "media_type": "audio/mpeg", "data": base64.b64encode(mp3.read_bytes()).decode()}},
        {"type": "text", "text": PROMPT}]}]}
    req = urllib.request.Request(env["MIMO_API_URL"].rstrip("/") + "/v1/messages", data=json.dumps(body).encode(), method="POST",
                                 headers={"content-type": "application/json", "x-api-key": env["MIMO_API_KEY"], "anthropic-version": "2023-06-01"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}", "detail": e.read().decode(errors="replace")[:300]}
    text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
    m = re.search(r"\{.*\}", text, re.S)
    try:
        return json.loads(m.group(0)) if m else {"raw": text}
    except json.JSONDecodeError:
        return {"raw": text}


def main():
    wavs = sorted(Path(sys.argv[1]).glob("*.wav"))
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    out = {}
    with ThreadPoolExecutor(workers) as ex:
        for w, res in zip(wavs, ex.map(ask, wavs)):
            out[w.stem] = res
            print(w.stem, res.get("main"), res.get("singing"), (res.get("song_title_guess") or "")[:40], res.get("error", ""), flush=True)
    Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
