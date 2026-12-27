#!/bin/sh
# Installs the latest bleed release to ~/.local/bin (or $BLEED_BIN).
set -eu
case "$(uname -sm)" in
  "Darwin arm64") name=bleed-macos-arm64 ;;
  "Linux x86_64") name=bleed-linux-x86_64 ;;
  *) echo "bleed: no prebuilt binary for $(uname -sm). See 'Build it' in the README." >&2; exit 1 ;;
esac
dir="${BLEED_BIN:-$HOME/.local/bin}"
base=https://github.com/Thibaultjaigu/bleed/releases/latest/download
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
curl -fsSL "$base/$name" -o "$tmp/$name"
curl -fsSL "$base/$name.sha256" -o "$tmp/$name.sha256"
if command -v sha256sum >/dev/null; then (cd "$tmp" && sha256sum -c "$name.sha256" >/dev/null)
else (cd "$tmp" && shasum -a 256 -c "$name.sha256" >/dev/null); fi
mkdir -p "$dir"; chmod +x "$tmp/$name"; mv "$tmp/$name" "$dir/bleed"
echo "Installed $dir/bleed"
case ":$PATH:" in *":$dir:"*) echo "Run: bleed" ;; *) echo "Run: $dir/bleed   (or add $dir to your PATH)" ;; esac
