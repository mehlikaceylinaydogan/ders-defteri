#!/bin/bash
# {{ad}}'ni Mac'ten kaldirir.
KIMLIK="{{kimlik}}"
pkill -x {{uygAd}} 2>/dev/null || true
rm -rf "$HOME/Applications/{{ad}}.app" "$HOME/Library/LaunchAgents/$KIMLIK.plist"
defaults delete "$KIMLIK" 2>/dev/null || true
echo "Kaldirildi."
