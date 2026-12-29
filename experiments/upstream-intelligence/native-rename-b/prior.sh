#!/usr/bin/env bash
set -euo pipefail
t=$1
lab=$(realpath "$(dirname "$0")")
tool=$(realpath "$lab/../hbci")
for package in prior base; do
    dir=$t/$package-tests
    mkdir "$dir"
    bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --bind "$dir" "$dir" \
      --ro-bind "$t/$package-package/install.py" "$tool/install.py" \
      --ro-bind "$t/$package-package/hbci_runtime" "$tool/hbci_runtime" \
      bash "$lab/classes.sh" "$dir" &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
