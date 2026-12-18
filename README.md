# Video toolkit

Make beat-synced photo-and-video reels as code. The video is built with [Remotion](https://www.remotion.dev)
(React + TypeScript), and a set of small scripts handle media prep, beat finding, audio clean-up and review sheets.

The repo ships with **no personal media**. A demo reel with placeholder pictures and a synthetic loop plays
out of the box, so you can see how it works before you add your own photos, clips and music.

## Get it

```
git clone https://github.com/charan1922/video-toolkit.git
cd video-toolkit
```

## What you need

| Tool | Why | Check |
|---|---|---|
| Node.js 20+ | runs Remotion | `node -v` |
| FFmpeg on your PATH | media prep, audio clean-up, loudness checks | `ffmpeg -version` |
| Python 3.11+ with `pillow numpy scipy` | the helper scripts (`matplotlib` for `plot_energy.py`, `pillow-heif` for HEIC photos) | `python -c "import PIL, numpy, scipy"` |
| Git (Git for Windows includes Git Bash) | clone the repo; `tools/*.sh` run in Git Bash on Windows | `git --version` |
| Podman or Docker (optional) | `tools/beats` (librosa) and `tools/whisper` (faster-whisper) containers | `podman -v` |
| uv (optional) | runs yt-dlp with `uvx` without installing it | `uvx --version` |
| A MiMo API key (optional) | the `tools/mimo_*.py` scripts only | see "Paid service" below |

No GPU is needed. A 1-minute 1080x1920 reel takes roughly 10-15 minutes to render on a laptop; 16 GB of RAM
and about 20 GB of free disk are comfortable. Developed and tested on Windows 11.

**If you need IT to approve installs:** Node.js, Git, Python and FFmpeg are the required ones (their installers usually
need admin rights). The first `npm ci` needs access to the npm registry, and the first render downloads a headless Chrome
(about 100 MB) from Google's Chrome download host. If that is blocked, point Remotion at an installed Chrome with
`--browser-executable`. Python only matters for the helper scripts: the demo reel runs without it.
Nothing here needs ChatGPT or any other account.

## Try it

```
cd video
npm ci
npm run studio        # live preview at http://localhost:3999, composition "Template-Reel"
npm run render        # writes ../output/template-reel.mp4
npm run check         # type-check
```

Port 3999 is used so it does not clash with other dev servers on 3000.

## Make your own reel

1. **Prepare your media.** Put your photos and clips in any folder, then
   `bash tools/prep_media.sh <that-folder>`. This writes upright, short-GOP H.264 clips (1080 px short side) and
   photos (long side at most 2160 px) to `video/public/media/`, which git ignores. Keep the job count low
   (the default is 2): many parallel 4K encodes will overload a laptop. HEIC photos: `python tools/heic_to_jpg.py <in> <out>` first.
2. **Look at what you have.** `python tools/folder_sheet.py out.jpg <folder>` and `python tools/clip_sheet.py <clips> out.jpg`
   make labelled contact sheets, so you can pick shots by eye.
3. **Find the beat.** `python tools/beat_grid.py song.wav grid.json [start_s end_s]` gives the tempo and the time of the
   first beat. Put both in `beats` in the spec. (`tools/beats` does a fuller librosa analysis in a container.)
4. **Edit the spec.** Everything about a reel is in `video/src/template/spec.ts`: titles, music, and the list of shots with
   their lengths in beats. Cuts always land on a beat.
5. **Preview and render** with the commands above. Register more reels by copying the `DEMO` spec and adding one
   `<Composition>` line in `video/src/Root.tsx`.

### Voices over the music

Clips of people speaking or singing can sit over the song, which ducks smoothly under them and comes back after.
Clean and level-match each piece with `bash tools/vox_clean.sh segments.txt`, then list it under `vox` in the spec
(`src`, `atBeat`, `beats`). Voices crossfade across the cuts, and the music fades back up after each one.

## The building blocks (`video/src/kit/`)

| Piece | What it does |
|---|---|
| `Photo` | A photo shown **whole** (never cropped) over its own blurred backdrop, with a slow drift |
| `Stack` | Two landscape photos in one portrait frame; the second slides in |
| `Clip` | A video clip; portrait fills the frame, landscape sits whole over a blurred copy |
| `DualView` | A landscape clip told twice: the whole room on top, a centred close-up below |
| `Enter` | Entry moves: `rise`, `zoom`, `slideL`, `slideR`, `iris`. They start slightly early and land exactly on the beat |
| `ScriptTitle`, `CapsLine`, `Rule`, `LowerThird` | Titles that stay inside the frame (they auto-shrink to the safe width) |
| `Snow`, `Bokeh`, `Grain`, `Vignette`, `Flare` | Atmosphere layers |
| `theme.ts`, `beat.ts` | Palette and picture grade, and the beat/time helpers |

## Scripts (`tools/`)

| Script | Use |
|---|---|
| `prep_media.sh` | Make web-friendly clips, photos and 16 kHz audio from your raw files |
| `vox_clean.sh` | High-pass, denoise and loudness-match short voice segments (-13 LUFS) |
| `beat_grid.py` | Tempo, first-beat time and a per-second loudness curve for a song, using numpy only |
| `make_demo_media.py` | Re-make the placeholder demo media |
| `make_sfx.py` | Synthesise boom / braam / whoosh / riser sound effects (no samples, nothing to license) |
| `folder_sheet.py`, `contact_sheet.py`, `card_sheet.py`, `clip_sheet.py` | Labelled contact sheets for reviewing photos and clips |
| `plot_energy.py` | Plot song energy to pick sections |
| `stills.mjs` | Render many stills of one composition in one go (`node tools/stills.mjs <id> <outDir> <scale> <sec>...`) |
| `heic_to_jpg.py` | HEIC (iPhone) to JPG |
| `mimo_listen.py`, `mimo_asr.py`, `mimo_count.py`, `mimo_tts.py` | Paid MiMo AI: describe what a clip's audio contains, transcribe speech, count people in photos, make a narrator voice |
| `beats/`, `whisper/` | Container recipes for librosa beat analysis and faster-whisper transcription |
| `realesrgan/` | Notes for the Real-ESRGAN photo upscaler (download the binary yourself) |
| `sync_skills.sh` | Copy `.claude/skills` to `.agents/skills` so Claude Code and Codex see the same skills |

### Paid service: MiMo

The `mimo_*.py` scripts call the Xiaomi MiMo API, which costs money and sends audio or photos to that service.
Each person must use their **own** key: copy `.env.example` to `.env` and fill it in. `.env` is git-ignored.
Never commit or paste the key. Nothing else in the toolkit calls an outside service.

## Finishing a reel

- Photos are shown whole. Never crop a head off at the frame edge.
- Check titles at full size: nothing may touch or pass the frame edge.
- Remotion's H.264 output can be flagged as full-range video, which some players show washed out. Re-encode once for sharing:
  `ffmpeg -i raw.mp4 -vf "scale=in_range=full:out_range=tv,format=yuv420p" -c:v libx264 -crf 19 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart final.mp4`
- Measure the sound, with `ffmpeg -i final.mp4 -af ebur128=peak=true -f null -`. About -14 to -12 LUFS with peaks under -1 dBFS suits phones.
- Look at frames decoded from the final file, not only from the preview.
- If you use a commercial song, check whether you may share the result where you plan to post it.

## Software used, and how to use each

Everything below was used to make real reels with this toolkit. Tested versions: Node 24.23, Python 3.14,
FFmpeg 9.0.1, Podman 6.0.2, uv 0.11.17, Remotion 4.0.549, on Windows 11. Commands are for PowerShell from the repo root
unless they say otherwise.

### Video
| Software | Used for |
|---|---|
| **Remotion 4.0.549** | Builds every video as code (React + TypeScript): timing, effects, fonts, rendering. |
| Remotion add-ons | `@remotion/media` (video and audio playback), `@remotion/effects` (grading, grain, light leaks), `@remotion/google-fonts`, `@remotion/transitions`, `@remotion/media-utils`. |
| **React 19, TypeScript, esbuild** | The app itself, plus the type checker (`npm run check`). |
| **Chrome Headless Shell** | Remotion draws each frame in it. It is downloaded automatically on the first render. |
| **FFmpeg** | Remotion bundles its own copy for rendering. The scripts need FFmpeg on your PATH, for prep, clean-up and the final re-encode. |

### Music and sound
| Software | Used for | How |
|---|---|---|
| **librosa** (in a container) | Beat times, tempo, an energy curve, the loudest 30 s window, and the musical key of a song | See "Beat analysis with librosa" below |
| **numpy + scipy** | `beat_grid.py`, a no-container tempo and first-beat finder. `make_sfx.py` synthesises sound effects and `make_demo_media.py` makes the demo loop. | `python tools/beat_grid.py song.wav grid.json 170 280` |
| **FFmpeg audio filters** | `loudnorm` (level-match voices), `afftdn` (denoise), `highpass`, `alimiter` (stop clipping), `ebur128` (measure loudness) | used inside `vox_clean.sh`; see "Finishing a reel" |
| **yt-dlp** | Download the audio of a song you are allowed to use | `uvx yt-dlp -x --audio-format wav -o "music/%(title)s.%(ext)s" <url>` |
| **faster-whisper** (in a container) | Offline speech-to-text with word timings, for captions or syncing cuts to words | See "Transcription with faster-whisper" below |

### Photos
| Software | Used for | How |
|---|---|---|
| **Pillow + numpy** | Contact sheets, resizing, demo pictures | the `*_sheet.py` scripts |
| **pillow-heif** | Opens iPhone HEIC photos | `pip install pillow-heif`, then `python tools/heic_to_jpg.py <in> <out>` |
| **Real-ESRGAN** (`realesrgan-ncnn-vulkan`) | AI 4x upscaling of old or low-resolution photos, offline. It needs a GPU with Vulkan support. | Download the Windows zip from https://github.com/xinntao/Real-ESRGAN/releases and unzip the exe and `models/` into `tools/realesrgan/` (git ignores them). Then run `tools\realesrgan\realesrgan-ncnn-vulkan.exe -i old.jpg -o big.png -n realesrgan-x4plus` |

### Containers
**Podman** (or Docker: swap the word `podman` for `docker`) runs librosa and faster-whisper in sealed containers,
so nothing gets installed on your PC. Building each image the first time downloads a Python base image, a few hundred MB.

#### Beat analysis with librosa
```
podman build -t beats tools/beats
# every audio file in the folder gets a <name>.beats.json next to it (tempo, beat times, energy per second, best 30 s)
podman run --rm -v "${PWD}\tools\beats:/work" -v "${PWD}\music:/music" beats analyze.py /music
# musical key of one song (optionally of a part of it: start and length in seconds)
podman run --rm -v "${PWD}\tools\beats:/work" -v "${PWD}\music:/music" beats key.py /music/song.wav 30 60
# plot the energy curves of every analysed song into one PNG, to pick the section to use
python tools/plot_energy.py music
```

#### Transcription with faster-whisper
```
podman build -t whisper tools/whisper
podman run --rm -v "${PWD}:/work" -v "${PWD}\tools\whisper_cache:/models" whisper /work/talk.wav /work/talk.json large-v3 en
```
The first run downloads the model into `tools/whisper_cache/` (`large-v3` is about 3 GB; `small` is much quicker).
The language is optional: leave it off to auto-detect.

### AI service (optional, paid): Xiaomi MiMo
| Model | Script | Used for |
|---|---|---|
| `mimo-v2.6` (chat, takes audio and images) | `mimo_listen.py`, `mimo_count.py` | It listens to each clip and says whether it has singing or talking, which song it is, and where the best moments are. It also counts the people in photos. |
| `mimo-v2.5-asr` | `mimo_asr.py` | Transcribes speech, phrase by phrase, with timings. It is good on speech and poor on singing. |
| `mimo-v2.5-tts`, `-voicedesign`, `-voiceclone` | `mimo_tts.py` | Narrator voice-over, one wav per line |

Times the model gives are hints: confirm them against the audio. Setup is in "Paid service: MiMo" below.

### Left out on purpose
The original project also had scripts tied to its own photos and songs: a photo list with crop boxes,
per-photo card copies, a check that every photo is used once, a fixed render list, and three original music scores
synthesised for specific films. They were removed with the personal media. Ask if you want a generic version of any of them.

## AI assistant skills: Claude Code and Codex

Instruction packs that help an AI coding assistant drive this project. They are optional: the toolkit runs without them.
The same 46 skills are kept in two folders, so they work with no setup in either tool:

| Folder | Read by |
|---|---|
| `.claude/skills/` | [Claude Code](https://claude.com/claude-code) |
| `.agents/skills/` | [OpenAI Codex](https://developers.openai.com/codex/skills) |

They include the Remotion set (`remotion-best-practices`, `remotion-render`, ...), `three-best-practices`, the HyperFrames set,
`make-the-film`, and `mimo-asr` / `mimo-tts`. Open the repo folder in either tool and they are picked up (restart the tool if it
was already open).

**Editing a skill:** change it in `.claude/skills/`, then run `bash tools/sync_skills.sh` to copy it to `.agents/skills/`,
and commit both folders.

Most skills are third-party packs and keep their own licences; check them before you redistribute this repo outside the company.
