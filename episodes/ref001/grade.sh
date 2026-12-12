#!/usr/bin/env bash
# Apply the reference colour grade + subtitles to a generated clip: grade.sh in.mp4 out.mp4
ffmpeg -y -i "$1" -vf "eq=brightness=-0.05:contrast=1.18:saturation=0.78:gamma=0.82,colorbalance=rs=-0.05:gs=0.02:bs=0.08:rm=-0.02:bm=0.03:rh=0.09:gh=0.03:bh=-0.08,curves=all='0/0 0.2/0.09 0.5/0.36 0.85/0.8 1/0.96',vignette=PI/3.6,ass=$(dirname "$0")/subtitles_reference_style.ass" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy "$2"
