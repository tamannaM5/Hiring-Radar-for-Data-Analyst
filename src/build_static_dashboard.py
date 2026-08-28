from pathlib import Path
import json

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
OUTPUT = REPORTS / "dashboard.html"


def records(frame):
    clean = frame.where(pd.notnull(frame), "")
    return clean.to_dict(orient="records")


def main():
    job_scores = pd.read_csv(PROCESSED / "job_match_scores.csv")
    skill_demand = pd.read_csv(PROCESSED / "skill_demand_summary.csv")
    category_demand = pd.read_csv(PROCESSED / "category_demand_summary.csv")
    skill_roi = pd.read_csv(PROCESSED / "skill_roi.csv")
    job_skills = pd.read_csv(PROCESSED / "job_skills.csv")

    payload = {
        "jobs": records(job_scores),
        "skills": records(skill_demand),
        "categories": records(category_demand),
        "roi": records(skill_roi),
        "jobSkills": records(job_skills),
    }

    html = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Hiring Radar Dashboard</title>
  <style>
    :root {
      --ink: #152033;
      --muted: #667085;
      --line: #d8e1ed;
      --panel: #ffffff;
      --bg: #f3f6fb;
      --soft-blue: #eaf2ff;
      --soft-green: #e9f8f3;
      --soft-orange: #fff3e8;
      --blue: #2563eb;
      --green: #0f766e;
      --purple: #6d28d9;
      --orange: #b45309;
      --red: #be123c;
      --shadow: 0 18px 38px rgba(24, 39, 75, 0.11);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family:Gabriela Stencil., Helvetica, sans-serif;
      color: var(--ink);
      background:
        linear-gradient(180deg, #eef4ff 0, #f6f8fb 290px, var(--bg) 100%);
      line-height: 1.45;
    }
    header {
      padding: 32px 34px 18px;
      background:
        linear-gradient(120deg, rgba(21, 32, 51, .97), rgba(15, 118, 110, .90)),
        radial-gradient(circle at 86% 14%, rgba(37, 99, 235, .45), transparent 32%);
      color: #fff;
    }
    .hero {
      max-width: 1380px;
      margin: 0 auto;
      display: grid;
      grid-template-columns: minmax(0, 1fr) 420px;
      gap: 24px;
      align-items: stretch;
    }
    .eyebrow {
      display: inline-flex;
      gap: 8px;
      align-items: center;
      padding: 6px 10px;
      border-radius: 999px;
      background: rgba(255,255,255,.13);
      border: 1px solid rgba(255,255,255,.22);
      font-size: 13px;
      margin-bottom: 14px;
    }
    h1 { margin: 0; font-size: 42px; letter-spacing: 0; }
    h2 { margin: 0 0 14px; font-size: 20px; }
    h3 { margin: 0 0 8px; font-size: 15px; }
    p { color: var(--muted); margin: 8px 0 0; max-width: 900px; }
    header p { color: rgba(255,255,255,.86); font-size: 16px; }
    main { max-width: 1380px; margin: 0 auto; padding: 20px 34px 46px; }
    section, .metric, .hero-card, .filter-bar {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: 0 10px 24px rgba(24,39,75,.05);
    }
    section { padding: 18px; }
    .hero-card {
      color: var(--ink);
      background: rgba(255,255,255,.96);
      padding: 18px;
      display: grid;
      gap: 14px;
    }
    .hero-card .label { color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }
    .hero-card strong { display: block; font-size: 30px; line-height: 1.1; }
    .hero-stat-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }
    .hero-stat {
      background: #f7fafc;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 12px;
    }
    .hero-stat b { display: block; font-size: 20px; margin-top: 4px; }
    .filter-bar {
      display: grid;
      grid-template-columns: 1.4fr 1fr 1fr 1fr auto;
      gap: 12px;
      padding: 14px;
      margin: -10px 0 18px;
      position: sticky;
      top: 0;
      z-index: 10;
      box-shadow: var(--shadow);
    }
    label { display: block; color: var(--muted); font-size: 12px; margin-bottom: 5px; }
    input, select, button {
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 10px 11px;
      background: #fff;
      color: var(--ink);
      font-size: 14px;
    }
    button {
      cursor: pointer;
      min-width: 102px;
      margin-top: 17px;
      border-color: var(--green);
      background: var(--green);
      color: #fff;
      font-weight: 700;
    }
    .metrics {
      display: grid;
      grid-template-columns: repeat(5, minmax(140px, 1fr));
      gap: 14px;
      margin-bottom: 18px;
    }
    .metric { padding: 16px; }
    .metric-label { color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }
    .metric-value { font-size: 27px; font-weight: 800; margin-top: 6px; }
    .metric-foot { color: var(--muted); font-size: 12px; margin-top: 6px; min-height: 17px; }
    .grid-main {
      display: grid;
      grid-template-columns: 1.2fr .8fr;
      gap: 18px;
      margin-top: 18px;
    }
    .grid-three {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 18px;
      margin-top: 18px;
    }
    .insight-strip {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 14px;
      margin-bottom: 18px;
    }
    .insight {
      border-radius: 8px;
      padding: 16px;
      border: 1px solid var(--line);
      background: linear-gradient(180deg, #fff, #f8fbff);
    }
    .insight:nth-child(2) { background: linear-gradient(180deg, #fff, var(--soft-green)); }
    .insight:nth-child(3) { background: linear-gradient(180deg, #fff, var(--soft-orange)); }
    .insight b { display: block; margin-bottom: 6px; }
    .bar-row {
      display: grid;
      grid-template-columns: 172px 1fr 48px;
      gap: 12px;
      align-items: center;
      margin: 11px 0;
      min-height: 28px;
    }
    .bar-label { font-size: 14px; color: var(--ink); overflow-wrap: anywhere; }
    .bar-track {
      background: #e8eef7;
      height: 14px;
      border-radius: 999px;
      overflow: hidden;
    }
    .bar-fill {
      height: 100%;
      border-radius: 999px;
      background: linear-gradient(90deg, var(--green), var(--blue));
      transition: width .25s ease;
    }
    .bar-value { text-align: right; color: var(--muted); font-size: 14px; }
    .roi-list, .role-list, .mode-list { display: grid; gap: 10px; }
    .roi-item, .role-card, .mode-card {
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 12px;
      background: #fff;
    }
    .roi-item {
      cursor: pointer;
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 10px;
      align-items: center;
    }
    .roi-item:hover, .roi-item.active {
      border-color: var(--green);
      background: var(--soft-green);
    }
    .roi-name { font-weight: 800; }
    .small { color: var(--muted); font-size: 13px; }
    .roi-count { color: var(--green); font-weight: 900; font-size: 18px; }
    .role-card {
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 8px;
    }
    .role-card strong { font-size: 14px; }
    .mode-card {
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 8px;
      align-items: center;
    }
    .tag {
      display: inline-block;
      padding: 4px 8px;
      background: #e0f2fe;
      color: #075985;
      border-radius: 999px;
      font-size: 12px;
      margin: 0 4px 4px 0;
      white-space: nowrap;
    }
    .tag.good { background: #dcfce7; color: #166534; }
    .tag.warn { background: #ffedd5; color: #9a3412; }
    .tag.bad { background: #ffe4e6; color: #9f1239; }
    .plan {
      display: grid;
      grid-template-columns: 32px 1fr;
      gap: 10px;
      margin: 12px 0;
      align-items: start;
    }
    .step {
      width: 28px;
      height: 28px;
      border-radius: 50%;
      background: var(--purple);
      color: #fff;
      display: grid;
      place-items: center;
      font-weight: 800;
      font-size: 13px;
    }
    .table-wrap { overflow-x: auto; }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
      min-width: 920px;
    }
    th, td {
      border-bottom: 1px solid var(--line);
      padding: 11px 9px;
      text-align: left;
      vertical-align: top;
    }
    th {
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: .03em;
      background: #f8fafc;
      position: sticky;
      top: 0;
    }
    tr:hover td { background: #f8fbff; }
    .score {
      display: inline-flex;
      width: 60px;
      justify-content: center;
      padding: 4px 8px;
      border-radius: 999px;
      font-weight: 800;
      background: #dcfce7;
      color: #166534;
    }
    .empty { color: var(--muted); padding: 18px 0; }
    .section-head {
      display: flex;
      align-items: start;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 8px;
    }
    .section-head p { margin: 0; font-size: 13px; }
    .pill {
      border: 1px solid var(--line);
      background: #f8fafc;
      color: var(--muted);
      padding: 5px 9px;
      border-radius: 999px;
      font-size: 12px;
      white-space: nowrap;
    }
    @media (max-width: 1100px) {
      .hero, .filter-bar, .metrics, .grid-main, .grid-three, .insight-strip {
        grid-template-columns: 1fr;
      }
      .filter-bar { position: static; margin-top: 14px; }
      button { margin-top: 0; }
    }
    @media (max-width: 720px) {
      header, main { padding-left: 16px; padding-right: 16px; }
      h1 { font-size: 32px; }
      .bar-row { grid-template-columns: 124px 1fr 38px; }
      .metrics { gap: 10px; }
      .metric-value { font-size: 24px; }
    }
  </style>
</head>
<body>
  <header>
    <div class="hero">
      <div>
        <div class="eyebrow">Portfolio Dashboard | Data Analyst Career Intelligence</div>
        <h1>Hiring Radar</h1>
        <p>Explore job-market demand, resume match strength, salary bands, and the skills that unlock the most data analyst opportunities.</p>
      </div>
      <div class="hero-card">
        <div>
          <span class="label">Best next skill</span>
          <strong id="heroRecommendation">Loading...</strong>
          <p id="heroReason" class="small">Analyzing skill ROI...</p>
        </div>
        <div class="hero-stat-grid">
          <div class="hero-stat"><span class="small">Top role fit</span><b id="heroRole">-</b></div>
          <div class="hero-stat"><span class="small">Best match</span><b id="heroBest">-</b></div>
        </div>
      </div>
    </div>
  </header>

  <main>
    <div class="filter-bar">
      <div>
        <label for="searchInput">Search jobs, companies, or skills</label>
        <input id="searchInput" type="search" placeholder="Try Power BI, Python, Product Analyst">
      </div>
      <div>
        <label for="roleFilter">Role</label>
        <select id="roleFilter"></select>
      </div>
      <div>
        <label for="modeFilter">Work mode</label>
        <select id="modeFilter"></select>
      </div>
      <div>
        <label for="matchFilter">Minimum match</label>
        <select id="matchFilter">
          <option value="0">Any match</option>
          <option value="40">40%+</option>
          <option value="50">50%+</option>
          <option value="60">60%+</option>
        </select>
      </div>
      <div>
        <button id="resetButton" type="button">Reset</button>
      </div>
    </div>

    <div class="metrics">
      <div class="metric"><div class="metric-label">Visible postings</div><div class="metric-value" id="mPostings">0</div><div class="metric-foot" id="mPostingsFoot"></div></div>
      <div class="metric"><div class="metric-label">Detected skills</div><div class="metric-value" id="mSkills">0</div><div class="metric-foot">skills in filtered jobs</div></div>
      <div class="metric"><div class="metric-label">Average match</div><div class="metric-value" id="mAvg">0%</div><div class="metric-foot">resume fit score</div></div>
      <div class="metric"><div class="metric-label">Best match</div><div class="metric-value" id="mBest">0%</div><div class="metric-foot" id="mBestFoot"></div></div>
      <div class="metric"><div class="metric-label">Salary midpoint</div><div class="metric-value" id="mSalary">-</div><div class="metric-foot">average visible jobs</div></div>
    </div>

    <div class="insight-strip" id="insightStrip"></div>

    <div class="grid-main">
      <section>
        <div class="section-head">
          <div>
            <h2>Most Demanded Skills</h2>
            <p>Skills mentioned most often in the filtered job postings.</p>
          </div>
          <span class="pill" id="skillPill">Top 12</span>
        </div>
        <div id="skillBars"></div>
      </section>
      <section>
        <div class="section-head">
          <div>
            <h2>Skill ROI Simulator</h2>
            <p>Click a missing skill to see role impact and learning advice.</p>
          </div>
        </div>
        <div class="roi-list" id="roiList"></div>
      </section>
    </div>

    <div class="grid-three">
      <section>
        <h2>Role Fit Ranking</h2>
        <div class="role-list" id="roleList"></div>
      </section>
      <section>
        <h2>Work Mode Mix</h2>
        <div class="mode-list" id="modeList"></div>
        <h2 style="margin-top:18px">Skill Categories</h2>
        <div id="categoryBars"></div>
      </section>
      <section>
        <h2>Action Plan</h2>
        <div id="skillDetail"></div>
        <div id="learningPlan"></div>
      </section>
    </div>

    <section style="margin-top:18px">
      <div class="section-head">
        <div>
          <h2>Best Matching Jobs</h2>
          <p id="jobCountNote">Showing jobs.</p>
        </div>
        <span class="pill">Sorted by match score</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>Role</th><th>Company</th><th>Location</th><th>Mode</th><th>Salary</th><th>Match</th><th>Missing Skills</th></tr>
          </thead>
          <tbody id="jobsTable"></tbody>
        </table>
      </div>
    </section>
  </main>

  <script id="dashboard-data" type="application/json">__DATA__</script>
  <script>
    const data = JSON.parse(document.getElementById("dashboard-data").textContent);
    const state = { search: "", role: "All", mode: "All", minMatch: 0, selectedSkill: null };

    const roleFilter = document.getElementById("roleFilter");
    const modeFilter = document.getElementById("modeFilter");
    const matchFilter = document.getElementById("matchFilter");
    const searchInput = document.getElementById("searchInput");
    const resetButton = document.getElementById("resetButton");

    function unique(values) {
      return [...new Set(values.filter(Boolean))].sort();
    }

    function escapeHtml(value) {
      return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
      }[char]));
    }

    function optionList(items) {
      return ["All", ...items].map(item => `<option value="${escapeHtml(item)}">${escapeHtml(item)}</option>`).join("");
    }

    function pct(value) {
      return `${Number(value || 0).toFixed(1)}%`;
    }

    function money(value) {
      const n = Number(value || 0);
      if (!n) return "-";
      if (n >= 10000000) return `${(n / 10000000).toFixed(1)} Cr`;
      if (n >= 100000) return `${(n / 100000).toFixed(1)} L`;
      return n.toLocaleString("en-IN");
    }

    function splitSkills(value) {
      if (!value) return [];
      return String(value).split(",").map(item => item.trim()).filter(Boolean);
    }

    function salaryMid(job) {
      return (Number(job.salary_min || 0) + Number(job.salary_max || 0)) / 2;
    }

    function filteredJobs() {
      const search = state.search.toLowerCase().trim();
      return data.jobs.filter(job => {
        const roleOk = state.role === "All" || job.title === state.role;
        const modeOk = state.mode === "All" || job.work_mode === state.mode;
        const matchOk = Number(job.match_percent || 0) >= Number(state.minMatch || 0);
        const haystack = `${job.title} ${job.company} ${job.location} ${job.work_mode} ${job.matched_skills} ${job.missing_skills} ${job.description}`.toLowerCase();
        return roleOk && modeOk && matchOk && (!search || haystack.includes(search));
      });
    }

    function skillCounts(jobs) {
      const visibleIds = new Set(jobs.map(job => Number(job.job_id)));
      const counts = new Map();
      data.jobSkills.forEach(item => {
        if (!visibleIds.has(Number(item.job_id))) return;
        const key = item.skill;
        const current = counts.get(key) || { skill: item.skill, category: item.category, posting_count: 0 };
        current.posting_count += 1;
        counts.set(key, current);
      });
      return [...counts.values()].sort((a, b) => b.posting_count - a.posting_count || a.skill.localeCompare(b.skill));
    }

    function categoryCounts(skills) {
      const map = new Map();
      skills.forEach(skill => {
        map.set(skill.category, (map.get(skill.category) || 0) + Number(skill.posting_count));
      });
      return [...map.entries()].map(([category, posting_count]) => ({ category, posting_count })).sort((a, b) => b.posting_count - a.posting_count);
    }

    function groupByRole(jobs) {
      const map = new Map();
      jobs.forEach(job => {
        const current = map.get(job.title) || { title: job.title, jobs: 0, totalMatch: 0, best: 0, salary: 0 };
        current.jobs += 1;
        current.totalMatch += Number(job.match_percent || 0);
        current.best = Math.max(current.best, Number(job.match_percent || 0));
        current.salary += salaryMid(job);
        map.set(job.title, current);
      });
      return [...map.values()].map(role => ({
        ...role,
        avgMatch: role.jobs ? role.totalMatch / role.jobs : 0,
        avgSalary: role.jobs ? role.salary / role.jobs : 0,
      })).sort((a, b) => b.avgMatch - a.avgMatch || b.jobs - a.jobs);
    }

    function renderBars(containerId, rows, labelKey, valueKey, limit = 12) {
      const container = document.getElementById(containerId);
      const sliced = rows.slice(0, limit);
      const max = Math.max(1, ...sliced.map(row => Number(row[valueKey] || 0)));
      container.innerHTML = sliced.length ? sliced.map(row => {
        const width = (Number(row[valueKey]) / max) * 100;
        return `<div class="bar-row">
          <div class="bar-label">${escapeHtml(row[labelKey])}</div>
          <div class="bar-track"><div class="bar-fill" style="width:${width.toFixed(1)}%"></div></div>
          <div class="bar-value">${escapeHtml(row[valueKey])}</div>
        </div>`;
      }).join("") : `<div class="empty">No matching results.</div>`;
    }

    function renderInsights(jobs, skills, roles) {
      const topSkill = skills[0]?.skill || "-";
      const topRole = roles[0]?.title || "-";
      const topGap = data.roi[0]?.skill || "-";
      document.getElementById("insightStrip").innerHTML = `
        <div class="insight"><b>Market signal</b><span class="tag good">${escapeHtml(topSkill)}</span><p class="small">Most frequent skill in the current view. Use it as the first resume keyword.</p></div>
        <div class="insight"><b>Best fit role</b><span class="tag">${escapeHtml(topRole)}</span><p class="small">This role has the strongest average resume match after filters.</p></div>
        <div class="insight"><b>Learning priority</b><span class="tag warn">${escapeHtml(topGap)}</span><p class="small">Highest ROI missing skill across the market sample.</p></div>
      `;
    }

    function renderRoiList() {
      const list = document.getElementById("roiList");
      const top = data.roi.slice(0, 8);
      if (!state.selectedSkill && top.length) state.selectedSkill = top[0].skill;
      list.innerHTML = top.map(item => {
        const active = item.skill === state.selectedSkill ? " active" : "";
        return `<div class="roi-item${active}" data-skill="${escapeHtml(item.skill)}">
          <div>
            <div class="roi-name">${escapeHtml(item.skill)}</div>
            <div class="small">${escapeHtml(item.category)}</div>
          </div>
          <div class="roi-count">${escapeHtml(item.jobs_unlocked)}</div>
        </div>`;
      }).join("");
      document.querySelectorAll(".roi-item").forEach(item => {
        item.addEventListener("click", () => {
          state.selectedSkill = item.dataset.skill;
          render();
        });
      });
    }

    function renderRoleList(roles) {
      const list = document.getElementById("roleList");
      list.innerHTML = roles.slice(0, 7).map(role => `
        <div class="role-card">
          <div><strong>${escapeHtml(role.title)}</strong><div class="small">${role.jobs} postings | Avg salary ${money(role.avgSalary)}</div></div>
          <span class="score">${pct(role.avgMatch)}</span>
        </div>
      `).join("") || `<div class="empty">No matching roles.</div>`;
    }

    function renderModes(jobs) {
      const map = new Map();
      jobs.forEach(job => map.set(job.work_mode, (map.get(job.work_mode) || 0) + 1));
      const total = Math.max(1, jobs.length);
      document.getElementById("modeList").innerHTML = [...map.entries()].sort((a, b) => b[1] - a[1]).map(([mode, count]) => `
        <div class="mode-card">
          <div><strong>${escapeHtml(mode)}</strong><div class="small">${pct((count / total) * 100)} of visible roles</div></div>
          <span class="tag">${count}</span>
        </div>
      `).join("") || `<div class="empty">No work mode data.</div>`;
    }

    function renderSkillDetail(jobs) {
      const skill = state.selectedSkill;
      const detail = document.getElementById("skillDetail");
      if (!skill) {
        detail.innerHTML = `<div class="empty">Select a skill from the simulator.</div>`;
        return;
      }
      const relevant = jobs.filter(job => splitSkills(job.missing_skills).includes(skill));
      const roleMap = new Map();
      relevant.forEach(job => roleMap.set(job.title, (roleMap.get(job.title) || 0) + 1));
      const topRoles = [...roleMap.entries()].sort((a, b) => b[1] - a[1]).slice(0, 4);
      detail.innerHTML = `
        <h3>${escapeHtml(skill)}</h3>
        <p><span class="tag warn">${relevant.length} visible jobs need this</span></p>
        <p class="small">Best role targets:</p>
        <div>${topRoles.length ? topRoles.map(([role, count]) => `<span class="tag">${escapeHtml(role)}: ${count}</span>`).join("") : `<span class="tag">No current filter matches</span>`}</div>
      `;
    }

    function renderLearningPlan() {
      const top = data.roi.slice(0, 3);
      document.getElementById("learningPlan").innerHTML = top.map((item, index) => `
        <div class="plan">
          <div class="step">${index + 1}</div>
          <div>
            <strong>${escapeHtml(item.skill)}</strong>
            <p class="small">Build one proof point using this skill. It appears in ${escapeHtml(item.jobs_unlocked)} postings.</p>
          </div>
        </div>
      `).join("");
    }

    function renderJobsTable(jobs) {
      const tbody = document.getElementById("jobsTable");
      const rows = jobs
        .slice()
        .sort((a, b) => Number(b.match_percent) - Number(a.match_percent) || Number(b.matched_skill_count) - Number(a.matched_skill_count))
        .slice(0, 16);
      tbody.innerHTML = rows.length ? rows.map(job => `
        <tr>
          <td><strong>${escapeHtml(job.title)}</strong></td>
          <td>${escapeHtml(job.company)}</td>
          <td>${escapeHtml(job.location)}</td>
          <td>${escapeHtml(job.work_mode)}</td>
          <td>${money(salaryMid(job))}</td>
          <td><span class="score">${pct(job.match_percent)}</span></td>
          <td>${splitSkills(job.missing_skills).slice(0, 5).map(skill => `<span class="tag warn">${escapeHtml(skill)}</span>`).join("")}</td>
        </tr>
      `).join("") : `<tr><td colspan="7">No jobs match the current filters.</td></tr>`;
      document.getElementById("jobCountNote").textContent = `Showing ${rows.length} of ${jobs.length} matching postings.`;
    }

    function render() {
      const jobs = filteredJobs();
      const skills = skillCounts(jobs);
      const categories = categoryCounts(skills);
      const roles = groupByRole(jobs);
      const matches = jobs.map(job => Number(job.match_percent || 0));
      const avg = matches.length ? matches.reduce((sum, value) => sum + value, 0) / matches.length : 0;
      const best = matches.length ? Math.max(...matches) : 0;
      const salaryValues = jobs.map(salaryMid).filter(Boolean);
      const avgSalary = salaryValues.length ? salaryValues.reduce((sum, value) => sum + value, 0) / salaryValues.length : 0;
      const bestJob = jobs.slice().sort((a, b) => Number(b.match_percent) - Number(a.match_percent))[0];

      document.getElementById("mPostings").textContent = jobs.length;
      document.getElementById("mPostingsFoot").textContent = `${data.jobs.length} total sample postings`;
      document.getElementById("mSkills").textContent = skills.length;
      document.getElementById("mAvg").textContent = pct(avg);
      document.getElementById("mBest").textContent = pct(best);
      document.getElementById("mBestFoot").textContent = bestJob ? bestJob.title : "";
      document.getElementById("mSalary").textContent = money(avgSalary);
      document.getElementById("heroRecommendation").textContent = data.roi[0]?.skill || "Add real postings";
      document.getElementById("heroReason").textContent = data.roi[0] ? `${data.roi[0].jobs_unlocked} jobs unlocked in the sample market.` : "Add more job postings for stronger signal.";
      document.getElementById("heroRole").textContent = roles[0]?.title || "-";
      document.getElementById("heroBest").textContent = pct(best);
      document.getElementById("skillPill").textContent = `${skills.length} skills found`;

      renderInsights(jobs, skills, roles);
      renderBars("skillBars", skills, "skill", "posting_count", 12);
      renderBars("categoryBars", categories, "category", "posting_count", 6);
      renderRoiList();
      renderRoleList(roles);
      renderModes(jobs);
      renderSkillDetail(jobs);
      renderLearningPlan();
      renderJobsTable(jobs);
    }

    function setup() {
      roleFilter.innerHTML = optionList(unique(data.jobs.map(job => job.title)));
      modeFilter.innerHTML = optionList(unique(data.jobs.map(job => job.work_mode)));

      searchInput.addEventListener("input", event => {
        state.search = event.target.value;
        render();
      });
      roleFilter.addEventListener("change", event => {
        state.role = event.target.value;
        render();
      });
      modeFilter.addEventListener("change", event => {
        state.mode = event.target.value;
        render();
      });
      matchFilter.addEventListener("change", event => {
        state.minMatch = Number(event.target.value);
        render();
      });
      resetButton.addEventListener("click", () => {
        state.search = "";
        state.role = "All";
        state.mode = "All";
        state.minMatch = 0;
        searchInput.value = "";
        roleFilter.value = "All";
        modeFilter.value = "All";
        matchFilter.value = "0";
        render();
      });
      render();
    }

    setup();
  </script>
</body>
</html>
"""
    html = html.replace("__DATA__", json.dumps(payload))
    REPORTS.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(html, encoding="utf-8")
    print(f"Created dashboard: {OUTPUT}")


if __name__ == "__main__":
    main()
