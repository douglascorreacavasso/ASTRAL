#!/bin/sh
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd) || exit 1
case "$(uname -s)" in
 Darwin) for app in "$HOME/Applications/ASTRAL.app" /Applications/ASTRAL.app; do if [ -x "$app/Contents/MacOS/ASTRAL" ] && { [ -f "$app/Contents/Resources/web/theme-v55.js" ] || [ -f "$app/Contents/Frameworks/web/theme-v55.js" ]; }; then exec open -a "$app" --args "$@"; fi; done;;
 Linux) for app in "$HOME/.local/opt/astral/ASTRAL" /opt/astral/ASTRAL; do if [ -x "$app" ] && [ -f "$(dirname "$app")/_internal/web/theme-v55.js" ]; then exec "$app" "$@"; fi; done;;
 *) exit 1;;
esac
for py in /opt/homebrew/bin/python3 /usr/local/bin/python3 /Library/Frameworks/Python.framework/Versions/Current/bin/python3 /usr/bin/python3; do
 if [ -x "$py" ] && "$py" -c 'import sys,tkinter;assert sys.version_info >= (3,11)' >/dev/null 2>&1; then exec "$py" "$ROOT/distribuicao/posix_gui.py" "$@"; fi
done
if command -v python3 >/dev/null 2>&1 && python3 -c 'import sys,tkinter;assert sys.version_info >= (3,11)' >/dev/null 2>&1; then exec python3 "$ROOT/distribuicao/posix_gui.py" "$@"; fi
msg='O instalador gráfico requer Python 3.11+ com Tk. Instale pelo python.org (macOS) ou gerenciador de pacotes (Linux), depois reabra.'
if [ "$(uname -s)" = Darwin ]; then osascript -e 'on run argv' -e 'display alert "ASTRAL" message (item 1 of argv) as critical' -e 'end run' "$msg"; elif command -v zenity >/dev/null; then zenity --error --title=ASTRAL --text="$msg"; elif command -v kdialog >/dev/null; then kdialog --error "$msg"; fi
exit 1
