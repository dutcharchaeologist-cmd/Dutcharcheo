#!/bin/bash
# Eindmontage: HyperFrames-render + vintage look (FFmpeg) + audiomix -> deliver/*.mp4
# Gebruik: edit/finish.sh render/graphics_v1.mp4 deliver/The-Ship-in-the-Dike_v1.mp4
set -e
cd "$(dirname "$0")/.."
IN=${1:-render/graphics_v1.mp4}; OUT=${2:-deliver/The-Ship-in-the-Dike.mp4}
mkdir -p "$(dirname "$OUT")"
ffmpeg -v error -stats -y -i "$IN" -i audio/mix_final.wav -filter_complex "
[0:v]format=yuv420p,
 eq=contrast=1.03:saturation=0.85:gamma=1.04,
 colorbalance=rs=0.035:gs=0.012:bs=-0.04:rm=0.025:bm=-0.03:rh=0.02:bh=-0.02,
 eq=brightness='0.007*sin(2*PI*t*1.7)+0.005*sin(2*PI*t*7.3)':eval=frame,
 noise=c0s=6:c0f=t+u:c1s=2:c2s=2,
 vignette=angle=PI/8:mode=forward,
 format=yuv420p[v]" \
 -map "[v]" -map 1:a -r 24 -c:v libx264 -preset slow -crf 18 -profile:v high -pix_fmt yuv420p \
 -c:a aac -b:a 256k -ar 48000 -ac 2 -movflags +faststart -shortest "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels -show_entries format=duration,size -of compact "$OUT"
