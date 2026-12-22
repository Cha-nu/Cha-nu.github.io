#!/usr/bin/env bash
# 글에 쓴 개수를 다시 센다. 사용: counts.sh <Godot 프로젝트> <언리얼 프로젝트>
GD="$1"; UE="$2"
echo "Godot scripts lines: $(cat "$GD"/scripts/*.gd | wc -l)"
echo "UE source lines:     $(cat "$UE"/Source/ProjectM/*.cpp "$UE"/Source/ProjectM/*.h | wc -l)"
echo "UE source files:     $(ls "$UE"/Source/ProjectM/*.cpp "$UE"/Source/ProjectM/*.h | wc -l)"
echo "export tool lines:   $(wc -l < "$GD"/tools/ue_export.gd)"
echo "imported meshes:     $(ls "$UE"/Content/Morse/Mesh/*.uasset | wc -l)"
echo "data tables (csv):   $(ls "$UE"/MorseData/*.csv | wc -l)"
echo "ui images (png):     $(find "$UE"/MorseData/ui -name '*.png' | wc -l)"
echo "flow screenshots:    $(ls "$UE"/Saved/Screenshots/flow_*.png | wc -l)"
