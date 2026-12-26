#!/bin/bash
# The `aorta` command. It lies inside Aorta.app, and Homebrew puts a small starter for it on the path.
# It starts Aorta with `open`: started from a terminal directly, macOS would ask for the terminal's permissions.
app=$(cd "$(dirname "$0")/../.." && pwd)
runs() { pgrep -x Aorta >/dev/null; }
quit() {
  pkill -x Aorta
  for _ in $(seq 1 30); do runs || return 0; sleep 0.1; done
  echo "Aorta did not quit. To force it: pkill -9 -x Aorta" >&2; return 1
}
start() {
  open "$app" || return 1
  for _ in $(seq 1 30); do runs && { echo "Aorta runs."; return 0; }; sleep 0.1; done
  echo "macOS holds Aorta back, because it has no certificate from Apple yet. In the page that opens now, scroll down and click Open Anyway." >&2
  open "x-apple.systempreferences:com.apple.preference.security?Security"; return 1
}
case "${1:-help}" in
  start) if runs; then echo "Aorta runs already."; else start; fi ;;
  quit) if runs; then quit && echo "Aorta has quit. Cmd+Tab belongs to macOS again."; else echo "Aorta does not run."; fi ;;
  restart) if runs; then quit || exit 1; fi; start ;;
  status) if runs; then top -l 1 -pid "$(pgrep -x Aorta | head -1)" -stats time,mem | awk 'END { print "Aorta runs, uses " $2 "B of memory and has used " $1 " of processor time." }'; else echo "Aorta does not run."; exit 1; fi ;;
  login)
    case "${2:-}" in on|off) ;; *) echo "Use: aorta login on | off" >&2; exit 2 ;; esac
    said=$(mktemp); open -n -W -g "$app" --args --login "$2" "$said"
    if grep -q ok "$said"; then echo "Aorta opens at login: $2."; else echo "macOS did not do it. Look at System Settings > General > Login Items." >&2; fi
    rm -f "$said" ;;
  spotify)
    id=${2:-}
    if ! printf %s "$id" | grep -qE '^[0-9a-f]{32}$'; then
      echo "Aorta talks to Spotify through an app of your own there. It is free and takes a minute:"
      echo "  1. Open https://developer.spotify.com/dashboard and click Create app."
      echo "  2. Redirect URI: http://127.0.0.1:43821/login   API: Web API"
      echo "  3. Copy the Client ID (not the secret) and run: aorta spotify CLIENT_ID"
      exit 1
    fi
    defaults write dev.aorta.switcher spotify "$id" && { ! runs || { quit && start; }; }
    echo "Now open Aorta's settings > Player & Widgets > Connect." ;;
  version|--version) plutil -extract CFBundleShortVersionString raw "$app/Contents/Info.plist" ;;
  help|-h|--help) echo "Use: aorta start | quit | restart | status | login | spotify | version" ;;
  *) echo "Use: aorta start | quit | restart | status | login | spotify | version" >&2; exit 2 ;;
esac
