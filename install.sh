#!/usr/bin/env bash
set -e
APP_DIR="$HOME/.local/share/maxi-tv-app"
VENV_DIR="$HOME/.local/share/maxi-tv-venv"
ICON_DIR="$HOME/.local/share/icons/hicolor/scalable/apps"
DESK_DIR="$HOME/.local/share/applications"
mkdir -p "$APP_DIR" "$ICON_DIR" "$DESK_DIR"
cp -f main.py tuner_scanner.py "$APP_DIR/"
[ -f maxi-tv.svg ] && cp -f maxi-tv.svg "$ICON_DIR/maxi-tv.svg"
command -v pacman >/dev/null && sudo pacman -S --needed --noconfirm python mpv yt-dlp python-pyqt6 || true
command -v apt >/dev/null && sudo apt update && sudo apt install -y python3 python3-venv python3-pyqt6 libmpv-dev mpv yt-dlp || true
python3 -m venv --system-site-packages "$VENV_DIR"
"$VENV_DIR/bin/pip" install --quiet --upgrade pip python-mpv PyQt6 yt-dlp
sudo bash -c "printf '#!/bin/bash\nexport LC_NUMERIC=C\nexec "$VENV_DIR/bin/python" "$APP_DIR/main.py" "\$@"\n' > /usr/local/bin/maxi-tv && chmod 755 /usr/local/bin/maxi-tv"
printf "[Desktop Entry]\nName=MAXI TV Player\nComment=Ukrainian & World IPTV / YouTube Live Player\nExec=/usr/local/bin/maxi-tv\nIcon=%s/maxi-tv.svg\nTerminal=false\nType=Application\nCategories=AudioVideo;Video;Player;\nStartupNotify=true\n" "$ICON_DIR" > "$DESK_DIR/maxi-tv.desktop"
[ -d "$HOME/Desktop" ] && cp -f "$DESK_DIR/maxi-tv.desktop" "$HOME/Desktop/" && chmod +x "$HOME/Desktop/maxi-tv.desktop"
echo "DONE! Run: maxi-tv"
