"""Build report.html, Frank's page for the design review, from page_data.py.

    python3 build_page.py [BEFORE.jpg AFTER.jpg]
"""
import base64
import json
import sys
from pathlib import Path

import page_data as d

HERE = Path(__file__).resolve().parent


def image(path):
    data = base64.b64encode(Path(path).read_bytes()).decode()
    return f'data:image/jpeg;base64,{data}'


def main(argv):
    shots = HERE / 'shots'
    before = argv[0] if len(argv) > 0 else shots / 'page-before.jpg'
    after = argv[1] if len(argv) > 1 else shots / 'page-after.jpg'
    data = {
        'stakes': d.STAKES, 'regions': d.REGIONS, 'rounds': d.ROUNDS,
        'made': d.DECISIONS_MADE, 'open': d.DECISIONS_OPEN, 'glossary': d.GLOSSARY,
        'before': image(before), 'after': image(after),
    }
    html = TEMPLATE.replace('/*DATA*/null', json.dumps(data, ensure_ascii=False))
    (HERE / 'report.html').write_text(html, encoding='utf-8')
    print(HERE / 'report.html')


TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dogspeak design review</title>
<style>
:root {
  --bg: #F3F1EB; --surface: #FAF9F5; --sunk: #E7E4DC; --ink: #1C1B19; --muted: #5E5B53;
  --line: #C9C4B8; --high: #dc3c3d; --high-ink: #fff; --med: #fbb315; --med-ink: #1c160a;
  --low: #8a877e; --good: #2C7A4F; --accent: #355C8A; --grid: #e2ded4;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #191917; --surface: #2B2B28; --sunk: #222220; --ink: #ECEAE3; --muted: #A8A59C;
    --line: #45443F; --low: #8f8c83; --good: #53c556; --accent: #8FB0D9; --grid: #303030;
  }
}
:root[data-theme="dark"] {
  --bg: #191917; --surface: #2B2B28; --sunk: #222220; --ink: #ECEAE3; --muted: #A8A59C;
  --line: #45443F; --low: #8f8c83; --good: #53c556; --accent: #8FB0D9; --grid: #303030;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink);
  font: 15px/1.5 "Segoe UI", system-ui, -apple-system, sans-serif; }
main { max-width: 980px; margin: 0 auto; padding: 24px 16px 64px; }
h1 { font-size: 24px; margin: 0 0 4px; } h2 { font-size: 18px; margin: 32px 0 10px; }
h3 { font-size: 15px; margin: 0 0 6px; }
.sub { color: var(--muted); margin: 0 0 18px; }
.card { background: var(--surface); border: 1px solid var(--line); border-radius: 8px; padding: 14px 16px; }
.stakes { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px; }
.stakes div b { display: block; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); }
.sev { display: inline-block; font-size: 11px; font-weight: 700; padding: 1px 7px; border-radius: 4px;
  letter-spacing: .03em; vertical-align: 1px; }
.sev.HIGH { background: var(--high); color: var(--high-ink); }
.sev.MEDIUM { background: var(--med); color: var(--med-ink); }
.sev.LOW { background: var(--sunk); color: var(--ink); border: 1px solid var(--line); }
.tag { font-size: 12px; color: var(--muted); border: 1px solid var(--line); border-radius: 10px; padding: 0 8px; white-space: nowrap; }
.tag.fix { border-color: var(--high); }
.tabs { display: flex; gap: 6px; flex-wrap: wrap; margin: 8px 0 14px; }
.tabs button { font: inherit; font-weight: 600; padding: 6px 14px; border-radius: 6px; cursor: pointer;
  border: 1px solid var(--line); background: var(--surface); color: var(--ink); }
.tabs button[aria-selected="true"] { background: var(--ink); color: var(--bg); border-color: var(--ink); }
.trend { display: grid; grid-template-columns: 1fr; gap: 10px; }
.chart svg { width: 100%; height: auto; display: block; }
.legend { display: flex; gap: 16px; font-size: 13px; color: var(--muted); margin-top: 6px; flex-wrap: wrap; }
.legend i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; }
.tip { position: fixed; pointer-events: none; background: var(--ink); color: var(--bg); font-size: 13px;
  padding: 5px 8px; border-radius: 5px; display: none; z-index: 5; max-width: 260px; }
