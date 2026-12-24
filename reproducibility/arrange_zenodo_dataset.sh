#!/usr/bin/env bash
# Arrange the extracted Zenodo dataset (doi:10.5281/zenodo.25584948) into the run-directory
# layout used by `make audit-full` and `make analyse`, using symbolic links (no copies).
#
#   usage: reproducibility/arrange_zenodo_dataset.sh <extracted_dataset_dir> <run_dir>
#
# <extracted_dataset_dir> holds forcing/, outputs/ (and optionally calibration/, evaluation/,
# configuration/) after `tar -xzf` of the dataset archives. <run_dir> is created.
set -euo pipefail
src=$(cd "$1" && pwd); mkdir -p "$2"; run=$(cd "$2" && pwd)
link() {  # link every file of the listed dataset folders into $run/$1
  local dest="$run/$1"; shift; mkdir -p "$dest"
  for d in "$@"; do
    [ -d "$src/$d" ] || { echo "missing: $src/$d" >&2; exit 1; }
    for f in "$src/$d"/*; do ln -sfn "$f" "$dest/$(basename "$f")"; done
  done
}
link met      forcing/MY-LHP
link met_mms  forcing/US-MMS forcing/US-MMS_persistence
link met_s5   forcing/GF-Guy forcing/FR-Pue forcing/FI-Hyy
link out      outputs/MY-LHP
link out_mms  outputs/US-MMS
[ -d "$src/outputs/US-MMS_persistence" ] && link out_mms outputs/US-MMS_persistence
link out_s5   outputs/GF-Guy outputs/FR-Pue outputs/FI-Hyy
for d in met met_mms met_s5 out out_mms out_s5; do printf '%-8s %5d files\n' "$d" "$(ls "$run/$d" | wc -l)"; done
