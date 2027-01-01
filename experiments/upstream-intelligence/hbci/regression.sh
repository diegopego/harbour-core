#!/bin/bash
set -euo pipefail
tool=$(realpath "$(dirname "$0")")
python3 -B "$tool/authority_check.py"
case ${1:-all} in
 check) ;;
 all) exec bash "$tool/../s4-archive-evidence/reproduce.sh" all ;;
 *) exit 2 ;;
esac
