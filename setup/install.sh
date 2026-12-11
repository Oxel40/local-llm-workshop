#!/usr/bin/env bash
# Install the workshop settings. Safe to run more than once; backs up what it touches.
#
#  1. Appends setup/models.user.ini to ~/.config/llama/models.user.ini
#     (replacing an earlier workshop block, leaving your own settings alone).
#  2. Adds the "llama-workshop" provider to ~/.pi/agent/models.json (if you use pi).
#
# opencode needs no global change: 02-agent/start.sh drops an opencode.json into
# each work copy.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
stamp="$(date +%Y%m%d-%H%M%S)"

ini="$HOME/.config/llama/models.user.ini"
mkdir -p "$(dirname "$ini")"
touch "$ini"
cp "$ini" "$ini.bak-$stamp"
# drop any previous workshop block, then append the current one
awk '/; ---- local-ai-workshop: begin ----/{skip=1} !skip{print} /; ---- local-ai-workshop: end ----/{skip=0}' \
  "$ini.bak-$stamp" > "$ini"
printf '\n' >> "$ini"
cat "$here/models.user.ini" >> "$ini"
echo "✓ Llama settings written to $ini (backup: $ini.bak-$stamp)"
echo "  → Restart the Llama app so it picks them up."

if command -v pi >/dev/null 2>&1; then
  pimodels="$HOME/.pi/agent/models.json"
  mkdir -p "$(dirname "$pimodels")"
  [[ -f "$pimodels" ]] && cp "$pimodels" "$pimodels.bak-$stamp"
  python3 - "$pimodels" "$here/pi-models.json" <<'EOF'
import json, os, sys
target, source = sys.argv[1], sys.argv[2]
data = json.load(open(target)) if os.path.exists(target) and os.path.getsize(target) else {}
data.setdefault("providers", {}).update(json.load(open(source))["providers"])
with open(target, "w") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
EOF
  echo "✓ pi provider 'llama-workshop' added to $pimodels"
else
  echo "- pi not found, skipped its config"
fi

echo
echo "Next: restart the Llama app, then run  setup/check.sh"
