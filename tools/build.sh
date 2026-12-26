#!/bin/bash
# Builds out/Aorta.app and out/Aorta-VERSION.zip on a Mac with Apple silicon.
# Needs Blood (the version is in workspace.blood) and Apple's command line tools. BUILD=n sets the build number.
set -euo pipefail
cd "$(dirname "$0")/.."
home=${BLOOD_HOME:-$HOME/.blood}/toolchains/v$(sed -n 's/.*toolchain: "\(.*\)".*/\1/p' workspace.blood)
id=dev.aorta.switcher; app=out/Aorta.app; w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
python3 tools/functions.py own app mac
"$home/blood" build aorta.main --target macos-arm64 --emit ir -o "$w/ir"
# Left alone, clang merges the slots that hold selectors, and messages then go out under the wrong name.
flags="$(sed -n 's/^cflags: //p' "$w/ir/MANIFEST.txt") -mno-global-merge"
for l in "$w/ir"/*.ll; do clang $flags -c "$l" -o "${l%.ll}.o"; done
rm -rf "$app"; mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
frameworks=(); for f in AppKit ApplicationServices Carbon CoreGraphics CoreMedia CoreText CoreVideo QuartzCore ScreenCaptureKit Security IOKit ServiceManagement; do frameworks+=(-framework $f); done
clang -O2 -mmacosx-version-min=15.0 -Wl,-dead_strip "$w/ir"/*.o -lobjc "${frameworks[@]}" -o "$app/Contents/MacOS/Aorta"
strip -x "$app/Contents/MacOS/Aorta"
cp tools/Info.plist "$app/Contents/"; plutil -replace CFBundleVersion -string "${BUILD:-1}" "$app/Contents/Info.plist"
cp icon/Aorta.icns tools/aorta-command.sh "$app/Contents/Resources/"
python3 tools/messages.py mac/sys.blood,app/keys.blood "$app/Contents/Resources/messages.txt" -- "$app/Contents/MacOS/Aorta"
# The licenses ask that their texts go along with every copy.
cat LICENSE THIRD-PARTY-NOTICES.md "$home/LICENSE" "$home/THIRD-PARTY-NOTICES.md" "$home/UNICODE-LICENSE.txt" > "$app/Contents/Resources/LICENSES.txt"
chmod -R u=rwX,go=rX "$app"
# The permissions of macOS hang on this requirement, so they stay after an update.
codesign --force --sign - --identifier $id -r="designated => identifier \"$id\"" "$app"
codesign --verify --strict "$app"
zip=out/Aorta-$(plutil -extract CFBundleShortVersionString raw "$app/Contents/Info.plist").zip
rm -f "$zip"; ditto -c -k --norsrc --noextattr --keepParent "$app" "$zip"
shasum -a 256 "$zip"
