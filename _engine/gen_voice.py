#!/usr/bin/env python3
"""Voz Barbara (ElevenLabs eleven-v3 via fal.ai). Uso: FAL_KEY=... gen_voice.py <tipo> [ids...]. A chave vem so da env."""
import json, os, subprocess, sys, urllib.request, urllib.error
from pathlib import Path
R = Path(__file__).resolve().parent.parent / sys.argv[1]
S = json.loads((R / "audio/script.json").read_text())
key = os.environ["FAL_KEY"]; want = set(sys.argv[2:]); chars = 0
(R / "audio/raw").mkdir(exist_ok=True); (R / "audio/vo").mkdir(exist_ok=True)
for sc in S["scenes"]:
    for ln in sc["lines"]:
        wav = R / "audio/vo" / f'{ln["out"]}.wav'
        if (want and ln["out"] not in want) or (not want and wav.exists()): continue
        body = json.dumps({"text": ln["text"], "voice": S["voice"], "language_code": S["language_code"], "stability": S["stability"]}).encode()
        rq = urllib.request.Request("https://fal.run/" + S["model"], data=body, headers={"Authorization": "Key " + key, "Content-Type": "application/json"})
        try: d = json.loads(urllib.request.urlopen(rq, timeout=240).read())
        except urllib.error.HTTPError as e: print("HTTP", e.code, ln["out"], e.read().decode()[:300]); sys.exit(2)
        mp3 = R / "audio/raw" / f'{ln["out"]}.mp3'; urllib.request.urlretrieve(d["audio"]["url"], mp3)
        af = "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse"
        if S.get("atempo", 1.0) != 1.0: af = f"atempo={S['atempo']}," + af
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-af", af, "-ar", "48000", "-ac", "1", str(wav)], check=True)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)]))
        chars += len(ln["text"]); print(ln["out"], round(dur, 2), flush=True)
print("chars", chars)
