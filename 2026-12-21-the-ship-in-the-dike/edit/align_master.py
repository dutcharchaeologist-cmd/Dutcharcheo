#!/usr/bin/env python3
"""Woord-tijdcodes van vo_master.wav met faster-whisper small.en (lokaal)."""
import json,subprocess,numpy as np,sys
from faster_whisper import WhisperModel
src=sys.argv[1]; out=sys.argv[2]
raw=subprocess.run(["ffmpeg","-v","error","-i",src,"-f","s16le","-ac","1","-ar","16000","-"],capture_output=True).stdout
a=np.frombuffer(raw,np.int16).astype(np.float32)/32768
m=WhisperModel("small.en",device="cpu",compute_type="int8")
segs,_=m.transcribe(a,word_timestamps=True,beam_size=5)
words=[[round(w.start,3),round(w.end,3),w.word.strip()] for s in segs for w in s.words]
json.dump(words,open(out,"w")); print(len(words))
