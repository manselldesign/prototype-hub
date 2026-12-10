#!/bin/bash
# One-time setup: installs auto-publish and starts it in the background (runs every 2 minutes).
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$HOME/.local/bin" "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"
cp "$HERE/auto-publish.sh" "$HOME/.local/bin/auto-publish"
chmod +x "$HOME/.local/bin/auto-publish"
PLIST="$HOME/Library/LaunchAgents/com.manselldesign.auto-publish.plist"
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.manselldesign.auto-publish</string>
  <key>ProgramArguments</key><array><string>/bin/bash</string><string>$HOME/.local/bin/auto-publish</string></array>
  <key>StartInterval</key><integer>120</integer>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>$HOME/Library/Logs/auto-publish.log</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/auto-publish.log</string>
</dict></plist>
PL
launchctl bootout "gui/$(id -u)" "$PLIST" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
"$HOME/.local/bin/gh" auth status >/dev/null 2>&1 && echo "Auto-publish is on." || echo "Auto-publish is on, but GitHub isn't signed in: run  ~/.local/bin/gh auth login"
