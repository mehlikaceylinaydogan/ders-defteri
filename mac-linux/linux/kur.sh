#!/bin/bash
# Ders Defteri - Linux kurulumu. Terminal'de:  bash mac-linux/linux/kur.sh
set -e
cd "$(dirname "$0")"
HEDEF="$HOME/.local/share/ders-defteri"
UYGULAMALAR="$HOME/.local/share/applications"
OTO="$HOME/.config/autostart"

gerekli_var() { /usr/bin/python3 -c "import gi; gi.require_version('Gtk','3.0'); gi.require_version('WebKit2','4.1')" 2>/dev/null \
  || /usr/bin/python3 -c "import gi; gi.require_version('Gtk','3.0'); gi.require_version('WebKit2','4.0')" 2>/dev/null; }

if ! gerekli_var; then
  echo "Gerekli paketler kuruluyor (sifren istenebilir)..."
  if command -v apt-get >/dev/null; then
    sudo apt-get install -y python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1 libnotify-bin fonts-noto-color-emoji
  elif command -v dnf >/dev/null; then
    sudo dnf install -y python3-gobject gtk3 webkit2gtk4.1 libnotify google-noto-emoji-color-fonts
  elif command -v pacman >/dev/null; then
    sudo pacman -S --needed --noconfirm python-gobject gtk3 webkit2gtk-4.1 libnotify noto-fonts-emoji
  elif command -v zypper >/dev/null; then
    sudo zypper install -y python3-gobject typelib-1_0-WebKit2-4_1 libnotify-tools noto-coloremoji-fonts
  else
    echo "Paket yoneticini tanimadim. Su paketleri kur: Python GObject, GTK 3, WebKitGTK 4.1 (WebKit2)."; exit 1
  fi
fi

pkill -f "ders-defteri/ders-defteri.py" 2>/dev/null || true
rm -rf "$HOME/.local/share/ders-defteri/web"
mkdir -p "$HEDEF" "$UYGULAMALAR" "$OTO"
cp ders-defteri.py "$HEDEF/"
cp -R ../web "$HEDEF/web"
cat > "$UYGULAMALAR/ders-defteri.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=Ders Defteri
Comment=Moodle odevlerini ve ders notlarini tutan masaustu defteri
Exec=/usr/bin/python3 $HEDEF/ders-defteri.py
Icon=accessories-text-editor
Categories=Office;Calendar;
StartupWMClass=ders-defteri
DESK
cp "$UYGULAMALAR/ders-defteri.desktop" "$OTO/"
nohup /usr/bin/python3 "$HEDEF/ders-defteri.py" >/dev/null 2>&1 &
echo "Tamam! Ders Defteri masaustunde. Bilgisayar acilinca kendiliginden gelir."