.shots { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.shots figure { margin: 0; } .shots img { width: 100%; border-radius: 6px; border: 1px solid var(--line); }
.shots figcaption { font-size: 13px; color: var(--muted); margin-top: 4px; }
.map svg { width: 100%; height: auto; display: block; }
.finding { border-top: 1px solid var(--line); padding: 14px 0; display: grid; gap: 8px; }
.finding:first-child { border-top: 0; }
.finding .head { display: flex; gap: 8px; align-items: baseline; flex-wrap: wrap; }
.finding .head b { font-weight: 650; }
.flow { display: flex; flex-wrap: wrap; align-items: center; gap: 4px; font-size: 13px; }
.flow span.step { background: var(--sunk); border: 1px solid var(--line); border-radius: 5px; padding: 3px 8px; }
.flow span.step.bad { border: 2px solid var(--high); font-weight: 600; }
.flow span.arrow { color: var(--muted); }
.facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 4px 16px; font-size: 13.5px; }
.facts div b { color: var(--muted); font-weight: 600; }
.done { color: var(--good); font-weight: 600; font-size: 13.5px; }
details { margin-top: 10px; } summary { cursor: pointer; font-weight: 600; }
ul.lows { margin: 8px 0 0; padding-left: 20px; font-size: 14px; }
.decide table { width: 100%; border-collapse: collapse; font-size: 14px; }
.decide td { padding: 6px 4px; border-top: 1px solid var(--line); vertical-align: top; }
.decide td:first-child { font-weight: 600; width: 34%; }
.open { border: 2px solid var(--accent); }
dl.gloss { display: grid; grid-template-columns: max-content 1fr; gap: 4px 14px; font-size: 14px; margin: 0; }
dl.gloss dt { font-weight: 600; } dl.gloss dd { margin: 0; color: var(--muted); }
.note { font-size: 13.5px; color: var(--muted); }
@media (max-width: 640px) { .shots { grid-template-columns: 1fr; } dl.gloss { grid-template-columns: 1fr; } }
</style></head>
<body><main>
<h1>Dogspeak's Windows window: design review</h1>
<p class="sub">Can someone who has never seen Dogspeak do the everyday jobs by looking at the window,
without guessing or retrying, and does it look finished enough to trust?</p>

<section class="card stakes" id="stakes"></section>

<h2>How the rounds went</h2>
<div class="card chart"><div id="trend"></div>
<div class="legend"><span><i style="background:var(--high)"></i>HIGH: blocks a job or changes your text</span>
<span><i style="background:var(--med)"></i>MEDIUM: a guess, a retry, or unfinished</span>
<span><i style="border:2px solid var(--high);width:10px;height:10px"></i>outlined part: made or left by my own fixes</span></div>
<p class="note" id="trendnote"></p></div>

<h2>Before and now</h2>
<div class="shots"><figure><img id="before" alt="The window before the revision: logo and name in the top bar, flat New and Drafts, a boxed arrow on the microphone list."><figcaption>Before: 0.4.0 as you marked it up.</figcaption></figure>
<figure><img id="after" alt="The window now: no logo in the top bar, bordered buttons, microphone glyph, a two-row bottom bar, suggestions as notes."><figcaption>Now: after the last fixes (Linux fonts, no title bar).</figcaption></figure></div>

<h2>Decisions</h2>
<div class="card decide" id="decide"></div>

<h2>Each round</h2>
<div class="tabs" role="tablist" id="tabs"></div>
<div id="round"></div>

<h2>Words on this page</h2>
<div class="card"><dl class="gloss" id="gloss"></dl></div>
</main>
<div class="tip" id="tip"></div>
<script>
const D = /*DATA*/null;
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const ORIGIN = {there: 'already there', fix: 'from one of my fixes', revision: 'from my revision before round 1'};

$('stakes').innerHTML = [['What', D.stakes.what], ['Who relies on it', D.stakes.who],
  ['How it is used', D.stakes.use], ['What a failure costs', D.stakes.cost], ['When to stop', D.stakes.stop]]
  .map(([k, v]) => `<div><b>${k}</b>${esc(v)}</div>`).join('');
$('before').src = D.before; $('after').src = D.after;

