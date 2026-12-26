#!/usr/bin/env bash
set -euo pipefail

echo "📺 Встановлення MAXI-TV Player — Black Troll AI Edition..."

if command -v pacman >/dev/null 2>&1; then
    sudo pacman -S --needed --noconfirm python python-pip mpv yt-dlp python-pyqt6
elif command -v apt-get >/dev/null 2>&1; then
    sudo apt-get update && sudo apt-get install -y python3 python3-venv python3-pip python3-pyqt6 libmpv-dev mpv yt-dlp
elif command -v dnf >/dev/null 2>&1; then
    if ! rpm -q rpmfusion-free-release >/dev/null 2>&1; then
        sudo dnf install -y "https://rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm" "https://rpmfusion.org/nonfree/fedora/rpmfusion-nonfree-release-$(rpm -E %fedora).noarch.rpm"
    fi
    sudo dnf install -y python3 python3-pip python3-pyqt6 mpv-libs mpv yt-dlp
elif command -v zypper >/dev/null 2>&1; then
    sudo zypper install -y python3 python3-pip python3-qt6 mpv yt-dlp
else
    echo "⚠️ Менеджер пакунків не розпізнано. Переконайтеся, що встановлено python3, libmpv/mpv та PyQt6."
fi

APP_DIR="$HOME/.local/share/maxi-tv-app"
VENV_DIR="$HOME/.local/share/maxi-tv-venv"
BIN_DIR="$HOME/.local/bin"
ICON_DIR="$HOME/.local/share/icons/hicolor/scalable/apps"
DESK_DIR="$HOME/.local/share/applications"

mkdir -p "$APP_DIR" "$BIN_DIR" "$ICON_DIR" "$DESK_DIR"
cp -f main.py tuner_scanner.py "$APP_DIR/"
[ -f maxi-tv.svg ] && cp -f maxi-tv.svg "$ICON_DIR/maxi-tv.svg"

python3 -m venv --system-site-packages "$VENV_DIR"
"$VENV_DIR/bin/pip" install --quiet --upgrade pip python-mpv PyQt6 yt-dlp

cat << LAUNCHER > "$BIN_DIR/maxi-tv"
#!/usr/bin/env bash
export LC_NUMERIC=C
exec "$VENV_DIR/bin/python" "$APP_DIR/main.py" "\$@"
LAUNCHER
chmod 755 "$BIN_DIR/maxi-tv"

cat << DESKTOP > "$DESK_DIR/maxi-tv.desktop"
[Desktop Entry]
Name=MAXI TV Player
Comment=Ukrainian & World IPTV / YouTube Live Player
Exec=$BIN_DIR/maxi-tv
Icon=maxi-tv
Terminal=false
Type=Application
Categories=AudioVideo;Video;Player;
StartupNotify=true
DESKTOP

if [ -d "$HOME/Desktop" ]; then
    cp -f "$DESK_DIR/maxi-tv.desktop" "$HOME/Desktop/"
    chmod +x "$HOME/Desktop/maxi-tv.desktop"
fi

echo "✅ Готово! Запустіть командою: maxi-tv (переконайтеся, що ~/.local/bin додано до PATH)"
