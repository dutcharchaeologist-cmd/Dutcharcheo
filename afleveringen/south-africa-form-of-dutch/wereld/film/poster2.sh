#!/bin/bash
# poster2.sh UIT AZ namen... : maximaal zes personages naast elkaar, van top tot teen
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); U=$1; A=$2; shift 2; N=$#; L=$(for n in "$@"; do printf '../mensv/%s,' $n; done | sed 's/,$//')
rm -rf ps/$U; mkdir -p ps; timeout 170 node render.js kijkmens ps/$U 0 1920 "L=$L&h=.50&d=2.3&az=$A&st=$(awk -v n=$N 'BEGIN{print 2.0/n}')&fov=30&ap=1&lt=1.35&dr=${DR:-0}" > ps/$U.log 2>&1; ls ps/$U/00000.jpg