// Trend: HIGH and MEDIUM per round, after the auditor's corrections.
(function trend() {
  const rows = D.rounds.map(r => {
    const c = s => r.findings.filter(f => f.sev === s);
    return {label: r.label, high: c('HIGH').length, med: c('MEDIUM').length,
      highFix: c('HIGH').filter(f => f.origin === 'fix').length,
      medFix: c('MEDIUM').filter(f => f.origin === 'fix').length, pending: !!r.pending};
  });
  const max = Math.max(4, ...rows.map(r => Math.max(r.high, r.med)));
  const W = 640, H = 220, L = 34, B = 30, T = 14, groupW = (W - L) / rows.length, bw = Math.min(46, groupW / 4);
  const y = v => T + (H - T - B) * (1 - v / max);
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Serious and medium findings per round">`;
  for (let v = 0; v <= max; v += Math.ceil(max / 4)) {
    s += `<line x1="${L}" x2="${W}" y1="${y(v)}" y2="${y(v)}" stroke="var(--grid)" stroke-width="1"/>`
       + `<text x="${L - 6}" y="${y(v) + 4}" text-anchor="end" font-size="11" fill="var(--muted)">${v}</text>`;
  }
  rows.forEach((r, i) => {
    const cx = L + groupW * i + groupW / 2;
    if (r.pending) {
      s += `<text x="${cx}" y="${y(max / 2)}" text-anchor="middle" font-size="13" fill="var(--muted)">running…</text>`;
    } else [['high', 'HIGH', 'var(--high)', r.high, r.highFix, -bw - 2], ['med', 'MEDIUM', 'var(--med)', r.med, r.medFix, 2]]
      .forEach(([k, name, col, v, fix, dx]) => {
        const x = cx + dx, top = y(v), h = y(0) - top;
        const tip = `${r.label}: ${v} ${name}` + (fix ? `, ${fix} from my own fixes` : '');
        s += `<g data-tip="${esc(tip)}"><rect x="${x - 4}" y="${T}" width="${bw + 8}" height="${H - T - B}" fill="transparent"/>`;
        if (v) s += `<path d="M${x},${y(0)} V${top + 4} q0,-4 4,-4 h${bw - 8} q4,0 4,4 V${y(0)} Z" fill="${col}"/>`;
        if (fix) { const ft = y(fix); s += `<rect x="${x + 1}" y="${ft + 1}" width="${bw - 2}" height="${y(0) - ft - 2}" fill="none" stroke="var(--ink)" stroke-width="2" stroke-dasharray="4 3"/>`; }
        s += `<text x="${x + bw / 2}" y="${top - 5}" text-anchor="middle" font-size="12" font-weight="600" fill="var(--ink)">${v}</text></g>`;
      });
    s += `<text x="${cx}" y="${H - 10}" text-anchor="middle" font-size="12" fill="var(--muted)">${r.label}</text>`;
  });
  $('trend').innerHTML = s + `<line x1="${L}" x2="${W}" y1="${y(0)}" y2="${y(0)}" stroke="var(--line)"/></svg>`;
  $('trendnote').textContent = 'Counts are after the auditor corrected my ratings. Round 2 rose because my '
    + 'round-1 fixes made new problems (dashed). Round 3 has fewer serious ones and no risk to your text; most '
    + 'of what is left is the keyboard falling into the wrong box. Round 4: one serious, fixed; the review stops here as agreed.';
  const tip = $('tip');
  $('trend').addEventListener('mousemove', e => {
    const g = e.target.closest('[data-tip]');
    if (!g) { tip.style.display = 'none'; return; }
    tip.textContent = g.dataset.tip; tip.style.display = 'block';
    tip.style.left = (e.clientX + 12) + 'px'; tip.style.top = (e.clientY + 12) + 'px';
  });
  $('trend').addEventListener('mouseleave', () => tip.style.display = 'none');
})();

$('decide').innerHTML = (D.open.length ? `<div class="card open"><h3>Your call</h3><table>${D.open.map(([q, r]) =>
  `<tr><td>${esc(q)}</td><td>${esc(r)}</td></tr>`).join('')}</table></div>` : '<p class="note">Nothing waiting on you right now.</p>')
  + `<h3 style="margin-top:12px">Already decided by you</h3><table>${D.made.map(([q, a]) =>
  `<tr><td>${esc(q)}</td><td>${esc(a)}</td></tr>`).join('')}</table>`;

