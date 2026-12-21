#!/bin/bash
# Audiomix: stem (+0,5 s), muziek (gedukt op stem), ambience, effecten -> loudnorm -15 LUFS / -1.5 dBTP
set -e
cd "$(dirname "$0")/.."
S=audio/stems
ffmpeg -v error -y -i audio/vo_master.wav -i $S/music.wav -i $S/amb.wav -i $S/sfx.wav -filter_complex "
[0:a]adelay=500|500,aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=70,acompressor=threshold=0.125:ratio=2.5:attack=8:release=120:makeup=1.3,asplit=2[vo][key];
[1:a]volume=-3dB[mus];
[key]apad[keyp];
[mus][keyp]sidechaincompress=threshold=0.02:ratio=8:attack=25:release=450:makeup=1[musd];
[2:a]volume=-2dB[amb];
[3:a]volume=-4dB[fx];
[vo][musd][amb][fx]amix=inputs=4:normalize=0:duration=longest,apad=whole_dur=$(python3 -c "import json;print(json.load(open('$S/timeline.json'))['film_end'])")[m]" \
 -map "[m]" -ar 48000 -c:a pcm_s24le audio/mix_pre.wav
# twee-pass loudnorm
J=$(ffmpeg -v info -i audio/mix_pre.wav -af loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
MI=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['input_i'],d['input_tp'],d['input_lra'],d['input_thresh'],d['target_offset'])")
read I TP LRA TH OFF <<< "$MI"
ffmpeg -v error -y -i audio/mix_pre.wav -af "loudnorm=I=-15:TP=-1.5:LRA=11:measured_I=$I:measured_TP=$TP:measured_LRA=$LRA:measured_thresh=$TH:offset=$OFF:linear=true,aresample=48000" -c:a pcm_s24le audio/mix_final.wav
ffmpeg -v info -i audio/mix_final.wav -af ebur128=peak=true -f null - 2>&1 | grep -A12 "Summary" | grep -E "I:|LRA:|Peak:"
