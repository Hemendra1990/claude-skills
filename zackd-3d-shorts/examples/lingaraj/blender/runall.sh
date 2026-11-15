#!/bin/bash
# runall.sh Name Name ... : build + turnaround for several characters, then one contact sheet per kind
cd /Users/hemendra/lingaraj-short/blender
for n in "$@"; do ./run.sh $n; done 2>&1 | grep -v "^Blender\|^$\|Info:"
