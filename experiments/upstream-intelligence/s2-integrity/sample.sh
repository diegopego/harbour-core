set -eu
d=$1
p=$d/project
mkdir "$p"
cp "$(dirname "$0")/shore.prg" "$p"
cli=$d/current/bin/hbci
query() {
 "$cli" --project "$p" --state-dir "$d/state" --profile ebb "$@"
}
query init --file shore.prg >"$d/init"
query index >"$d/index"
for site in 2-18 3-4 4-11 4-17 4-34 8-11 10-11; do
 query call-relations --at shore.prg "${site%-*}" "${site#*-}" >"$d/$site"
done
