"""Build one review round: a copy, a brief and a start command per reader.

    python3 make_round.py ROUND        (for example 1)

Writes ~/.cache/dogspeak-review/r<ROUND>/ with one folder per reader, <reader>.brief,
and start.sh, which starts every reader in its fence, in parallel.
Reader definitions are in readers.json next to this file.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
HOME = Path.home()
UID = os.getuid()
OFFICE = os.environ.get('OFFICE_HOME') or str(HOME / '.local/share/agent-office')

STEPS = (HERE / 'drive.py').read_text().split('Steps, one per line (# starts a comment):')[1]
STEPS = STEPS.split('A run prints')[0].rstrip()

COMMON = """\
## Who you are
{persona}

## What you have
Dogspeak is a dictation scratchpad for Windows: you talk, a speech model on the
computer types what you said into a draft, and you can tidy the draft with an AI
model ("Clean up") before copying it somewhere else. You have a copy of its
window that you drive with a small tool. Each run starts Dogspeak fresh, does
your steps, saves screenshots, and quits.

Run it like this (it takes 5 to 15 seconds). Type the command exactly as shown,
with the full paths and no `cd`; any other form is refused:

    {command} {copy}/shots/<run-name> "<steps separated by semicolons>"

For example:

    {command} {copy}/shots/first "wait 2.5; shot start"

Then open {copy}/shots/first/start.png to see the screen. Positions in click
steps are pixels in those screenshots. Nothing carries over between runs, so
each run repeats the steps you need from the start. Steps:
{steps}

{start}

## The goal of the window, as its owner put it
"Can someone who has never seen Dogspeak do the everyday jobs by looking at the
window, without guessing or retrying, and does it look finished enough to trust?"

## Your job
{job}

## Rules
- Find your way only by looking at your screenshots, as a person would. Do not
  read Dogspeak's source files or any other file in the copy except your own
  screenshots. That would tell you what a real user cannot know.
- Keep a count of your runs per task, and note every moment you hesitated,
  guessed, or had to try again, with the screenshot where it happened.
- Do not hunt for problems to fill space. "Nothing wrong" is a real and useful answer.

## Deliberate quirks of this copy (not faults)
- Fonts are Linux fonts, not Windows' Segoe UI, so text may be a little wider.
- The main window and its dialogs are drawn without their Windows title bars.
  On Windows the main title bar shows a dog icon and "Dogspeak", and dialogs
  have a title and a close button.
- Speech, the microphone and the Clean up model are stand-ins. A recording
  "hears" a sample sentence, or what you set with `say`. Clean up takes about
  2 seconds and removes filler words; any API key is accepted; nothing is sent
  anywhere.
- The screen is 1366x800. The small dark "pill" that shows recording status
  over other apps sits near the bottom of the screen and may overlap the window.
- After `away`, the screenshot still shows Dogspeak's window; imagine your
  other app on top of it.
- The mouse pointer is not drawn, and there is no tray icon in this copy.

## Your report
Print your report as your reply; write no report file. Keep any command under
two minutes. Say each finding as soon as you have it, not only at the end. If
something fails or time runs short, report what you have and what you could
not check.
"""

COMPREHENSION = """\
Do these jobs, in your own way:
{tasks}

Then answer:
1. Did it work? For each job: done or not, how many runs it took, and each place you hesitated, guessed or retried (what you expected, what you saw, which screenshot).
2. What worked well, and should be kept?
3. Anything actually broken that you are sure of (something that does not do what it says, or text cut off or overlapping). Give the screenshot.
4. The one thing you would change."""


def sh(text):
    return "'" + text.replace("'", "'\\''") + "'"


def fence(copy, name, round_dir, command, limit='30m'):
    tmpfs = ' '.join(f'--tmpfs {p}' for p in [
        f'/run/user/{UID}', '/tmp', '/var/tmp', '/dev/shm', OFFICE,
        HOME / '.claude/projects', HOME / '.codex/sessions', HOME / '.grok/sessions',
        HOME / '.gemini/antigravity-cli/conversations', HOME / '.gemini/antigravity-cli/brain']
        if Path(str(p)).exists())
    return (f'(cd {copy} && timeout -k 30s {limit} bwrap --die-with-parent --unshare-pid '
            f'--dev-bind / / --proc /proc {tmpfs} --ro-bind {REPO} {REPO} {command} '
            f'> {round_dir}/{name}.log 2>&1; echo $? > {round_dir}/{name}.status) &')


def main(number):
    readers = json.loads((HERE / 'readers.json').read_text())
    round_dir = HOME / '.cache' / 'dogspeak-review' / f'r{number}'
    if round_dir.exists():
        shutil.rmtree(round_dir)
    round_dir.mkdir(parents=True)
    starts = ['#!/bin/sh', f'cd {round_dir}']
    for r in readers:
        name = r['name']
        copy = Path(subprocess.check_output(
            [str(HERE / 'make_copy.sh'), str(round_dir), name], text=True).strip())
        python = f'{copy}/.venv/bin/python {copy}/materials/drive.py'
        if r['cli'] == 'claude':
            run = round_dir / f'run-{name}'
            run.write_text('#!/bin/sh\nexport XDG_CACHE_HOME=/tmp/cache\n'
                           'exec bwrap --die-with-parent --unshare-net --unshare-pid --ro-bind / / '
                           '--dev /dev --proc /proc --tmpfs /run --tmpfs /tmp --tmpfs /var/tmp '
                           f'--bind {copy} {copy} -- "$@"\n')
            run.chmod(0o755)
            command = f'{run} {python}'
        else:
            command = f'XDG_CACHE_HOME=/tmp/cache {python}'
        job = r['job'] if 'job' in r else COMPREHENSION.format(tasks=r['tasks'])
        brief = COMMON.format(persona=r['persona'], command=command, copy=copy, steps=STEPS,
                              start=r['start'], job=job)
        (round_dir / f'{name}.brief').write_text(brief)
        if r['cli'] == 'claude':
            cmd = (f'claude -p --restricted --strict-mcp-config --tools Read Grep Glob Bash '
                   f'--allowedTools {sh(f"Bash({command}:*)")} --permission-prompts none '
                   f'--model {r["model"]} --no-session-persistence --output-format stream-json '
                   f'--verbose < {round_dir}/{name}.brief')
        elif r['cli'] == 'codex':
            cmd = (f'codex exec -m {r["model"]} -s workspace-write --skip-git-repo-check -C {copy} '
                   f'-o {round_dir}/{name}.report - < {round_dir}/{name}.brief')
        elif r['cli'] == 'grok':
            (copy / '.grok').mkdir(exist_ok=True)
            (copy / '.grok' / 'sandbox.toml').write_text(
                f'[profiles.review-loop-reader]\nextends = "strict"\nread_only = ["{HOME}"]\n')
            cmd = (f'grok -m {r["model"]} --sandbox review-loop-reader --always-approve '
                   f'--no-subagents --disable-web-search --output-format streaming-json '
                   f'-p "$(cat {round_dir}/{name}.brief)" < /dev/null')
        starts.append(fence(copy, name, round_dir, cmd))
    starts.append('wait')
    start = round_dir / 'start.sh'
    start.write_text('\n'.join(starts) + '\n')
    start.chmod(0o755)
    print(round_dir)


if __name__ == '__main__':
    main(sys.argv[1])
