import json, pathlib
from faster_whisper import WhisperModel
P = pathlib.Path(__file__).parent
model = WhisperModel(str(P/".whisper-base"), device="cpu", compute_type="int8")
import wave as _w, numpy as _np
_wf=_w.open(str(P/"audio_16k.wav")); _x=_np.frombuffer(_wf.readframes(_wf.getnframes()),dtype=_np.int16).astype(_np.float32)/32768.0
segs, info = model.transcribe(_x, word_timestamps=True, language="en")
out = {"language": info.language, "segments": []}
for s in segs:
    words = [{"word": w.word, "start": round(w.start,3), "end": round(w.end,3), "prob": round(w.probability,3)} for w in (s.words or [])]
    out["segments"].append({"start": round(s.start,3), "end": round(s.end,3), "text": s.text, "words": words})
    print(f"[{s.start:5.2f}-{s.end:5.2f}] {s.text}")
json.dump(out, open(P/"transcript.json","w"), indent=1)
nw = sum(len(s["words"]) for s in out["segments"])
print(f"segments={len(out['segments'])} words={nw}")
