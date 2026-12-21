"""Static, self-contained dashboard (no server, no external libraries).

The resume analysis runs in the browser: paste or load a .txt resume and matches,
gaps and 'learn next' recompute instantly against the embedded postings.
For PDF/DOCX upload use the Streamlit app (app/streamlit_app.py).
"""
from __future__ import annotations

import json

from . import config
from .skills import compiled_taxonomy

TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hiring Radar</title>
<style>
:root{--paper:#f2f5f4;--panel:#fff;--ink:#10222b;--muted:#5d6f78;--rule:#cbd6da;--blue:#0e6b8c;--blue2:#bcdbe6;--saffron:#c98600;--green:#1e8e5a;--red:#b23a3a}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
h1,h2{font-family:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;font-weight:600;letter-spacing:-.01em;margin:0}
h1{font-size:clamp(1.9rem,4.4vw,3rem);line-height:1.1;max-width:22ch}
h2{font-size:1.45rem;margin-bottom:.35rem}
main{max-width:1080px;margin:0 auto;padding:28px 20px 80px}
section{margin-top:44px}
.lede{color:var(--muted);max-width:62ch;margin:.5rem 0 0}
.hero{display:grid;grid-template-columns:1.1fr 1fr;gap:28px;align-items:start;margin-top:8px}
@media(max-width:820px){.hero{grid-template-columns:1fr}}
textarea{width:100%;min-height:210px;padding:12px;border:1px solid var(--rule);border-radius:6px;background:var(--panel);font:14px/1.45 ui-monospace,Menlo,Consolas,monospace;color:var(--ink);resize:vertical}
button,select,label.btn{font:inherit;padding:8px 14px;border-radius:6px;border:1px solid var(--blue);background:var(--blue);color:#fff;cursor:pointer}
button.ghost,label.btn{background:transparent;color:var(--blue)}
select{background:var(--panel);color:var(--ink);border-color:var(--rule)}
:focus-visible{outline:3px solid var(--saffron);outline-offset:2px}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:10px}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.chip{border:1px solid var(--rule);background:var(--panel);border-radius:99px;padding:2px 10px;font-size:.85rem}
.chip.mine{border-color:var(--saffron);background:#fff6df}
.stat{display:flex;gap:26px;flex-wrap:wrap;margin:14px 0}
.stat b{display:block;font-size:1.9rem;font-family:Georgia,serif}
.stat span{color:var(--muted);font-size:.85rem}
.note{border-left:4px solid var(--saffron);background:#fff8e6;padding:10px 14px;margin:14px 0;border-radius:0 6px 6px 0}
table{width:100%;border-collapse:collapse;background:var(--panel);border:1px solid var(--rule);font-size:.92rem}
th,td{padding:7px 10px;text-align:left;border-bottom:1px solid var(--rule);vertical-align:top}
th{background:#e9eff1;font-weight:600}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.wrap{overflow-x:auto}
.bar{display:grid;grid-template-columns:150px 1fr 96px;gap:10px;align-items:center;margin:5px 0;font-size:.92rem}
.track{position:relative;height:16px;background:#e3eaed;border-radius:3px}
.fill{position:absolute;inset:0 auto 0 0;background:var(--blue);border-radius:3px}
.fill.mine{background:var(--saffron)}
.ci{position:absolute;top:6px;height:4px;background:#0b2f3d;opacity:.55}
.pct{font-variant-numeric:tabular-nums;color:var(--muted);text-align:right}
.miss{color:var(--red)} .ok{color:var(--green)}
.tag{font-size:.78rem;border:1px solid var(--rule);border-radius:4px;padding:0 6px;margin-right:4px;background:#fff}
.filters{display:flex;gap:14px;flex-wrap:wrap;align-items:center;margin:12px 0}
.filters .grp{display:flex;gap:6px;align-items:center}
.seg button{background:var(--panel);color:var(--ink);border-color:var(--rule)}
.seg button[aria-pressed=true]{background:var(--blue);color:#fff;border-color:var(--blue)}
.seg button:disabled{opacity:.45;cursor:not-allowed}
footer{color:var(--muted);font-size:.85rem;margin-top:50px}
</style></head><body><main>

<header>
<h1>Which skill should you learn next for an analyst job?</h1>
<p class="lede">Paste your resume. Hiring Radar reads __N_JOBS__ source-dataset, de-duplicated analyst postings, finds the skills you already show, and ranks the missing skills by how many postings each one would move to a strong match.</p>
</header>

<div class="note" id="coverage"></div>

<section class="hero" aria-label="Resume analyzer">
 <div>
  <label for="resume"><strong>Your resume text</strong></label>
  <textarea id="resume" spellcheck="false"></textarea>
  <div class="row">
   <button id="go">Analyze resume</button>
   <label class="btn" for="file">Load .txt file</label><input id="file" type="file" accept=".txt,.md" hidden>
   <button class="ghost" id="clear">Clear</button>
  </div>
  <p class="lede" style="font-size:.85rem">Runs in your browser; nothing is uploaded. Starts with a demo resume. For PDF or DOCX, use the Streamlit app.</p>
 </div>
 <div>
  <strong>Skills found in your resume</strong>
  <div class="chips" id="mySkills"></div>
  <div class="stat" id="stats"></div>
 </div>
</section>

<section aria-label="Filters">
 <div class="filters">
  <div class="grp seg" id="marketSeg" role="group" aria-label="Market"></div>
  <div class="grp"><label for="level">Level</label>
   <select id="level"><option value="">All levels</option><option>Entry</option><option>Mid</option><option>Senior</option><option>Unspecified</option></select></div>
  <div class="grp"><label for="thr">Strong fit at</label>
   <select id="thr"><option>50</option><option selected>70</option><option>80</option></select>%</div>
 </div>
</section>

<section>
 <h2>Learn these next</h2>
 <p class="lede">"Unlocks" counts postings that would go from below your threshold to a strong match if you added just that skill.</p>
 <div class="wrap"><table id="roi"></table></div>
</section>

<section>
 <h2>Best-matching postings</h2>
 <div class="wrap"><table id="best"></table></div>
</section>

<section>
 <h2>What the market asks for</h2>
 <p class="lede">Share of postings that mention each skill, for the filters above. The dark line is the 95% confidence interval; your skills are orange.</p>
 <div id="demand"></div>
</section>

<footer id="foot"></footer>
</main>

<script type="application/json" id="data">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById('data').textContent);
const RX = D.skills.map(s => new RegExp(s.re));
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let market = '', mine = new Set();

function extract(text){
  const t = text.toLowerCase().replace(/\u00a0/g,' ');
  const out = new Set(); RX.forEach((rx,i)=>{ if(rx.test(t)) out.add(i); }); return out;
}
function wilson(k,n){ if(!n) return [0,0]; const z=1.96,p=k/n,d=1+z*z/n,c=(p+z*z/(2*n))/d,h=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return [100*(c-h),100*(c+h)]; }
function filtered(){ const lv=$('level').value; return D.jobs.filter(j=>(!market||j.m===market)&&(!lv||j.lv===lv)); }

function render(){
  const jobs = filtered(), thr = +$('thr').value, minSk = D.min_skills;
  $('mySkills').innerHTML = mine.size ? [...mine].sort((a,b)=>D.skills[a].n.localeCompare(D.skills[b].n)).map(i=>`<span class="chip mine">${esc(D.skills[i].n)}</span>`).join('') : '<span class="lede">No known skills detected yet.</span>';
  const usable = jobs.filter(j=>j.s.length>=minSk);
  const scored = usable.map(j=>{ const m=j.s.filter(i=>mine.has(i)).length; return {...j, mc:m, pct:100*m/j.s.length}; });
  const strong = scored.filter(j=>j.pct>=thr).length;
  const med = scored.length ? scored.map(j=>j.pct).sort((a,b)=>a-b)[Math.floor(scored.length/2)] : 0;
  $('stats').innerHTML = `<div><b>${jobs.length}</b><span>postings in view</span></div><div><b>${strong}</b><span>strong fits (${thr}%+)</span></div><div><b>${med.toFixed(0)}%</b><span>median match</span></div>`;

  // ROI
  const agg = {};
  scored.forEach(j=>j.s.forEach(i=>{ if(mine.has(i)) return;
    const a = agg[i] || (agg[i]={req:0,cross:0,gain:0}); const before=j.pct, after=before+100/j.s.length;
    a.req++; a.gain+=100/j.s.length; if(before<thr && after>=thr) a.cross++; }));
  const roi = Object.entries(agg).map(([i,a])=>({i:+i,...a})).sort((x,y)=>y.cross-x.cross||y.req-x.req).slice(0,10);
  $('roi').innerHTML = '<tr><th>Skill</th><th>Category</th><th class="n">Unlocks</th><th class="n">Postings needing it</th><th class="n">Avg match gain</th></tr>' +
    (roi.length ? roi.map(r=>`<tr><td>${esc(D.skills[r.i].n)}</td><td>${esc(D.skills[r.i].c)}</td><td class="n"><strong>${r.cross}</strong></td><td class="n">${r.req}</td><td class="n">+${(r.gain/r.req).toFixed(1)} pts</td></tr>`).join('') : '<tr><td colspan="5">Nothing to rank for this filter.</td></tr>');

  // best matches
  const best = scored.slice().sort((a,b)=>b.pct-a.pct||b.mc-a.mc).slice(0,15);
  $('best').innerHTML = '<tr><th>Role</th><th>Company</th><th>Location</th><th>Level</th><th class="n">Match</th><th>Missing</th></tr>' +
    (best.length ? best.map(j=>`<tr><td>${esc(j.t)}</td><td>${esc(j.c)}</td><td>${esc(j.l)} <span class="tag">${esc(j.m)}</span></td><td>${esc(j.lv)}</td><td class="n"><strong>${j.pct.toFixed(0)}%</strong></td><td class="miss">${esc(j.s.filter(i=>!mine.has(i)).map(i=>D.skills[i].n).join(', ')||'none')}</td></tr>`).join('') : '<tr><td colspan="6">No postings match these filters.</td></tr>');

  // demand
  const cnt = {}; jobs.forEach(j=>j.s.forEach(i=>cnt[i]=(cnt[i]||0)+1));
  const top = Object.entries(cnt).sort((a,b)=>b[1]-a[1]).slice(0,15), n = jobs.length;
  $('demand').innerHTML = top.map(([i,k])=>{ const p=100*k/n,[lo,hi]=wilson(k,n);
    return `<div class="bar"><span>${esc(D.skills[i].n)}</span><div class="track"><div class="fill ${mine.has(+i)?'mine':''}" style="width:${p}%"></div><div class="ci" style="left:${lo}%;width:${Math.max(hi-lo,.5)}%"></div></div><span class="pct">${p.toFixed(0)}% (${k})</span></div>`; }).join('') || '<p>No postings for this filter.</p>';
}

function analyze(){ mine = extract($('resume').value); render(); }
function buildMarketButtons(){
  const seg = $('marketSeg'), opts = [['', 'All markets', D.jobs.length]].concat(D.markets.map(m=>[m, m, D.jobs.filter(j=>j.m===m).length]));
  if(!D.markets.includes('India')) opts.push(['India','India',0]);
  seg.innerHTML = opts.map(([v,l,c])=>`<button data-v="${esc(v)}" aria-pressed="${v===market}" ${c===0?'disabled title="No India postings in the bundled data"':''}>${esc(l)} (${c})</button>`).join('');
  seg.querySelectorAll('button').forEach(b=>b.onclick=()=>{ market=b.dataset.v; buildMarketButtons(); render(); });
}
$('resume').value = D.sample;
$('go').onclick = analyze; $('level').onchange = render; $('thr').onchange = render;
$('clear').onclick = ()=>{ $('resume').value=''; analyze(); };
$('file').onchange = e => { const f=e.target.files[0]; if(!f) return; const r=new FileReader(); r.onload=()=>{ $('resume').value=r.result; analyze(); }; r.readAsText(f); };
$('coverage').innerHTML = D.coverage_html;
$('foot').textContent = D.footer;
buildMarketButtons(); analyze();
</script></body></html>
"""


def build_dashboard(jobs, job_skills, funnel):
    tax = [(s, c, rx.pattern) for s, c, rx in compiled_taxonomy()]
    idx = {s: i for i, (s, _, _) in enumerate(tax)}
    per_job = job_skills.groupby("job_id")["skill"].agg(list).to_dict()
    compact = []
    for r in jobs.itertuples():
        skills = sorted(idx[s] for s in per_job.get(r.job_id, []))  # may be empty: still counts in the denominator
        compact.append({"id": int(r.job_id), "t": r.title, "c": r.company, "l": r.location,
                        "m": r.market, "lv": r.level, "s": skills})
    markets = sorted({j["m"] for j in compact})
    n_india = int((jobs["market"] == "India").sum())
    dates = jobs["posted_date"].dropna()
    span = f"{dates.min()[:7]} to {dates.max()[:7]}" if len(dates) else "unknown dates"
    if n_india == 0:
        cov = ("<strong>Read this first:</strong> the bundled data has <strong>0 India postings</strong>. "
               f"It covers {', '.join(m for m in markets)} ({span}). Results describe those markets. "
               "Add India job files to <code>data/raw/india/</code> and run <code>python run_pipeline.py</code> to enable the India view.")
    else:
        cov = f"<strong>{n_india}</strong> India postings included, {len(jobs)} postings in total ({span})."
    payload = {
        "skills": [{"n": s, "c": c, "re": p} for s, c, p in tax],
        "jobs": compact, "markets": markets, "min_skills": config.MIN_SKILLS_FOR_RANKING,
        "sample": config.SAMPLE_RESUME.read_text(encoding="utf-8") if config.SAMPLE_RESUME.exists() else "",
        "coverage_html": cov,
        "footer": f"{funnel['scraped_rows']:,} scraped rows -> {funnel['unique_postings']:,} unique postings. Skill matching is keyword-based; mentions are not proof a skill is required.",
    }
    blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.replace("__DATA__", blob).replace("__N_JOBS__", f"{len(compact):,}")
    out = config.REPORTS / "dashboard.html"
    out.write_text(html, encoding="utf-8")
    return out
