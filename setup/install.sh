#!/usr/bin/env bash
# Install the workshop settings. Safe to run more than once; backs up what it touches.
#
#  1. Appends setup/models.user.ini to ~/.config/llama/models.user.ini
#     (replacing an earlier workshop block, leaving your own settings alone),
#     with @hf:org/repo/file resolved to paths in this Mac's model cache.
#     Models you haven't installed are left out.
#  2. Adds the "llama-workshop" provider to ~/.pi/agent/models.json (if you use pi).
#
# opencode needs no global change: tasks/agent/start.sh drops an opencode.json into
# each work copy.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
stamp="$(date +%Y%m%d-%H%M%S)"

ini="$HOME/.config/llama/models.user.ini"
mkdir -p "$(dirname "$ini")"
touch "$ini"
/bin/cp "$ini" "$ini.bak-$stamp"
python3 - "$ini" "$here/models.user.ini" <<'EOF'
import os, re, sys
target, template = sys.argv[1], sys.argv[2]
BEGIN, END = "; ---- local-ai-workshop: begin ----", "; ---- local-ai-workshop: end ----"
hub = os.environ.get("HF_HUB_CACHE") or os.path.join(
    os.environ.get("HF_HOME") or os.path.expanduser("~/.cache/huggingface"), "hub")

def resolve(ref):
    """@hf:org/repo/file -> absolute path in the cache, or None."""
    org, repo, name = ref.split("/", 2)
    base = os.path.join(hub, f"models--{org}--{repo}")
    snaps = []
    try:
        snaps.append(open(os.path.join(base, "refs", "main")).read().strip())
    except OSError:
        pass
    snaps += sorted(os.listdir(os.path.join(base, "snapshots"))) if os.path.isdir(os.path.join(base, "snapshots")) else []
    for rev in snaps:
        p = os.path.join(base, "snapshots", rev, name)
        if os.path.isfile(p):  # follows the link; a broken link doesn't count
            return p
    return None

# Split the template into preamble + sections (a section's comments go with it).
out, pending, tail = [], [], []
sections = []  # (header, lines)
for line in open(template, encoding="utf-8").read().splitlines():
    if line.startswith("["):
        sections.append([line, pending + [line]])
        pending = []
    elif sections and not (line.startswith(";") or not line.strip()):
        sections[-1][1].append(line)
    elif line == END:
        tail = pending + [line]
        pending = []
    elif not sections:
        out.append(line)
    else:
        pending.append(line)

for header, lines in sections:
    keep, missing_model = [], False
    for line in lines:
        m = re.match(r"^(\s*[\w-]+\s*=\s*)@hf:(\S+)\s*$", line)
        if m:
            path = resolve(m.group(2))
            if path is None:
                if m.group(1).strip().startswith("model "):
                    missing_model = True
                    break
                print(f"  ! {header}: {m.group(2).split('/', 2)[2]} not found, line left out")
                continue
            line = m.group(1) + path
        keep.append(line)
    if missing_model:
        print(f"  - {header[1:-1]}: not installed, left out")
        continue
    print(f"  ✓ {header[1:-1]}")
    out += keep
out += tail

old = open(target, encoding="utf-8").read()
old = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", "", old, flags=re.S).rstrip()
with open(target, "w", encoding="utf-8") as f:
    f.write((old + "\n\n" if old else "") + "\n".join(out) + "\n")
EOF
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
