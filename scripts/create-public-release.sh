#!/bin/sh
set -eu

SOURCE_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
PUBLIC_DIR=$(mktemp -d "${TMPDIR:-/tmp}/navimow2mqtt-public.XXXXXX")

command -v git >/dev/null 2>&1 || {
    echo "Fehler: git wurde nicht gefunden." >&2
    exit 1
}
command -v tar >/dev/null 2>&1 || {
    echo "Fehler: tar wurde nicht gefunden." >&2
    exit 1
}

cd "$SOURCE_DIR"

# Nur versionierte und bewusst neue, nicht ignorierte Dateien übernehmen. Dadurch bleiben unter
# anderem .git, .env, references/, data/ und exports/ außerhalb des öffentlichen Exports.
git ls-files --cached --others --exclude-standard -z \
    | tar --null --files-from=- --create --file=- \
    | tar --extract --file=- --directory="$PUBLIC_DIR"

for forbidden in .git .env references data exports; do
    if [ -e "$PUBLIC_DIR/$forbidden" ]; then
        echo "Fehler: Unerlaubter Exportinhalt: $forbidden" >&2
        exit 1
    fi
done

git -C "$PUBLIC_DIR" init --initial-branch=main
git -C "$PUBLIC_DIR" config user.name "brenndorfler"
git -C "$PUBLIC_DIR" config user.email "98655872+brenndorfler@users.noreply.github.com"
git -C "$PUBLIC_DIR" add --all
git -C "$PUBLIC_DIR" commit --message "Initial public release v0.6.2"
git -C "$PUBLIC_DIR" tag --annotate v0.6.2 --message "Initial public release v0.6.2"

echo "Öffentlicher Export erstellt: $PUBLIC_DIR"
echo "Commit: $(git -C "$PUBLIC_DIR" rev-parse --short HEAD)"
echo "Tag: v0.6.2"
