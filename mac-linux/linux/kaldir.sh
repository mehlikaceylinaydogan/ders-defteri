#!/bin/bash
# Ders Defteri'ni Linux'tan kaldirir.
pkill -f "ders-defteri/ders-defteri.py" 2>/dev/null || true
rm -rf "$HOME/.local/share/ders-defteri" "$HOME/.config/ders-defteri" "$HOME/.cache/ders-defteri" \
       "$HOME/.local/share/applications/ders-defteri.desktop" "$HOME/.config/autostart/ders-defteri.desktop"
echo "Kaldirildi."
