#!/bin/bash
# {{ad}} - Mac kurulumu. Terminal'de:  bash mac-linux/mac/kur.sh
# Uygulamayi bu Mac'te derler, ~/Applications'a koyar ve acar.
set -e
cd "$(dirname "$0")"
UYG="$HOME/Applications/{{ad}}.app"
KIMLIK="{{kimlik}}"

if ! xcode-select -p >/dev/null 2>&1; then
  echo "Once Apple'in ucretsiz gelistirici araclari kurulmali. Acilan pencerede 'Yukle'ye bas,"
  echo "bitince bu komutu yeniden calistir."
  xcode-select --install || true
  exit 1
fi

echo "Derleniyor..."
GECICI="$(mktemp -d)"
swiftc -O -swift-version 5 Widget.swift -framework Cocoa -framework WebKit -o "$GECICI/{{uygAd}}"

pkill -x {{uygAd}} 2>/dev/null || true
rm -rf "$UYG"
mkdir -p "$UYG/Contents/MacOS" "$UYG/Contents/Resources"
cp "$GECICI/{{uygAd}}" "$UYG/Contents/MacOS/"
cp -R ../web "$UYG/Contents/Resources/web"
cat > "$UYG/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>{{ad}}</string>
  <key>CFBundleDisplayName</key><string>{{ad}}</string>
  <key>CFBundleIdentifier</key><string>$KIMLIK</string>
  <key>CFBundleExecutable</key><string>{{uygAd}}</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>1.0</string>
  <key>CFBundleVersion</key><string>1</string>
  <key>LSMinimumSystemVersion</key><string>11.0</string>
  <key>LSUIElement</key><true/>
  <key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST
codesign --force --deep -s - "$UYG" >/dev/null 2>&1 || true
rm -rf "$GECICI"

# Bilgisayar acilinca baslasin (menu cubugundaki {{simge}} simgesinden kapatilabilir)
AJAN="$HOME/Library/LaunchAgents/$KIMLIK.plist"
mkdir -p "$(dirname "$AJAN")"
cat > "$AJAN" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$KIMLIK</string>
  <key>ProgramArguments</key><array><string>/usr/bin/open</string><string>-a</string><string>$UYG</string></array>
  <key>RunAtLoad</key><true/>
</dict></plist>
PLIST

open "$UYG"
echo "Tamam! {{ad}} sag ustte. Menu cubugundaki {{simge}} simgesinden acip kapatabilirsin."
