#!/bin/sh
# usage: ./paper-install.sh   checks tools, installs Python and Node packages here, adds the Claude Code skill
# Installs nothing system-wide and never overwrites an existing skill.
cd "$(dirname "$0")" || exit 1
n=0
step() {  # one bar per finished step, 5 steps
  n=$((n + 1))
  full=$(printf '%*s' $((n * 6)) '' | tr ' ' '#')
  rest=$(printf '%*s' $((30 - n * 6)) '' | tr ' ' '.')
  printf '[%s%s] %3d%%  %s\n' "$full" "$rest" $((n * 20)) "$1"
}
echo "[..............................]   0%  Checking tools"
missing=
for t in python3 node npm ffmpeg "${BLENDER:-blender}"; do
  command -v "$t" >/dev/null 2>&1 || missing="$missing $t"
done
[ -z "$missing" ] || { echo "Install these first, then rerun:$missing (Blender 4.5: https://www.blender.org/download/, or set BLENDER=/path/to/blender)" >&2; exit 1; }
command -v nvidia-smi >/dev/null 2>&1 || echo "Warning: no NVIDIA GPU found; rendering will be very slow or fail."

step "Tools found. Creating the Python environment"
set -e
[ -x .venv/bin/python ] || python3 -m venv .venv
step "Installing Python packages (a few minutes)"
.venv/bin/python -m pip install -q -r requirements.txt
step "Installing Node packages"
npm install --no-audit --no-fund --loglevel=error

step "Adding the Claude Code skill"
skill="$HOME/.claude/skills/paper-reel"
if [ -e "$skill" ]; then
  echo "Skill already at $skill, left as it is."
else
  mkdir -p "$skill"
  cp skills/paper-reel/SKILL.md "$skill/"
  echo "Skill added: $skill"
fi
step "Setup complete"
echo "Save your narration as shared/audio/v1.wav, then run ./render.sh 1"
