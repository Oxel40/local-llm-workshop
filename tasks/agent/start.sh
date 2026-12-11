#!/usr/bin/env bash
# Make a fresh, git-tracked work copy of an agent project.
#
#   tasks/agent/start.sh invoice-cli          # creates work/invoice-cli
#   tasks/agent/start.sh invoice-cli --force  # throw away the old copy and start over
#
# Inside the work copy:
#   git diff baseline        what has the agent changed?
#   git reset --hard baseline && git clean -fd     start the task over
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
projects="$here/projects"

name="${1:-}"
if [[ -z "$name" || ! -d "$projects/$name" ]]; then
  echo "usage: $0 <project> [--force]"
  echo "projects: $(ls "$projects" | tr '\n' ' ')"
  exit 2
fi

dest="$root/work/$name"
if [[ -e "$dest" ]]; then
  if [[ "${2:-}" == "--force" ]]; then
    rm -rf "$dest"
  else
    echo "$dest already exists."
    echo "  keep going:   cd work/$name"
    echo "  start over:   $0 $name --force"
    exit 1
  fi
fi

mkdir -p "$root/work"
cp -R "$projects/$name" "$dest"
cp "$root/setup/opencode.json" "$dest/opencode.json"
cp "$here/AGENTS.md" "$dest/AGENTS.md"

cd "$dest"
printf '__pycache__/\n*.pyc\nopencode.json\nAGENTS.md\n' > .gitignore
git init -q
git add -A
git -c user.name=workshop -c user.email=workshop@localhost -c commit.gpgsign=false \
  commit -q -m "baseline"
git tag baseline

echo "Ready: work/$name"
echo
echo "  cd work/$name"
echo "  opencode            # or: pi"
echo
echo "When done:  python3 tasks/agent/grade.py <task>   (from the repo root)"
