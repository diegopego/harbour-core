#!/usr/bin/env bash
set -euo pipefail
run=$(realpath "$1")
serena=$(command -v "$2")
serena_python=$(command -v "$3")
clangd=$(command -v "$4")
kit=$(cd "$(dirname "$0")" && pwd)
export SERENA_HOME="$run/serena-home" XDG_CACHE_HOME="$run/cache" SERENA_USAGE_REPORTING=false
mkdir -p "$SERENA_HOME" "$run/source/.serena/memories"
cp "$kit/serena-global.yml" "$SERENA_HOME/serena_config.yml"
cp "$kit/serena-project.yml" "$run/source/.serena/project.yml"
printf '\nls_specific_settings:\n  cpp:\n    ls_path: "%s"\n' "$clangd" >> "$run/source/.serena/project.yml"
printf '# Prova de memória local\n\nMarcador SPIKE-01.\n' > "$run/source/.serena/memories/spike-proof.md"
fmt='wall=%e user=%U sys=%S peak_rss_kib=%M exit=%x'
cd "$run/source"
/usr/bin/time -o "$run/results/serena-tools.time" -f "$fmt" \
  "$serena_python" "$kit/serena_tools.py" "$PWD" "$run/results/serena-tools.json" \
  > "$run/serena-tools.log" 2>&1
if [[ ${SPIKE_TRY_MCP:-0} == 1 ]]; then
    /usr/bin/time -o "$run/results/serena-mcp.time" -f "$fmt" \
      python3 "$kit/mcp_probe.py" "$PWD" "$serena" "$run/results/serena-mcp.json"
fi
"$serena_python" - "$run/source/.serena/project.yml" <<'PY'
from pathlib import Path
import sys
import yaml
p = Path(sys.argv[1])
config = yaml.safe_load(p.read_text())
config["ignore_all_files_in_gitignore"] = False
config["ignored_paths"] = [v for v in config["ignored_paths"] if v != "**/obj/**"]
p.write_text(yaml.safe_dump(config, sort_keys=False))
PY
SPIKE_TUNED=1 /usr/bin/time -o "$run/results/serena-tuned.time" -f "$fmt" \
  "$serena_python" "$kit/serena_tools.py" "$PWD" "$run/results/serena-tuned.json" \
  > "$run/serena-tuned.log" 2>&1
python3 "$kit/summarize.py" "$run/results" > "$run/results/summary.json"
