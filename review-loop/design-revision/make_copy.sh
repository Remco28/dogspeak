#!/bin/sh
# Make one reader's copy: the app at the frozen commit, the driver, the .venv linked.
#   make_copy.sh ROUND_FOLDER READER
set -e
repo=/home/frank/Projects/dogspeak
copy="$1/$2"
mkdir -p "$copy"
rsync -a --exclude=AGENTS.md --exclude=CLAUDE.md --exclude=GEMINI.md --exclude=.claude \
  --exclude=.agents --exclude=.grok --exclude=.gemini --exclude=.codex --exclude=/review-loop \
  --exclude=node_modules --exclude=.venv --exclude=.git --exclude=models --exclude=build \
  --exclude=human_feedback --exclude=samples "$repo/" "$copy/"
ln -sfn "$repo/.venv" "$copy/.venv"
mkdir -p "$copy/materials" "$copy/shots"
cp "$repo/review-loop/design-revision/drive.py" "$copy/materials/drive.py"
echo "$copy"
