#!/usr/bin/env bash
# Pre-flight check. Run before the workshop (online) and again with Wi-Fi off.
#   setup/check.sh
# Override the server with LLAMA_URL=http://127.0.0.1:9931
LLAMA_URL="${LLAMA_URL:-http://127.0.0.1:9931}" exec python3 - "$@" <<'EOF'
import json, os, re, shutil, subprocess, sys, urllib.request

URL = os.environ["LLAMA_URL"].rstrip("/")
GB = 1024 ** 3
MODELS = [  # (id, min RAM in GB, used for agents)
    ("ggml-org/LFM3-1.7B-GGUF:Q8_0", 16, False),
    ("ggml-org/gemma-4-12B-it-GGUF:Q4_0", 16, True),
    ("ggml-org/gemma-4-26B-A4B-it-GGUF:Q4_0", 32, True),
    ("ggml-org/Qwen4-35B-A3B-GGUF:Q4_K_M", 48, True),
]
problems = 0

def ok(msg): print("  \033[32m✓\033[0m " + msg)
def warn(msg): print("  \033[33m!\033[0m " + msg)
def bad(msg):
    global problems
    problems += 1
    print("  \033[31m✗\033[0m " + msg)

print("Machine")
try:
    ram = int(subprocess.check_output(["sysctl", "-n", "hw.memsize"])) / GB
    chip = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True).strip()
    ok("%s, %.0f GB unified memory" % (chip, ram))
except Exception:
    ram = 0
    warn("could not read RAM size (not a Mac?)")

v = sys.version_info
(ok if v >= (3, 9) else bad)("python3 %d.%d.%d%s" % (v[0], v[1], v[2], "" if v >= (3, 9) else " -- need 3.9+"))
(ok if shutil.which("git") else bad)("git" + ("" if shutil.which("git") else " missing (xcode-select --install)"))
agents = [a for a in ("opencode", "pi") if shutil.which(a)]
(ok if agents else warn)("coding agent: " + (", ".join(agents) if agents else "none found (only needed for part 2)"))

print("\nLlama server at " + URL)
try:
    with urllib.request.urlopen(URL + "/health", timeout=3) as r:
        ok("health: " + r.read().decode().strip())
    with urllib.request.urlopen(URL + "/v1/models", timeout=5) as r:
        served = {m["id"]: m for m in json.load(r)["data"]}
except Exception as e:
    bad("not reachable (%s) -- is the Llama app running?" % e)
    sys.exit(1)

def ctx_of(m):
    st = m.get("status") or {}
    args = st.get("args") or []
    if "--ctx-size" in args:
        return int(args[args.index("--ctx-size") + 1])
    hit = re.search(r"ctx-size\s*=\s*(\d+)", st.get("preset") or "")
    return int(hit.group(1)) if hit else None

print("\nWorkshop models")
for mid, min_ram, agentic in MODELS:
    expected = ram == 0 or ram >= min_ram
    if mid not in served:
        if expected:
            bad("%s not installed  →  ~/.llama-app/llama download -hf %s" % (mid, mid))
        else:
            print("  - %s (optional, needs %d GB+)" % (mid, min_ram))
        continue
    m = served[mid]
    inputs = "+".join((m.get("architecture") or {}).get("input_modalities") or ["text"])
    ctx = ctx_of(m)
    note = "ctx %s, input %s" % (ctx or "?", inputs)
    if agentic and ctx is not None and ctx < 32768:
        warn("%s  %s -- below 32k: run setup/install.sh and restart the app" % (mid, note))
    elif not expected:
        warn("%s  %s -- installed, but %d GB RAM is tight for it" % (mid, note, ram))
    else:
        ok("%s  %s" % (mid, note))

others = sorted(set(served) - {m[0] for m in MODELS})
if others:
    print("\n  Other models on this server (fine to use too): " + ", ".join(others))

print()
if problems:
    print("%d problem(s) above. Fix them while you still have network." % problems)
    sys.exit(1)
print("All good. Now try it with Wi-Fi off.")
EOF
