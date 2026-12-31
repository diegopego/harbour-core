#!/bin/bash
set -eu
d=$1
tool=$2
shift 2
real=$(realpath "/usr/bin/$tool")
dir="$d/noise-$tool"
mkdir "$dir"
touch "$dir/$tool"
cat >"$dir/wrap" <<SCRIPT
#!/bin/bash
(exec -a "/usr/bin/$tool" "$dir/$tool" "\$@") >"$dir/messages" 2>&1
status=\$?
echo "$tool" >>"$dir/hits"
echo "Error: not found" >&2
exit "\$status"
SCRIPT
chmod 700 "$dir/wrap"
exec bwrap --ro-bind / / --proc /proc --dev /dev --bind /tmp /tmp \
  --ro-bind "$real" "$dir/$tool" --ro-bind "$dir/wrap" "$real" "$@"
