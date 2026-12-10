#!/bin/bash
# {{ad}}'ni Linux'tan kaldirir.
pkill -f "{{linuxAd}}/{{linuxAd}}.py" 2>/dev/null || true
rm -rf "$HOME/.local/share/{{linuxAd}}" "$HOME/.config/{{linuxAd}}" "$HOME/.cache/{{linuxAd}}" \
       "$HOME/.local/share/applications/{{linuxAd}}.desktop" "$HOME/.config/autostart/{{linuxAd}}.desktop"
echo "Kaldirildi."