function mapSvg(round) {
  const R = D.regions, W = 100, H = 64;
  const box = (x, y, w, h, label, dash) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="1.2" fill="var(--sunk)" stroke="var(--line)" stroke-width=".3"${dash ? ' stroke-dasharray="1 .8"' : ''}/>`
    + (label ? `<text x="${x + 1}" y="${y + 2.6}" font-size="1.9" fill="var(--muted)">${label}</text>` : '');
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Map of the window with each finding pinned where it lives">`;
  s += box(0, 0, 100, 64, '', false) + box(1, 1, 98, 8, 'Top bar')
    + box(2, 10, 68, 6, 'Status strip') + box(2, 17, 68, 25, 'Draft') + box(2, 43, 68, 5, 'Notices')
    + box(2, 49, 68, 9, 'Bottom buttons')
    + box(72, 10, 27, 48, 'Suggestions panel') + box(6, 22, 16, 14, 'Drafts list', true)
    + box(48, 22, 20, 14, 'Settings', true) + box(48, 59.5, 22, 3.8, 'Pill (over other apps)', true)
    + `<text x="1" y="61" font-size="1.9" fill="var(--muted)">⌨ Keyboard</text>`;
  const placed = {};
  round.findings.filter(f => f.sev !== 'LOW').forEach(f => {
    const [x, y] = R[f.region] || [50, 32]; const k = f.region; placed[k] = (placed[k] || 0) + 1;
    const n = placed[k] - 1, px = x + (n % 4) * 4.8, py = y + Math.floor(n / 4) * 4.2;
    const col = f.sev === 'HIGH' ? 'var(--high)' : 'var(--med)', ink = f.sev === 'HIGH' ? '#fff' : '#1c160a';
    s += `<g data-tip="${esc(f.id + ' · ' + f.sev + ': ' + f.title)}"><rect x="${px - 2.2}" y="${py - 1.7}" width="4.4" height="3.4" rx=".8" fill="${col}"`
      + (f.origin === 'fix' ? ' stroke="var(--ink)" stroke-width=".4" stroke-dasharray=".8 .5"' : '') + `/>`
      + `<text x="${px}" y="${py + .8}" text-anchor="middle" font-size="1.9" font-weight="700" fill="${ink}">${f.id}</text></g>`;
  });
  return s + '</svg>';
}

function roundView(i) {
  const r = D.rounds[i];
  document.querySelectorAll('#tabs button').forEach((b, j) => b.setAttribute('aria-selected', String(i === j)));
  if (r.pending) { $('round').innerHTML = `<div class="card"><h3>${r.label}</h3><p>${esc(r.summary)}</p></div>`; return; }
  const order = {HIGH: 0, MEDIUM: 1, LOW: 2};
  const main = r.findings.filter(f => f.sev !== 'LOW').sort((a, b) => order[a.sev] - order[b.sev]);
  $('round').innerHTML = `<div class="card"><h3>${r.label}: ${esc(r.version)}</h3>
    <p>${esc(r.summary)}</p><p class="note">${esc(r.readers)}</p>
    <div class="map">${mapSvg(r)}</div><p class="note">Hover a pin for its finding. Dashed outline: made or left by one of my fixes.</p></div>
    <div class="card" style="margin-top:12px">${main.map(f => `<div class="finding">
      <div class="head"><span class="sev ${f.sev}">${f.sev}</span><b>${esc(f.title)}</b>
      <span class="tag ${f.origin === 'fix' ? 'fix' : ''}">${ORIGIN[f.origin]}</span>
      <span class="tag">${f.reach === 'now' ? 'how you use it now' : 'a setup you don\'t use'}</span></div>
      <div class="flow">${f.flow.map((st, k) => `<span class="step${k === f.bad ? ' bad' : ''}">${esc(st)}</span>`).join('<span class="arrow">→</span>')}</div>
      <div class="facts"><div><b>Who:</b> ${esc(f.who)}</div><div><b>You'd see:</b> ${esc(f.see)}</div>
      <div><b>At risk:</b> ${esc(f.risk)}</div><div><b>Fixing it:</b> ${esc(f.fix)}</div></div>
      <div class="done">✓ ${esc(f.status)}</div></div>`).join('')}
    <details><summary>${r.lows.length} LOW findings</summary><ul class="lows">${r.lows.map(l => `<li>${esc(l)}</li>`).join('')}</ul></details>
    <details><summary>Thrown out: faults in my test tool</summary><p class="note">${esc(r.driver)}</p></details></div>`;
  const tip = $('tip'), m = document.querySelector('#round .map');
  m.addEventListener('mousemove', e => { const g = e.target.closest('[data-tip]');
    if (!g) { tip.style.display = 'none'; return; } tip.textContent = g.dataset.tip; tip.style.display = 'block';
    tip.style.left = (e.clientX + 12) + 'px'; tip.style.top = (e.clientY + 12) + 'px'; });
  m.addEventListener('mouseleave', () => tip.style.display = 'none');
}
$('tabs').innerHTML = D.rounds.map((r, i) => `<button role="tab" data-i="${i}">${r.label}</button>`).join('');
$('tabs').addEventListener('click', e => { const b = e.target.closest('button'); if (b) roundView(+b.dataset.i); });
const latest = D.rounds.map(r => !r.pending).lastIndexOf(true);
roundView(latest < 0 ? 0 : latest);
$('gloss').innerHTML = D.glossary.map(([t, x]) => `<dt>${esc(t)}</dt><dd>${esc(x)}</dd>`).join('');
</script>
</body></html>
"""

if __name__ == '__main__':
    main(sys.argv[1:])
