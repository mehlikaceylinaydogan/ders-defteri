#!/bin/bash
# Ders Defteri'ni Mac'ten kaldirir.
KIMLIK="io.github.mehlikaceylinaydogan.dersdefteri"
pkill -x DersDefteri 2>/dev/null || true
rm -rf "$HOME/Applications/Ders Defteri.app" "$HOME/Library/LaunchAgents/$KIMLIK.plist"
defaults delete "$KIMLIK" 2>/dev/null || true
echo "Kaldirildi."
