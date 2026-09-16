#!/bin/sh
set -eu

VERSION="${1:-}"
PUBLIC_REPO="${PUBLIC_REPO:-git@github.com:brenndorfler/navimow2mqtt.git}"

if [ -z "$VERSION" ]; then
    echo "Usage: $0 <version>" >&2
    echo "Beispiel: $0 v0.8.0" >&2
    exit 1
fi

case "$VERSION" in
    v[0-9]*.[0-9]*.[0-9]*) ;;
    *)
        echo "Fehler: Version muss z.B. v0.8.0 entsprechen." >&2
        exit 1
        ;;
esac

SOURCE_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
PUBLIC_DIR=$(mktemp -d "${TMPDIR:-/tmp}/navimow2mqtt-public.XXXXXX")
EXPORT_DIR=$(mktemp -d "${TMPDIR:-/tmp}/navimow2mqtt-export.XXXXXX")

cleanup() {
    rm -rf "$EXPORT_DIR"
}
trap cleanup EXIT

command -v git >/dev/null 2>&1 || {
    echo "Fehler: git wurde nicht gefunden." >&2
    exit 1
}

command -v tar >/dev/null 2>&1 || {
    echo "Fehler: tar wurde nicht gefunden." >&2
    exit 1
}

cd "$SOURCE_DIR"

# Keine Veröffentlichung aus einem Repository mit uncommitteten Änderungen.
if [ -n "$(git status --porcelain)" ]; then
    echo "Fehler: Working Tree ist nicht sauber." >&2
    echo "Bitte Änderungen zuerst committen oder verwerfen." >&2
    exit 1
fi

echo ">>> Erzeuge sicheren Export aus internem Repository"

# Ausschließlich von Git erfasste Dateien exportieren.
# .git, .env und ignorierte/private Daten werden dadurch nicht übernommen.
git ls-files -z \
    | tar --null --files-from=- --create --file=- \
    | tar --extract --file=- --directory="$EXPORT_DIR"

# Zusätzliche Sicherheitskontrolle.
for forbidden in .git .env references data exports; do
    if [ -e "$EXPORT_DIR/$forbidden" ]; then
        echo "Fehler: Unerlaubter Exportinhalt: $forbidden" >&2
        exit 1
    fi
done

echo ">>> Klone öffentliches GitHub-Repository"

git clone "$PUBLIC_REPO" "$PUBLIC_DIR"

git -C "$PUBLIC_DIR" config user.name "brenndorfler"
git -C "$PUBLIC_DIR" config user.email \
    "98655872+brenndorfler@users.noreply.github.com"

# Sicherstellen, dass wir auf main arbeiten.
git -C "$PUBLIC_DIR" checkout main

# Prüfen, ob der gewünschte Release-Tag bereits existiert.
if git -C "$PUBLIC_DIR" rev-parse "$VERSION" >/dev/null 2>&1; then
    echo "Fehler: Tag $VERSION existiert bereits im öffentlichen Repository." >&2
    exit 1
fi

echo ">>> Ersetze öffentlichen Working Tree durch freigegebenen Snapshot"

# Alles außer .git aus dem öffentlichen Checkout entfernen.
find "$PUBLIC_DIR" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +

# Freigegebenen Snapshot hineinkopieren.
(
    cd "$EXPORT_DIR"
    tar --create --file=- .
) | (
    cd "$PUBLIC_DIR"
    tar --extract --file=-
)

git -C "$PUBLIC_DIR" add --all

# Nicht versehentlich einen leeren Release erzeugen.
if git -C "$PUBLIC_DIR" diff --cached --quiet; then
    echo "Fehler: Keine Änderungen gegenüber dem aktuellen Public-Release." >&2
    exit 1
fi

echo
echo ">>> Öffentliche Änderungen für $VERSION"
git -C "$PUBLIC_DIR" status --short
echo
git -C "$PUBLIC_DIR" diff --cached --stat
echo

git -C "$PUBLIC_DIR" commit --message "Public release $VERSION"
git -C "$PUBLIC_DIR" tag --annotate "$VERSION" \
    --message "Public release $VERSION"

echo
echo "Öffentlicher Release vorbereitet."
echo "Verzeichnis: $PUBLIC_DIR"
echo "Commit:      $(git -C "$PUBLIC_DIR" rev-parse --short HEAD)"
echo "Tag:         $VERSION"
echo
echo "Noch NICHT zu GitHub gepusht."
echo
echo "Prüfen:"
echo "  git -C \"$PUBLIC_DIR\" status"
echo "  git -C \"$PUBLIC_DIR\" log --oneline --decorate -5"
echo "  git -C \"$PUBLIC_DIR\" diff HEAD^..HEAD"
echo
echo "Veröffentlichen:"
echo "  git -C \"$PUBLIC_DIR\" push origin main"
echo "  git -C \"$PUBLIC_DIR\" push origin \"$VERSION\""
