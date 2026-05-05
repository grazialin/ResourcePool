#!/bin/bash
# Build ResourcePool.app — a minimal macOS .app bundle that launches launcher.py.
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT="$(cd "$DIR/../.." && pwd)"
APP_NAME="ResourcePool.app"
DEST="${1:-$PROJECT/$APP_NAME}"

# Make sure the icon exists
if [ ! -f "$DIR/icon.icns" ]; then
  "$PROJECT/tools/.venv/bin/python" "$DIR/build_icon.py"
fi

echo "→ building $DEST"
rm -rf "$DEST"
mkdir -p "$DEST/Contents/MacOS"
mkdir -p "$DEST/Contents/Resources"

# Info.plist
cat > "$DEST/Contents/Info.plist" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key>
    <string>ResourcePool</string>
    <key>CFBundleDisplayName</key>
    <string>ResourcePool</string>
    <key>CFBundleIdentifier</key>
    <string>com.resourcepool.app</string>
    <key>CFBundleVersion</key>
    <string>1.0</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0</string>
    <key>CFBundleExecutable</key>
    <string>ResourcePool</string>
    <key>CFBundleIconFile</key>
    <string>icon</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.13</string>
    <key>NSHighResolutionCapable</key>
    <true/>
    <key>LSUIElement</key>
    <false/>
    <key>NSPrincipalClass</key>
    <string>NSApplication</string>
</dict>
</plist>
EOF

# Launcher executable — sources ~/.zshrc to pick up ANTHROPIC_API_KEY, then runs launcher.py
cat > "$DEST/Contents/MacOS/ResourcePool" <<EOF
#!/bin/bash
PROJECT="$PROJECT"
VENV="\$PROJECT/tools/.venv"

# Try to pull ANTHROPIC_API_KEY from the user's shell init (since GUI apps don't inherit shell env)
for rc in "\$HOME/.zshrc" "\$HOME/.bash_profile" "\$HOME/.bashrc" "\$HOME/.profile"; do
  if [ -f "\$rc" ]; then
    # shellcheck disable=SC1090
    KEY=\$(grep -E '^[[:space:]]*export[[:space:]]+ANTHROPIC_API_KEY=' "\$rc" 2>/dev/null | tail -1 | sed -E 's/.*ANTHROPIC_API_KEY=([\\"'"'"']?)([^"'"'"']*)\\1.*/\\2/')
    if [ -n "\$KEY" ]; then
      export ANTHROPIC_API_KEY="\$KEY"
      break
    fi
  fi
done

exec "\$VENV/bin/python" "\$PROJECT/tools/app/launcher.py"
EOF
chmod +x "$DEST/Contents/MacOS/ResourcePool"

# Icon
cp "$DIR/icon.icns" "$DEST/Contents/Resources/icon.icns"

# Touch the bundle so Finder refreshes the icon cache
touch "$DEST"

echo "✓ built $DEST"
echo "  双击打开，或："
echo "  open '$DEST'"
