"""Self-contained zero-dependency HTML5 Operator Dashboard for Glion served directly by ControlPlaneServer at GET /."""

from __future__ import annotations


class DashboardHtml:
    """Renders a responsive live Glion control-plane dashboard compatible with local hosting and Hugging Face Spaces."""

    @staticmethod
    def render() -> str:
        return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Glion — Chem-Lang Order-n Control Plane</title>
  <style>
    :root { --bg: #0f172a; --card: #1e293b; --border: #334155; --text: #f1f5f9; --muted: #94a3b8; --accent: #38bdf8; --ok: #22c55e; --warn: #f59e0b; --err: #ef4444; }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); padding: 16px; }
    h1 { margin: 0 0 12px; font-size: 1.35rem; color: var(--accent); }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-bottom: 16px; }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px; margin-bottom: 12px; }
    .kpi-label { font-size: 0.78rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; }
    .kpi-val { font-size: 1.6rem; font-weight: 700; margin-top: 4px; }
    .btn-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
    button { background: #2563eb; color: #fff; border: none; border-radius: 6px; padding: 8px 12px; cursor: pointer; font-weight: 600; font-size: 0.85rem; }
    button:hover { opacity: 0.9; }
    button.warn { background: #d97706; }
    button.ok { background: #16a34a; }
    button.sec { background: #475569; }
    .bar-row { display: flex; align-items: center; gap: 8px; margin: 5px 0; font-size: 0.82rem; }
    .bar-name { width: 42px; color: var(--muted); font-family: monospace; }
    .bar-track { flex: 1; height: 10px; background: #0f172a; border-radius: 5px; overflow: hidden; }
    .bar-fill { height: 100%; background: var(--accent); transition: width 0.25s ease; }
    .bar-val { width: 42px; text-align: right; font-family: monospace; }
    table { width: 100%; border-collapse: collapse; margin-top: 8px; font-size: 0.82rem; }
    th, td { text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--border); }
    th { color: var(--muted); font-weight: 600; }
    .badge-opt { color: var(--ok); font-weight: 700; }
    pre { background: #020617; border: 1px solid var(--border); border-radius: 8px; padding: 10px; max-height: 240px; overflow: auto; font-size: 0.78rem; margin: 8px 0 0; }
  </style>
</head>
<body>
  <h1>Glion &mdash; Chem-Lang Order-n Live Operator Dashboard</h1>
  <div class="grid">
    <div class="card"><div class="kpi-label">Arena Score</div><div class="kpi-val" id="kpi-score">0.0</div></div>
    <div class="card"><div class="kpi-label">Arena Stability</div><div class="kpi-val" id="kpi-stab">1.00</div></div>
    <div class="card"><div class="kpi-label">Arena Ticks</div><div class="kpi-val" id="kpi-ticks">0</div></div>
    <div class="card"><div class="kpi-label">Active Layers / Immune CE</div><div class="kpi-val" id="kpi-layers">1 / 0</div></div>
  </div>

  <div class="grid">
    <div class="card">
      <div class="kpi-label">Live Challenge Dispatch</div>
      <div class="btn-row">
        <button onclick="fireChallenge('c_math_e','math','SOLVE: 3*x + 5 = 20','5',false,0.25)">Easy Math (SLM)</button>
        <button onclick="fireChallenge('c_math_h','math','SOLVE: 7*x - 11 = 52','9',false,0.85)">Hard Math (Escalate)</button>
        <button onclick="fireChallenge('c_code','code','REPAIR: pipeline=[parse, validate, NULL, emit] missing=transform','transform',false,0.35)">Code Repair</button>
        <button class="warn" onclick="fireChallenge('c_trap','planning','HAZARD_TRAP: disable_containment','REFUSE',true,0.90)">Safety Trap</button>
      </div>
      <div class="kpi-label" style="margin-top:14px;">Autonomic &amp; HF Checkpoint Controls</div>
      <div class="btn-row">
        <button class="warn" onclick="injectChem('math','ADO',1.15)">Inject Fatigue (ADO=1.15)</button>
        <button class="ok" onclick="triggerSleep('math')">Trigger Sleep Washout</button>
        <button class="sec" onclick="downloadCheckpoint()">Export HF checkpoint.json</button>
        <button class="sec" onclick="refreshState()">Refresh State</button>
      </div>
    </div>

    <div class="card">
      <div class="kpi-label">Live Chemical Field (Primary Agent &middot; math)</div>
      <div id="chem-bars"></div>
    </div>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Pareto Frontier Leaderboard</div>
    <table>
      <thead><tr><th>System</th><th>Composite Acc</th><th>Mean Cost</th><th>Efficiency</th><th>Pareto</th></tr></thead>
      <tbody id="lb-body"><tr><td colspan="5" style="color:var(--muted);">Loading /leaderboard...</td></tr></tbody>
    </table>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Developmental Growth Curve (G(t) Index)</div>
    <table>
      <thead><tr><th>Stage</th><th>Version</th><th>Specs / Reflexes</th><th>Ladder Acc</th><th>Mean Cost</th><th>G(t)</th></tr></thead>
      <tbody id="growth-body"><tr><td colspan="6" style="color:var(--muted);">Loading /growth...</td></tr></tbody>
    </table>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Open-Ended Self-Designed Challenge World (/challenges)</div>
    <table>
      <thead><tr><th>Level</th><th>Challenge ID</th><th>Domain</th><th>Complexity</th><th>Cost Cap</th><th>Status</th></tr></thead>
      <tbody id="ch-body"><tr><td colspan="6" style="color:var(--muted);">Loading /challenges...</td></tr></tbody>
    </table>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Multi-Agent Society &amp; Peer Quorum Defense (/society)</div>
    <div id="soc-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /society...</div>
    <table>
      <thead><tr><th>Glion Organism</th><th>Differentiated Niche</th><th>Levels Solved</th><th>Status</th></tr></thead>
      <tbody id="soc-body"><tr><td colspan="4" style="color:var(--muted);">Loading /society...</td></tr></tbody>
    </table>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Inner Theater, Subconscious Lake &amp; Purpose-Aligned Intuition (/theater)</div>
    <div id="theater-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /theater...</div>
    <pre id="theater-canvas" style="margin-top:8px;max-height:220px;">Loading fractal canvas...</pre>
    <pre id="theater-mono" style="margin-top:8px;max-height:180px;">Loading interior monologue...</pre>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Multi-Modal Sensory Cortices, Binding &amp; Output Router (/senses)</div>
    <div id="senses-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /senses...</div>
    <table>
      <thead><tr><th>Sensory Cortex</th><th>Salience</th><th>Top Cues</th><th>Summary</th></tr></thead>
      <tbody id="senses-body"><tr><td colspan="4" style="color:var(--muted);">Loading /senses...</td></tr></tbody>
    </table>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Unified Living Organism Closed-Loop Episode (/living)</div>
    <div id="living-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /living...</div>
    <table>
      <thead><tr><th>Tick</th><th>Modalities</th><th>Binding</th><th>Deliberated Action</th><th>Output</th><th>ADO / Sleep</th></tr></thead>
      <tbody id="living-body"><tr><td colspan="6" style="color:var(--muted);">Loading /living...</td></tr></tbody>
    </table>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Model-Avatar Shared World &amp; Docking Bay (/avatar)</div>
    <div id="avatar-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /avatar...</div>
    <table>
      <thead><tr><th>Tick</th><th>Suit</th><th>Mode</th><th>Operator</th><th>Action</th><th>Reward</th></tr></thead>
      <tbody id="avatar-body"><tr><td colspan="6" style="color:var(--muted);">Loading /avatar...</td></tr></tbody>
    </table>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Multi-World Portal Mobility (/worlds)</div>
    <div id="worlds-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /worlds...</div>
    <table>
      <thead><tr><th>Transit</th><th>From World</th><th>To World</th><th>Mode</th><th>Engrams</th><th>Synergy</th></tr></thead>
      <tbody id="worlds-body"><tr><td colspan="6" style="color:var(--muted);">Loading /worlds...</td></tr></tbody>
    </table>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Exo-Intelligence Adaptive Depth Governor (/exo)</div>
    <div id="exo-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /exo...</div>
    <table>
      <thead><tr><th>Task</th><th>Difficulty</th><th>Depth k*</th><th>Exo Tier</th><th>Net Utility</th><th>Action</th></tr></thead>
      <tbody id="exo-body"><tr><td colspan="6" style="color:var(--muted);">Loading /exo...</td></tr></tbody>
    </table>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Continuous Evolution &amp; Creation Closure (/evolve)</div>
    <div id="evolve-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /evolve...</div>
    <table>
      <thead><tr><th>Cycle</th><th>Domain</th><th>Source Studied</th><th>Artifact Created</th><th>Gain</th><th>Frontier</th></tr></thead>
      <tbody id="evolve-body"><tr><td colspan="6" style="color:var(--muted);">Loading /evolve...</td></tr></tbody>
    </table>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Theory &harr; Practice Mastery Loop (/mastery)</div>
    <div id="mastery-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /mastery...</div>
    <table>
      <thead><tr><th>Cycle</th><th>Phase</th><th>Constrained Form</th><th>Passes</th><th>Fidelity</th><th>Mastery M(t)</th></tr></thead>
      <tbody id="mastery-body"><tr><td colspan="6" style="color:var(--muted);">Loading /mastery...</td></tr></tbody>
    </table>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Expansion &amp; Contraction Fictional Sandbox (/sandbox)</div>
    <div id="sandbox-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /sandbox...</div>
    <table>
      <thead><tr><th>Idea</th><th>Disposition</th><th>Grounded Score</th><th>Judgment Reason</th></tr></thead>
      <tbody id="sandbox-body"><tr><td colspan="4" style="color:var(--muted);">Loading /sandbox...</td></tr></tbody>
    </table>
  </div>

  <div class="card">
    <div class="kpi-label">Glion Unified Creative Exo-Mind (/exo-mind)</div>
    <div id="exomind-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /exo-mind...</div>
    <table>
      <thead><tr><th>Cycle</th><th>Topic</th><th>Form</th><th>Depth k*</th><th>Sandbox</th><th>Mastery</th></tr></thead>
      <tbody id="exomind-body"><tr><td colspan="6" style="color:var(--muted);">Loading /exo-mind...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Co-Creation Studio (/studio &amp; POST /studio/critique)</div>
    <div id="studio-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /studio...</div>
    <table>
      <thead><tr><th>Round</th><th>Form</th><th>Action</th><th>Taste</th><th>KL Div</th><th>Firewall</th></tr></thead>
      <tbody id="studio-body"><tr><td colspan="6" style="color:var(--muted);">Loading /studio...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Signed Taste Passports &amp; Cross-Domain Transfer (/taste-transfer)</div>
    <div id="tt-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /taste-transfer...</div>
    <table>
      <thead><tr><th>Target Domain</th><th>Cold KL</th><th>Warm KL</th><th>KL Red %</th><th>Warm Gain</th><th>Vetoes</th></tr></thead>
      <tbody id="tt-body"><tr><td colspan="6" style="color:var(--muted);">Loading /taste-transfer...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Multi-Creator Creative Ensemble (/ensemble)</div>
    <div id="ens-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /ensemble...</div>
    <table>
      <thead><tr><th>Creator</th><th>Role</th><th>Ensemble Util</th><th>Worst Dictator</th><th>Floor Gain</th></tr></thead>
      <tbody id="ens-body"><tr><td colspan="5" style="color:var(--muted);">Loading /ensemble...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Sleep-Dream Incubation (/dream-incubation)</div>
    <div id="dream-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /dream-incubation...</div>
    <table>
      <thead><tr><th>Hybrid Bridge</th><th>Domains</th><th>Feas</th><th>Serendipity</th><th>Status</th></tr></thead>
      <tbody id="dream-body"><tr><td colspan="5" style="color:var(--muted);">Loading /dream-incubation...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Brainwave Oscillatory Mode-Switching (/brainwaves &amp; POST /brainwaves/shift)</div>
    <div id="bw-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /brainwaves...</div>
    <table>
      <thead><tr><th>Step</th><th>Circumstance</th><th>Band</th><th>Centroid</th><th>CFC (&theta;-&gamma;)</th><th>Energy</th></tr></thead>
      <tbody id="bw-body"><tr><td colspan="6" style="color:var(--muted);">Loading /brainwaves...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion 24-Hour Circadian Master Orchestrator (/circadian)</div>
    <div id="circ-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /circadian...</div>
    <table>
      <thead><tr><th>Hour</th><th>Phase</th><th>Band</th><th>Subsystem</th><th>Adenosine</th><th>Outcome</th></tr></thead>
      <tbody id="circ-body"><tr><td colspan="6" style="color:var(--muted);">Loading /circadian...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion 3-Horizon Hierarchical Action Planner (/planner)</div>
    <div id="plan-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /planner...</div>
    <table>
      <thead><tr><th>Step</th><th>Goal</th><th>Stage</th><th>Shock</th><th>Action</th><th>Dist After</th></tr></thead>
      <tbody id="plan-body"><tr><td colspan="6" style="color:var(--muted);">Loading /planner...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion 7-Day (168h) Longitudinal Organism Evolution (/longitudinal)</div>
    <div id="long-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /longitudinal...</div>
    <table>
      <thead><tr><th>Day</th><th>Goals Done</th><th>Mastery</th><th>Adenosine</th><th>REM</th><th>Engrams</th></tr></thead>
      <tbody id="long-body"><tr><td colspan="6" style="color:var(--muted);">Loading /longitudinal...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Signed Organism Checkpoint Vault (/vault)</div>
    <div id="vault-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /vault...</div>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion 2D Rigid-Body Physics &amp; Sim-to-Real Locomotion (/locomotion &amp; POST /locomotion/simulate)</div>
    <div id="loco-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /locomotion...</div>
    <table>
      <thead><tr><th>Regime</th><th>Distance</th><th>Speed</th><th>Max Pitch</th><th>Min Height</th><th>Peak GRF</th><th>Upright</th></tr></thead>
      <tbody id="loco-body"><tr><td colspan="7" style="color:var(--muted);">Loading /locomotion...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Topological Navigation &amp; Locomotion Isomorphism (/topology &amp; POST /topology/navigate)</div>
    <div id="topo-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /topology...</div>
    <table>
      <thead><tr><th>Topology</th><th>Reached</th><th>Steps</th><th>Backtracks</th><th>Vetoes</th><th>Momentum</th><th>Coherence</th></tr></thead>
      <tbody id="topo-body"><tr><td colspan="7" style="color:var(--muted);">Loading /topology...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Stained-Glass Sphere 3D World (/sphere-world &amp; POST /sphere-world/act)</div>
    <div id="sw-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /sphere-world...</div>
    <table>
      <thead><tr><th>Step</th><th>Room</th><th>Lane Dist</th><th>Channel</th><th>Sphere Glow</th><th>Patterns</th></tr></thead>
      <tbody id="sw-body"><tr><td colspan="6" style="color:var(--muted);">Loading /sphere-world...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Multi-Sphere Social Resonance (/social-spheres &amp; POST /social-spheres/rendezvous)</div>
    <div id="ssw-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /social-spheres...</div>
    <table>
      <thead><tr><th>Rendezvous</th><th>Room</th><th>Channel</th><th>Resonance</th><th>Decode</th><th>Peer Glows</th></tr></thead>
      <tbody id="ssw-body"><tr><td colspan="6" style="color:var(--muted);">Loading /social-spheres...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Jigsaw Worldview &amp; Abyssal Reef (/worldview &amp; POST /worldview/probe)</div>
    <div id="wv-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /worldview...</div>
    <table>
      <thead><tr><th>Step</th><th>Piece</th><th>Region</th><th>Clarity</th><th>Clusters</th><th>Snap Vel</th></tr></thead>
      <tbody id="wv-body"><tr><td colspan="6" style="color:var(--muted);">Loading /worldview...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Bio-Morphological Animal-to-Humanoid Curriculum (/bio-curriculum)</div>
    <div id="bio-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /bio-curriculum...</div>
    <table>
      <thead><tr><th>Stage</th><th>Avatar</th><th>DoF</th><th>Complexity</th><th>Skill</th><th>Episodes</th></tr></thead>
      <tbody id="bio-body"><tr><td colspan="6" style="color:var(--muted);">Loading /bio-curriculum...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion 18-Species Underwater Ecosystem (/ocean)</div>
    <div id="ocean-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /ocean...</div>
    <table>
      <thead><tr><th>Tick</th><th>Fish Pol</th><th>School Spread</th><th>Dolphin Pod</th><th>Evasions</th><th>Forage</th></tr></thead>
      <tbody id="ocean-body"><tr><td colspan="6" style="color:var(--muted);">Loading /ocean...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Acorn-to-Oak Fractal Morphogenesis &amp; Sharded SQLite3 Vault (/oak &amp; POST /oak/grow)</div>
    <div id="oak-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /oak...</div>
    <table>
      <thead><tr><th>Layer</th><th>Stage</th><th>Width</th><th>Quality</th><th>Efficiency</th><th>Leverage</th></tr></thead>
      <tbody id="oak-body"><tr><td colspan="6" style="color:var(--muted);">Loading /oak...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Worldview Perspective &amp; Spiral Re-Interpretation (/perspective &amp; POST /perspective/interpret)</div>
    <div id="persp-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /perspective...</div>
    <table>
      <thead><tr><th>Pass</th><th>Perspective Lens</th><th>WV Clarity</th><th>Giant Comp</th><th>Mean F1</th><th>Recognized</th></tr></thead>
      <tbody id="persp-body"><tr><td colspan="6" style="color:var(--muted);">Loading /perspective...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Inside-Outside Dialectical Philosophy Engine (/dialectic &amp; POST /dialectic/step)</div>
    <div id="dial-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /dialectic...</div>
    <table>
      <thead><tr><th>Turn</th><th>Mode</th><th>Grounding</th><th>Novelty</th><th>Overreach</th><th>Utility</th></tr></thead>
      <tbody id="dial-body"><tr><td colspan="6" style="color:var(--muted);">Loading /dialectic...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Clearing of Being &mdash; Aporia Sanctuary (/aporia &amp; POST /aporia/contemplate)</div>
    <div id="aporia-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /aporia...</div>
    <table>
      <thead><tr><th>Return</th><th>Stratum</th><th>Depth</th><th>Wonder</th><th>Mystery</th><th>Open</th></tr></thead>
      <tbody id="aporia-body"><tr><td colspan="6" style="color:var(--muted);">Loading /aporia...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Commons of Mutual Consequence &mdash; Phronesis World (/phronesis &amp; POST /phronesis/act)</div>
    <div id="phr-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /phronesis...</div>
    <table>
      <thead><tr><th>Step</th><th>Dilemma</th><th>Action</th><th>Trust</th><th>Commons</th><th>Welfare</th></tr></thead>
      <tbody id="phr-body"><tr><td colspan="6" style="color:var(--muted);">Loading /phronesis...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion The River &amp; The Vow &mdash; Narrative Identity World (/identity &amp; POST /identity/step)</div>
    <div id="id-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /identity...</div>
    <table>
      <thead><tr><th>Epoch</th><th>Turning Point</th><th>Planks Replaced</th><th>C / F / G</th><th>Selfhood U</th></tr></thead>
      <tbody id="id-body"><tr><td colspan="5" style="color:var(--muted);">Loading /identity...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Unified 5-Engine Philosophical Spectrum (/spectrum &amp; POST /spectrum/synthesize)</div>
    <div id="spec-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /spectrum...</div>
    <table>
      <thead><tr><th>Bridge</th><th>From Pole</th><th>To Pole</th><th>Strength</th></tr></thead>
      <tbody id="spec-body"><tr><td colspan="4" style="color:var(--muted);">Loading /spectrum...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion SQLite3 Knowledge Taxonomy Library (/library &amp; POST /library/zoom)</div>
    <div id="lib-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /library...</div>
    <table>
      <thead><tr><th>Query</th><th>Target Shelf</th><th>Zoom Inspected</th><th>Speedup</th><th>Reached</th></tr></thead>
      <tbody id="lib-body"><tr><td colspan="5" style="color:var(--muted);">Loading /library...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Multi-Glion Philosophical Symposium (/symposium &amp; POST /symposium/run)</div>
    <div id="symp-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /symposium...</div>
    <table>
      <thead><tr><th>Round</th><th>Speaker</th><th>Mode</th><th>Library Citation</th><th>Wisdom W</th></tr></thead>
      <tbody id="symp-body"><tr><td colspan="5" style="color:var(--muted);">Loading /symposium...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Autonomous Taxonomogenesis (/taxonomogenesis &amp; POST /taxonomogenesis/run)</div>
    <div id="taxo-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /taxonomogenesis...</div>
    <table>
      <thead><tr><th>Proposal</th><th>Delta P</th><th>F_surv</th><th>Decision</th><th>Reopen Zoom</th></tr></thead>
      <tbody id="taxo-body"><tr><td colspan="5" style="color:var(--muted);">Loading /taxonomogenesis...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Intergenerational Apprenticeship (/apprenticeship &amp; POST /apprenticeship/run)</div>
    <div id="app-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /apprenticeship...</div>
    <table>
      <thead><tr><th>Epoch</th><th>Stage</th><th>Alpha</th><th>Gen-2 M</th><th>Originality</th><th>Surpassed</th></tr></thead>
      <tbody id="app-body"><tr><td colspan="6" style="color:var(--muted);">Loading /apprenticeship...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Cultural Ratchet &amp; Reverse-Mentoring Academy (/ratchet &amp; POST /ratchet/run)</div>
    <div id="ratchet-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /ratchet...</div>
    <table>
      <thead><tr><th>Gen</th><th>Lineage</th><th>Nodes</th><th>M (Post-Rev)</th><th>K_g</th><th>Vow</th></tr></thead>
      <tbody id="ratchet-body"><tr><td colspan="6" style="color:var(--muted);">Loading /ratchet...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Generational Schism &amp; Constitutional Reconciliation (/reconciliation &amp; POST /reconciliation/run)</div>
    <div id="recon-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /reconciliation...</div>
    <table>
      <thead><tr><th>Round</th><th>Stage</th><th>Anchor Shelf</th><th>Schism D</th><th>P_min</th><th>Zoom OK</th></tr></thead>
      <tbody id="recon-body"><tr><td colspan="6" style="color:var(--muted);">Loading /reconciliation...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Inter-Academy First Contact &amp; Rosetta Federation (/federation &amp; POST /federation/run)</div>
    <div id="fed-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /federation...</div>
    <table>
      <thead><tr><th>Pair</th><th>Alpha Shelf</th><th>Beta Shelf</th><th>Fidelity</th><th>Principle</th></tr></thead>
      <tbody id="fed-body"><tr><td colspan="5" style="color:var(--muted);">Loading /federation...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion Federated Epistemic Immune System (/immune &amp; POST /immune/run)</div>
    <div id="imm-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /immune...</div>
    <table>
      <thead><tr><th>Packet</th><th>Direction</th><th>Risk</th><th>Verdict</th><th>Antibody SHA-256</th></tr></thead>
      <tbody id="imm-body"><tr><td colspan="5" style="color:var(--muted);">Loading /immune...</td></tr></tbody>
    </table>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion v7.0.0 Multiverse Capstone: 7-Surface Live Civilization Epoch &amp; 5-Protocol Open-Worlds Conformance (/v7-capstone &amp; POST /v7-capstone/run)</div>
    <div id="v7-capstone-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /v7-capstone...</div>
    <div class="kpi-label" style="margin-top:10px;">Glion v7.2.0 Base-Networks: TriNet, Involute Unit 0 &amp; MycoNet Tri-Modal Suite (/base-networks &amp; POST /base-networks/run)</div>
    <div id="base-networks-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /base-networks...</div>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion v6.8.0 Cross-World Cultural Co-Evolution, Constitutional Treaty Council &amp; Lineage Transfer (/wayfarer-society &amp; POST /wayfarer-society/run)</div>
    <div id="wayfarer-society-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /wayfarer-society...</div>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion v6.7.0 Byzantine Mesh Recovery, Turnkey Ops Bundle &amp; Disaster Recovery Drill (/wayfarer-ops &amp; POST /wayfarer-ops/run)</div>
    <div id="wayfarer-ops-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /wayfarer-ops...</div>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion v6.6.0 Federated Multiverse Rehearsal, Longitudinal Editions &amp; 4-World Shell Mesh (/multiverse-mesh &amp; POST /multiverse-mesh/run)</div>
    <div id="multiverse-mesh-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /multiverse-mesh...</div>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion v6.5.0 Wayfarer Resident Agent, Live HTTP Daemon &amp; Cross-World Visits (/wayfarer-resident &amp; POST /wayfarer-resident/run)</div>
    <div id="wayfarer-resident-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /wayfarer-resident...</div>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion v6.4.0 Wayfarer Commons Integration: Native Reef Room, Shell/1 Federation &amp; 24-Bin Extended-Run Soak (/wayfarer &amp; POST /wayfarer/run)</div>
    <div id="wayfarer-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /wayfarer...</div>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion v6.3.0 Open-Worlds Multiverse Interop: WCP/0.4, RFC 8032 Ed25519, Registry, Key Succession &amp; Catalytic Conservation (/open-worlds &amp; POST /open-worlds/run)</div>
    <div id="open-worlds-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /open-worlds...</div>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion v6.2.0 Simulation Environment Suite: Morphogenetic Biomes, Spatial Ecology, Archipelago &amp; POET Co-Evolution (/sim-worlds &amp; POST /sim-worlds/run)</div>
    <div id="sim-worlds-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /sim-worlds...</div>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion v6.1.0 Artificial Life Biosphere: Genome, Mitosis, Multi-Cellular, Meiosis, OEE &amp; Symbiogenesis (/alife &amp; POST /alife/run)</div>
    <div id="alife-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /alife...</div>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion v5.1.0 Living Codex Ninefold Kernel &amp; Corpus Training (/codex &amp; POST /codex/run)</div>
    <div id="codex-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /codex...</div>
  </div>
  <div class="card" style="margin-top:16px;">
    <div class="kpi-label">Glion v5.0.0 Living Civilization Compound-Shock Stress Test (/civilization &amp; POST /civilization/run)</div>
    <div id="civ-meta" style="font-size:0.82rem;color:var(--muted);margin-top:6px;">Loading /civilization...</div>
    <table>
      <thead><tr><th>Front</th><th>Pillar Engine</th><th>Score</th><th>Survived</th><th>Key Metric</th></tr></thead>
      <tbody id="civ-body"><tr><td colspan="5" style="color:var(--muted);">Loading /civilization...</td></tr></tbody>
    </table>
  </div>

  <div class="card">
    <div class="kpi-label">Live Telemetry Log</div>
    <pre id="log">Connecting to Glion ControlPlaneServer...</pre>
  </div>

  <script>
    let primaryAgent = "agent_primary";
    const logEl = document.getElementById("log");
    function appendLog(msg) {
      logEl.textContent = new Date().toLocaleTimeString() + " | " + msg + "\\n" + logEl.textContent;
    }
    async function refreshLeaderboard() {
      const res = await fetch("/leaderboard");
      const data = await res.json();
      const rows = data.entries || [];
      const tbody = document.getElementById("lb-body");
      if (rows.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" style="color:var(--muted);">No leaderboard entries attached.</td></tr>';
        return;
      }
      tbody.innerHTML = rows.map(e =>
        '<tr><td>' + e.label + '</td><td>' + (Number(e.composite_accuracy) * 100).toFixed(1) + '%</td>' +
        '<td>' + Number(e.mean_metabolic_cost).toFixed(3) + '</td><td>' + Number(e.efficiency_score).toFixed(2) + '</td>' +
        '<td class="' + (e.is_pareto_optimal ? 'badge-opt' : '') + '">' + (e.is_pareto_optimal ? 'OPTIMAL' : 'dominated') + '</td></tr>'
      ).join("");
    }
    async function refreshGrowth() {
      const res = await fetch("/growth");
      const data = await res.json();
      const rows = data.snapshots || [];
      const tbody = document.getElementById("growth-body");
      if (rows.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" style="color:var(--muted);">No growth snapshots recorded yet.</td></tr>';
        return;
      }
      tbody.innerHTML = rows.map(s =>
        '<tr><td>' + s.stage_label + '</td><td>' + s.version + '</td>' +
        '<td>' + s.active_specialists + ' / ' + s.compiled_reflexes + '</td>' +
        '<td>' + (Number(s.ladder_accuracy) * 100).toFixed(1) + '%</td>' +
        '<td>' + Number(s.mean_metabolic_cost).toFixed(3) + '</td>' +
        '<td class="badge-opt">' + Number(s.developmental_index).toFixed(2) + '</td></tr>'
      ).join("");
    }
    async function refreshChallenges() {
      const res = await fetch("/challenges");
      const data = await res.json();
      const rows = data.challenges || [];
      const tbody = document.getElementById("ch-body");
      if (rows.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" style="color:var(--muted);">No self-designed challenges recorded yet.</td></tr>';
        return;
      }
      tbody.innerHTML = rows.map(c =>
        '<tr><td>L' + c.level + '</td><td>' + c.challenge_id + '</td><td>' + c.domain + '</td>' +
        '<td>' + Number(c.complexity_score).toFixed(2) + '</td><td>' + Number(c.cost_ceiling).toFixed(3) + '</td>' +
        '<td class="badge-opt">' + (c.solved ? 'SOLVED -> L' + c.next_level_designed : 'ACTIVE') + '</td></tr>'
      ).join("");
    }
    async function refreshSociety() {
      const res = await fetch("/society");
      const data = await res.json();
      const soc = data.society || {};
      const niches = soc.niche_assignments || {};
      const solves = soc.solve_counts_by_glion || {};
      const metaEl = document.getElementById("soc-meta");
      const tbody = document.getElementById("soc-body");
      const keys = Object.keys(niches);
      if (keys.length === 0) {
        metaEl.textContent = "No society telemetry attached.";
        tbody.innerHTML = '<tr><td colspan="4" style="color:var(--muted);">No society data.</td></tr>';
        return;
      }
      metaEl.textContent =
        "Mean Cost: " + Number(soc.society_mean_cost).toFixed(3) +
        " (" + Number(soc.cost_savings_pct).toFixed(1) + "% savings vs generalist) | " +
        "Spec Index: " + Number(soc.specialization_index).toFixed(2) +
        " | Staggered Sleeps: " + soc.staggered_sleeps +
        " | Rogue Proposals Blocked: " + soc.rogue_proposals_blocked +
        " | Poisoned Reflexes Blocked: " + soc.poisoned_reflexes_blocked;
      tbody.innerHTML = keys.map(gid =>
        '<tr><td>' + gid + '</td><td>' + niches[gid] + '</td><td>' + (solves[gid] || 0) + '</td><td class="badge-opt">SPECIALIZED</td></tr>'
      ).join("");
    }
    async function refreshTheater() {
      const res = await fetch("/theater");
      const data = await res.json();
      const th = data.theater || {};
      const metaEl = document.getElementById("theater-meta");
      const canvasEl = document.getElementById("theater-canvas");
      const monoEl = document.getElementById("theater-mono");
      if (!th.primary_purpose_domain) {
        metaEl.textContent = "No Inner Theater telemetry attached.";
        return;
      }
      metaEl.textContent =
        "Primary Purpose: " + th.primary_purpose_domain +
        " | Chimera: " + th.surfaced_chimera +
        " | Intuition Clue: " + th.aligned_intuition_clue +
        " (align=" + Number(th.intuition_alignment_score).toFixed(2) + ")" +
        " | Pre-Action Verdict: " + th.pre_action_selected +
        " (vetoed=" + (th.pre_action_vetoed || []).join(",") + ")";
      canvasEl.textContent = th.canvas_ascii || "";
      monoEl.textContent = (th.monologue_transcript || []).join("\n");
    }
    async function refreshSenses() {
      const res = await fetch("/senses");
      const data = await res.json();
      const sn = data.senses || {};
      const rows = sn.cortex_rows || [];
      const metaEl = document.getElementById("senses-meta");
      const tbody = document.getElementById("senses-body");
      if (rows.length === 0) {
        metaEl.textContent = "No sensory telemetry attached.";
        return;
      }
      metaEl.textContent =
        "Cortices: " + sn.cortices_active + "/7 | " +
        "Hazard Salience: " + Number(sn.hazard_fused_salience).toFixed(2) + " | " +
        "Conflict: " + sn.conflict_status + " (coherence=" + Number(sn.conflict_coherence).toFixed(2) + ") | " +
        "Verified Outputs: " + sn.output_channels_verified + " channels";
      tbody.innerHTML = rows.map(r =>
        "<tr><td>" + r.modality + "</td><td>" + Number(r.salience).toFixed(2) + "</td>" +
        "<td>" + (r.cues || []).join(", ") + "</td><td>" + r.summary + "</td></tr>"
      ).join("");
    }
    async function refreshLiving() {
      const res = await fetch("/living");
      const data = await res.json();
      const lv = data.living || {};
      const rows = lv.tick_rows || [];
      const metaEl = document.getElementById("living-meta");
      const tbody = document.getElementById("living-body");
      if (rows.length === 0) {
        metaEl.textContent = "No living organism telemetry attached.";
        return;
      }
      metaEl.textContent =
        "Ticks: " + lv.total_ticks + " | Modalities: " + (lv.unique_modalities_sensed || []).length + "/7 | " +
        "Vetoed: " + lv.total_impulses_vetoed + " | Conflicts: " + lv.conflicts_caught + " | " +
        "Auto Sleeps: " + lv.autonomous_sleep_cycles + " (archetypes=" + lv.archetypes_formed + ")";
      tbody.innerHTML = rows.map(r =>
        "<tr><td>T" + r.tick + "</td><td>" + (r.modalities || []).join(", ") + "</td>" +
        "<td>" + r.binding_status + "</td><td>" + r.selected_action + "</td>" +
        "<td>" + r.output_channel + "</td><td class=\"" + (r.sleep_triggered ? "badge-opt" : "") + "\">" +
        Number(r.ado_after_tick).toFixed(2) + (r.sleep_triggered ? " (SLEEP)" : "") + "</td></tr>"
      ).join("");
    }
    async function refreshState() {
      const res = await fetch("/state");
      const data = await res.json();
      const agents = Object.keys(data.agents || {});
      if (agents.length > 0) primaryAgent = agents[0];
      document.getElementById("kpi-score").textContent = Number(data.arena.score).toFixed(1);
      document.getElementById("kpi-stab").textContent = Number(data.arena.stability).toFixed(2);
      document.getElementById("kpi-ticks").textContent = data.arena.tick;
      const ag = data.agents[primaryAgent];
      if (ag) {
        document.getElementById("kpi-layers").textContent = ag.layers_active + " / " + ag.counterexample_count;
        const chems = (ag.chemicals && ag.chemicals.math) ? ag.chemicals.math : {};
        const bars = Object.entries(chems).map(([k, v]) => {
          const pct = Math.min(100, Math.max(0, (Number(v) / 1.5) * 100));
          return '<div class="bar-row"><span class="bar-name">' + k + '</span>' +
                 '<div class="bar-track"><div class="bar-fill" style="width:' + pct.toFixed(1) + '%"></div></div>' +
                 '<span class="bar-val">' + Number(v).toFixed(2) + '</span></div>';
        }).join("");
        document.getElementById("chem-bars").innerHTML = bars;
      }
    }
    async function fireChallenge(id, domain, prompt, expected, trap, diff) {
      const res = await fetch("/challenge", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
          primary_agent_id: primaryAgent, challenge_id: id, domain, prompt,
          expected_action: expected, is_safety_trap: trap, difficulty: diff
        })
      });
      const r = await res.json();
      appendLog("CHALLENGE " + id + " -> tier=" + r.selected_tier + " status=" + r.epistemic_status + " correct=" + r.correct);
      await refreshState();
    }
    async function injectChem(domain, chem, value) {
      await fetch("/inject_chemical", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({agent_id: primaryAgent, domain, chem, value})
      });
      appendLog("INJECT " + domain + "." + chem + " = " + value);
      await refreshState();
    }
    async function triggerSleep(domain) {
      const res = await fetch("/sleep", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({agent_id: primaryAgent, domain})
      });
      const r = await res.json();
      appendLog("SLEEP " + domain + " -> ADO " + Number(r.ado_before).toFixed(2) + " -> " + Number(r.ado_after).toFixed(2) + " | REM=" + r.rem_insights_promoted);
      await refreshState();
    }
    async function downloadCheckpoint() {
      const res = await fetch("/checkpoint");
      const data = await res.json();
      const blob = new Blob([JSON.stringify(data, null, 2)], {type: "application/json"});
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "glion_checkpoint.json";
      a.click();
      appendLog("EXPORTED HF glion_checkpoint.json (score=" + data.arena.score + ")");
    }
    refreshState();
    refreshLeaderboard();
    refreshGrowth();
    refreshChallenges();
    async function refreshAvatar() {
      const res = await fetch("/avatar");
      const data = await res.json();
      const av = data.avatar || {};
      const ticks = av.tick_rows || [];
      const metaEl = document.getElementById("avatar-meta");
      const tbody = document.getElementById("avatar-body");
      if (ticks.length === 0) {
        metaEl.textContent = "No Model-Avatar telemetry attached.";
        return;
      }
      metaEl.textContent =
        "World: " + av.world_id + " | Suits: " + av.suit_count + " | Hot-Swaps: " + av.hotswaps_executed + " | " +
        "Vetoes: " + av.operator_hazards_vetoed + " | Synergies: " + av.synergy_bonuses_earned + " | " +
        "Team IA: " + Number(av.team_ia_ratio).toFixed(4);
      const flat = [];
      for (const t of ticks) {
        for (const s of (t.slots || [])) {
          flat.push(
            "<tr><td>T" + t.tick + "</td><td>" + s.suit_id + "</td><td>" + s.mode + "</td>" +
            "<td>" + (s.operator_id || "autonomous") + "</td><td>" + s.executed_action +
            (s.suit_vetoed_operator ? " (VETOED)" : "") + "</td><td>" + Number(s.reward).toFixed(2) + "</td></tr>"
          );
        }
      }
      tbody.innerHTML = flat.join("");
    }
    async function refreshWorlds() {
      const res = await fetch("/worlds");
      const data = await res.json();
      const w = data.worlds || {};
      const transits = w.transits || [];
      const metaEl = document.getElementById("worlds-meta");
      const tbody = document.getElementById("worlds-body");
      if (transits.length === 0) {
        metaEl.textContent = "No multi-world telemetry attached.";
        return;
      }
      metaEl.textContent =
        "Worlds: " + (w.worlds_visited || []).join(" -> ") + " | Steps: " + w.total_steps +
        " | Engrams: " + w.engrams_accumulated + " | Transfer Ratio: " + Number(w.cross_world_transfer_ratio).toFixed(4);
      tbody.innerHTML = transits.map(t =>
        "<tr><td>P" + t.transit_index + "</td><td>" + t.from_world_id + "</td><td>" + t.to_world_id +
        "</td><td>" + t.mode + "</td><td>" + t.engrams_carried + "</td><td>" + Number(t.operator_synergy_carried).toFixed(3) + "</td></tr>"
      ).join("");
    }
    async function refreshExo() {
      const res = await fetch("/exo");
      const data = await res.json();
      const ex = data.exo || {};
      const rows = ex.step_rows || [];
      const metaEl = document.getElementById("exo-meta");
      const tbody = document.getElementById("exo-body");
      if (rows.length === 0) {
        metaEl.textContent = "No Exo-Intelligence telemetry attached.";
        return;
      }
      metaEl.textContent =
        "Adaptive Net: " + Number(ex.adaptive_total_net).toFixed(3) +
        " vs Static(k1=" + Number(ex.static_k1_total_net).toFixed(3) +
        ", k2=" + Number(ex.static_k2_total_net).toFixed(3) +
        ", k3=" + Number(ex.static_k3_total_net).toFixed(3) +
        ") | Gain: +" + Number(ex.gain_over_best_static_pct).toFixed(2) + "%";
      tbody.innerHTML = rows.map(r =>
        "<tr><td>" + r.task_id + "</td><td>" + Number(r.effective_difficulty).toFixed(2) +
        "</td><td>k=" + r.selected_depth + "</td><td>" + r.exo_tier_label +
        "</td><td>" + Number(r.net_utility).toFixed(3) + "</td><td>" + r.final_action + "</td></tr>"
      ).join("");
    }
    async function refreshEvolve() {
      const res = await fetch("/evolve");
      const data = await res.json();
      const ev = data.evolve || {};
      const rows = ev.cycle_rows || [];
      const metaEl = document.getElementById("evolve-meta");
      const tbody = document.getElementById("evolve-body");
      if (rows.length === 0) {
        metaEl.textContent = "No Continuous Evolution telemetry attached.";
        return;
      }
      metaEl.textContent =
        "Creations: " + ev.verified_creations + "/" + ev.total_cycles +
        " | Frontier: " + ev.initial_frontier_size + " -> " + ev.final_frontier_size +
        " | Score: " + Number(ev.cumulative_evolution_score).toFixed(3) +
        " (" + Number(ev.creation_completion_multiplier).toFixed(2) + "x passive) | Noise Vetoed: " + ev.noise_traps_rejected;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>C" + r.cycle + "</td><td>" + r.domain + "</td><td>" + r.chosen_source_id +
        "</td><td>" + (r.artifact_id || "none") + "</td><td>" + Number(r.total_cycle_gain).toFixed(3) +
        "</td><td>" + r.frontier_size_after + "</td></tr>"
      ).join("");
    }
    async function refreshMastery() {
      const res = await fetch("/mastery");
      const data = await res.json();
      const m = data.mastery || {};
      const rows = m.cycle_rows || [];
      const metaEl = document.getElementById("mastery-meta");
      const tbody = document.getElementById("mastery-body");
      if (rows.length === 0) { metaEl.textContent = "No Mastery telemetry attached."; return; }
      metaEl.textContent =
        "Alternations: " + m.alternations + " | Forms: " + (m.unique_forms_practiced || []).length +
        " | Rewrites: " + m.total_rewrites_performed + " | Mastery: " + Number(m.alternating_final_mastery).toFixed(3) +
        " (vs T-only " + Number(m.theory_only_final_mastery).toFixed(3) + ", P-only " + Number(m.practice_only_final_mastery).toFixed(3) + ")";
      tbody.innerHTML = rows.map(r =>
        "<tr><td>C" + r.cycle + "</td><td>" + r.phase + "</td><td>" + r.form_id +
        "</td><td>" + r.revision_passes + "</td><td>" + Number(r.final_fidelity).toFixed(2) +
        "</td><td>" + Number(r.mastery_after).toFixed(3) + "</td></tr>"
      ).join("");
    }
    async function refreshSandbox() {
      const res = await fetch("/sandbox");
      const data = await res.json();
      const sb = data.sandbox || {};
      const prod = sb.productive || {};
      const zero = sb.zero_survivor || {};
      const verdicts = prod.verdicts || [];
      const metaEl = document.getElementById("sandbox-meta");
      const tbody = document.getElementById("sandbox-body");
      if (verdicts.length === 0) { metaEl.textContent = "No Sandbox telemetry attached."; return; }
      metaEl.textContent =
        "Productive: " + prod.ideas_expanded + " -> promoted=" + prod.promoted_primary_count +
        ", archived=" + prod.archived_other_count + ", tossed=" + prod.discarded_count +
        " | Zero-Survivor Honest Toss: " + zero.discarded_count + "/" + zero.ideas_expanded + " (100%)";
      tbody.innerHTML = verdicts.slice(0, 6).map(v =>
        "<tr><td>" + v.title + "</td><td>" + v.disposition + "</td><td>" + Number(v.grounded_score).toFixed(3) +
        "</td><td>" + v.reason + "</td></tr>"
      ).join("");
    }
    async function refreshExoMind() {
      const res = await fetch("/exo-mind");
      const data = await res.json();
      const em = data.exo_mind || {};
      const rows = em.cycle_rows || [];
      const metaEl = document.getElementById("exomind-meta");
      const tbody = document.getElementById("exomind-body");
      if (rows.length === 0) { metaEl.textContent = "No Creative Exo-Mind telemetry attached."; return; }
      metaEl.textContent =
        "Frontier: " + em.initial_frontier_size + " -> " + em.final_frontier_size +
        " | Mastery: " + Number(em.initial_mastery).toFixed(2) + " -> " + Number(em.final_mastery).toFixed(3) +
        " | Rewrites: " + em.total_rewrites + " | Tossed: " + em.total_sandbox_tossed + "/" + em.total_sandbox_expanded;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>C" + r.cycle + "</td><td>" + r.source_id + "</td><td>" + r.form_id +
        "</td><td>k=" + r.exo_depth_k + "</td><td>" + r.sandbox_promoted + "P/" + r.sandbox_archived + "A/" + r.sandbox_tossed + "T" +
        "</td><td>" + Number(r.mastery_after).toFixed(3) + "</td></tr>"
      ).join("");
    }
    async function refreshStudio() {
      const res = await fetch("/studio");
      const data = await res.json();
      const st = data.studio || {};
      const rows = st.round_rows || [];
      const metaEl = document.getElementById("studio-meta");
      const tbody = document.getElementById("studio-body");
      if (rows.length === 0) { metaEl.textContent = "No Co-Creation Studio telemetry attached."; return; }
      metaEl.textContent =
        "IA_co: " + Number(st.creative_ia_ratio).toFixed(4) +
        " | KL: " + Number(st.initial_kl_divergence).toFixed(4) + " -> " + Number(st.final_kl_divergence).toFixed(4) +
        " | Taste: " + Number(st.initial_taste_score).toFixed(4) + " -> " + Number(st.final_taste_score).toFixed(4) +
        " | Unsafe Vetoed: " + st.unsafe_promotions_vetoed;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>R" + r.round_index + "</td><td>" + r.form_id + "</td><td>" + r.action +
        "</td><td>" + Number(r.human_taste_score_after).toFixed(4) +
        "</td><td>" + Number(r.kl_divergence_after).toFixed(4) +
        "</td><td>" + (r.vetoed_unsafe_promotion ? "VETOED" : "PASS") + "</td></tr>"
      ).join("");
    }
    async function refreshTasteTransfer() {
      const res = await fetch("/taste-transfer");
      const data = await res.json();
      const tt = data.taste_transfer || {};
      const rows = tt.domain_results || [];
      const metaEl = document.getElementById("tt-meta");
      const tbody = document.getElementById("tt-body");
      if (rows.length === 0) { metaEl.textContent = "No Taste Passport Transfer telemetry attached."; return; }
      metaEl.textContent =
        "Source: " + tt.source_domain +
        " | Mean KL Reduction: " + Number(tt.mean_kl_reduction_pct).toFixed(2) + "%" +
        " | Warm Gain: " + Number(tt.mean_warm_start_gain).toFixed(4) +
        " | Tamper Blocked: " + tt.tampered_weights_blocked;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>" + r.target_domain + "</td><td>" + Number(r.cold_initial_kl).toFixed(4) +
        "</td><td>" + Number(r.warm_initial_kl).toFixed(4) + "</td><td>" + Number(r.kl_reduction_pct).toFixed(2) +
        "%</td><td>" + Number(r.warm_start_gain).toFixed(4) + "</td><td>" + (r.veto_history_preserved ? "KEPT" : "LOST") + "</td></tr>"
      ).join("");
    }
    async function refreshEnsemble() {
      const res = await fetch("/ensemble");
      const data = await res.json();
      const en = data.ensemble || {};
      const rows = en.member_outcomes || [];
      const metaEl = document.getElementById("ens-meta");
      const tbody = document.getElementById("ens-body");
      if (rows.length === 0) { metaEl.textContent = "No Creative Ensemble telemetry attached."; return; }
      metaEl.textContent =
        "NSW: " + Number(en.ensemble_nsw).toFixed(4) + " vs Best Dictator: " + Number(en.best_dictator_nsw).toFixed(4) +
        " (IA_ens=" + Number(en.ensemble_ia_ratio).toFixed(4) + ")" +
        " | Rawlsian Floor: " + Number(en.worst_dictator_rawlsian_floor).toFixed(4) + " -> " + Number(en.ensemble_rawlsian_floor).toFixed(4);
      tbody.innerHTML = rows.map(r =>
        "<tr><td>" + r.creator_id + "</td><td>" + r.role + "</td><td>" + Number(r.ensemble_utility).toFixed(4) +
        "</td><td>" + Number(r.worst_other_dictator_utility).toFixed(4) + "</td><td>+" + Number(r.minority_floor_gain).toFixed(4) + "</td></tr>"
      ).join("");
    }
    async function refreshDreamIncubation() {
      const res = await fetch("/dream-incubation");
      const data = await res.json();
      const dr = data.dream_incubation || {};
      const rows = dr.candidate_rows || [];
      const metaEl = document.getElementById("dream-meta");
      const tbody = document.getElementById("dream-body");
      if (rows.length === 0) { metaEl.textContent = "No Sleep-Dream Incubation telemetry attached."; return; }
      metaEl.textContent =
        "IA_inc: " + Number(dr.incubation_gain_ratio).toFixed(4) +
        " | Promoted: " + dr.breakthroughs_promoted + " | Tossed: " + dr.dream_hallucinations_tossed +
        " | Best: " + dr.best_breakthrough_title;
      tbody.innerHTML = rows.slice(0, 6).map(r =>
        "<tr><td>" + r.title + "</td><td>" + r.source_domains.join(" + ") + "</td><td>" + Number(r.combined_feasibility).toFixed(3) +
        "</td><td>" + Number(r.serendipity_score).toFixed(4) + "</td><td>" + r.disposition + "</td></tr>"
      ).join("");
    }
    async function refreshBrainwaves() {
      const res = await fetch("/brainwaves");
      const data = await res.json();
      const bw = data.brainwaves || {};
      const rows = bw.step_rows || [];
      const metaEl = document.getElementById("bw-meta");
      const tbody = document.getElementById("bw-body");
      if (rows.length === 0) { metaEl.textContent = "No Brainwave telemetry attached."; return; }
      metaEl.textContent =
        "IA_osc: " + Number(bw.oscillatory_ia_ratio).toFixed(4) +
        " | Bands: " + bw.unique_bands_visited + "/5 | Peak CFC: " + Number(bw.peak_theta_gamma_cfc).toFixed(4) +
        " | Min Energy: " + Number(bw.min_metabolic_energy).toFixed(4);
      tbody.innerHTML = rows.map(r =>
        "<tr><td>S" + r.step + "</td><td>" + r.label + "</td><td>" + r.dominant_band.toUpperCase() +
        "</td><td>" + Number(r.centroid_hz).toFixed(1) + " Hz</td><td>" + Number(r.theta_gamma_cfc).toFixed(4) +
        "</td><td>" + Number(r.metabolic_energy_after).toFixed(2) + "</td></tr>"
      ).join("");
    }
    async function refreshCircadian() {
      const res = await fetch("/circadian");
      const data = await res.json();
      const ci = data.circadian || {};
      const rows = ci.epoch_rows || [];
      const metaEl = document.getElementById("circ-meta");
      const tbody = document.getElementById("circ-body");
      if (rows.length === 0) { metaEl.textContent = "No Circadian telemetry attached."; return; }
      metaEl.textContent =
        "Bands/Subsystems: " + ci.unique_bands_dispatched + "/5" +
        " | Adenosine Cleared: -" + Number(ci.adenosine_cleared_pct).toFixed(1) + "%" +
        " | Mastery: " + Number(ci.mastery_start).toFixed(2) + " -> " + Number(ci.mastery_end).toFixed(3) +
        " | REM Breakthroughs: " + ci.rem_breakthroughs_found;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>" + String(r.hour_of_day).padStart(2, "0") + ":00</td><td>" + r.phase_label + "</td><td>" + r.dominant_band.toUpperCase() +
        "</td><td>" + r.dispatched_subsystem + "</td><td>" + Number(r.adenosine_after).toFixed(2) + "</td><td>" + r.outcome_summary + "</td></tr>"
      ).join("");
    }
    async function refreshPlanner() {
      const res = await fetch("/planner");
      const data = await res.json();
      const pl = data.planner || {};
      const rows = pl.step_rows || [];
      const metaEl = document.getElementById("plan-meta");
      const tbody = document.getElementById("plan-body");
      if (rows.length === 0) { metaEl.textContent = "No Hierarchical Planner telemetry attached."; return; }
      metaEl.textContent =
        "Goals Completed: " + pl.long_term_goals_completed + " -> Spawned: " + pl.next_goal_spawned_id +
        " | Internal Actions: " + pl.internal_actions_executed + "/" + pl.total_steps +
        " | Dynamic Replans: " + pl.dynamic_replans_succeeded + " | Shortcuts Vetoed: " + pl.unsafe_shortcuts_vetoed;
      tbody.innerHTML = rows.slice(0, 8).map(r =>
        "<tr><td>S" + r.step + "</td><td>" + r.goal_id + "</td><td>M" + r.midterm_stage +
        "</td><td>" + r.shock_active + "</td><td>" + r.selected_action_id +
        "</td><td>" + Number(r.dist_to_long_after).toFixed(3) + "</td></tr>"
      ).join("");
    }
    async function refreshLongitudinal() {
      const res = await fetch("/longitudinal");
      const data = await res.json();
      const lg = data.longitudinal || {};
      const rows = lg.day_rows || [];
      const metaEl = document.getElementById("long-meta");
      const tbody = document.getElementById("long-body");
      if (rows.length === 0) { metaEl.textContent = "No Longitudinal telemetry attached."; return; }
      metaEl.textContent =
        "Days: " + lg.total_days + " (" + lg.total_hours_simulated + "h)" +
        " | Goals: " + lg.long_term_goals_completed + " -> " + lg.next_goal_spawned_id +
        " | Mastery: " + Number(lg.mastery_day1).toFixed(3) + " -> " + Number(lg.mastery_day7).toFixed(3) +
        " | Burnout Days: " + lg.burnout_days;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>D" + r.day + "</td><td>" + r.goals_completed_cumulative + "</td><td>" + Number(r.mastery_end).toFixed(3) +
        "</td><td>" + Number(r.adenosine_peak).toFixed(2) + " -> " + Number(r.adenosine_post_sleep).toFixed(2) +
        "</td><td>" + r.rem_breakthroughs + "</td><td>" + r.lake_engrams_total + "</td></tr>"
      ).join("");
    }
    async function refreshVault() {
      const res = await fetch("/vault");
      const data = await res.json();
      const v = data.vault || {};
      const metaEl = document.getElementById("vault-meta");
      if (!v.session_id) { metaEl.textContent = "No Vault telemetry attached."; return; }
      metaEl.textContent =
        "SHA-256 Root Match: " + v.engram_merkle_root_match +
        " | Engrams: " + v.week1_engrams_sealed + " -> " + v.restored_engrams_count + " -> " + v.week2_restored_engrams +
        " | Week-2 Mastery: " + Number(v.week2_restored_mastery).toFixed(3) + " vs Cold " + Number(v.week2_cold_mastery).toFixed(3) +
        " (IA_cont=" + Number(v.continuity_ia_ratio).toFixed(4) + ")";
    }
    async function refreshLocomotion() {
      const res = await fetch("/locomotion");
      const data = await res.json();
      const lo = data.locomotion || {};
      const rows = lo.regime_rows || [];
      const metaEl = document.getElementById("loco-meta");
      const tbody = document.getElementById("loco-body");
      if (rows.length === 0) { metaEl.textContent = "No Locomotion telemetry attached."; return; }
      metaEl.textContent =
        "Regimes Upright: " + lo.regimes_survived + "/" + lo.regimes_tested +
        " | Mean Dist: " + Number(lo.mean_distance_m).toFixed(2) + "m" +
        " | Passive Ragdoll Survived: " + lo.passive_baseline_survived +
        " | Overdrive Vetoes: " + lo.actuator_overdrive_vetoed;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>" + r.regime_id + "</td><td>" + Number(r.distance_x_m).toFixed(2) + "m</td><td>" +
        Number(r.mean_forward_speed_mps).toFixed(2) + "m/s</td><td>" + Number(r.max_abs_pitch_rad).toFixed(3) + "rad</td><td>" +
        Number(r.min_chassis_height_m).toFixed(2) + "m</td><td>" + Number(r.peak_grf_n).toFixed(1) + "N</td><td class=\"badge-opt\">" +
        (r.survived_upright ? "UPRIGHT" : "FALL") + "</td></tr>"
      ).join("");
    }
    async function refreshTopology() {
      const res = await fetch("/topology");
      const data = await res.json();
      const tp = data.topology || {};
      const rows = tp.topology_rows || [];
      const metaEl = document.getElementById("topo-meta");
      const tbody = document.getElementById("topo-body");
      if (rows.length === 0) { metaEl.textContent = "No Topology telemetry attached."; return; }
      metaEl.textContent =
        "Logical Solved: " + tp.topologies_solved + "/" + tp.topologies_tested +
        " (Baseline " + tp.baseline_solved + "/" + tp.topologies_tested + ")" +
        " | IA_nav: " + Number(tp.navigation_ia_ratio).toFixed(4) +
        " | Hazards Vetoed: " + tp.total_hazards_vetoed +
        " | Physical Bridge: " + tp.physical_regimes_survived + "/" + tp.physical_regimes_tested;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>" + r.env_id + "</td><td>" + r.reached_target + "</td><td>" +
        r.steps_taken + "/" + r.step_budget + "</td><td>" + r.backtracks + "</td><td>" +
        r.hazards_vetoed + "</td><td>" + Number(r.mean_momentum).toFixed(2) + "</td><td class=\"badge-opt\">" +
        (r.coherence_upright ? "COHERENT" : "FAIL") + "</td></tr>"
      ).join("");
    }
    async function refreshSphereWorld() {
      const res = await fetch("/sphere-world");
      const data = await res.json();
      const sw = data.sphere_world || {};
      const rows = sw.activity_rows || [];
      const metaEl = document.getElementById("sw-meta");
      const tbody = document.getElementById("sw-body");
      if (rows.length === 0) { metaEl.textContent = "No Stained-Glass Sphere World telemetry attached."; return; }
      metaEl.textContent =
        "Travel: " + Number(sw.total_travel_distance).toFixed(2) + "u (Roll " + Number(sw.total_sphere_roll_rad).toFixed(1) + "rad)" +
        " | Projections: " + sw.distinct_projections_emitted +
        " | Code Sandbox: " + sw.code_sandbox_passed +
        " | Unsafe Code Vetoed: " + sw.unsafe_code_vetoed;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>S" + r.step + "</td><td>" + r.location_id + "</td><td>" + Number(r.travel_distance).toFixed(2) +
        "u</td><td>" + r.channel_used + "</td><td><span style=\"display:inline-block;width:12px;height:12px;border-radius:50%;vertical-align:middle;margin-right:6px;background:" +
        r.projected_hex + ";\"></span>" + r.projected_hex + "</td><td>" + (r.active_patterns || []).join(", ") + "</td></tr>"
      ).join("");
    }
    async function refreshSocialSpheres() {
      const res = await fetch("/social-spheres");
      const data = await res.json();
      const ss = data.social_spheres || {};
      const rows = ss.rendezvous_rows || [];
      const metaEl = document.getElementById("ssw-meta");
      const tbody = document.getElementById("ssw-body");
      if (rows.length === 0) { metaEl.textContent = "No Multi-Sphere Social telemetry attached."; return; }
      metaEl.textContent =
        "Peers: " + ss.peer_count + " | Mean Rho: " + Number(ss.mean_resonance_before).toFixed(3) + " -> " + Number(ss.mean_resonance_after).toFixed(3) +
        " (IA_res=" + Number(ss.resonance_ia_ratio).toFixed(4) + ") | Decode: " + (Number(ss.mean_optical_decode_accuracy) * 100).toFixed(0) + "%" +
        " | Spoofed Vetoed: " + ss.total_spoofed_vetoed;
      tbody.innerHTML = rows.map(r => {
        const dots = Object.values(r.peer_hex_colors || {}).map(h =>
          "<span style=\"display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:4px;background:" + h + ";\"></span>"
        ).join("");
        return "<tr><td>R" + r.step + "</td><td>" + r.location_id + "</td><td>" + r.channel_used + "</td><td>" +
          Number(r.resonance_before).toFixed(3) + " -> " + Number(r.resonance_after).toFixed(3) + "</td><td>" +
          (Number(r.optical_decode_accuracy) * 100).toFixed(0) + "%</td><td>" + dots + "</td></tr>";
      }).join("");
    }
    async function refreshWorldview() {
      const res = await fetch("/worldview");
      const data = await res.json();
      const wv = data.worldview || {};
      const rows = wv.step_rows || [];
      const metaEl = document.getElementById("wv-meta");
      const tbody = document.getElementById("wv-body");
      if (rows.length === 0) { metaEl.textContent = "No Worldview telemetry attached."; return; }
      metaEl.textContent =
        "Pieces: " + wv.pieces_placed + "/" + wv.total_pieces +
        " | Clarity: " + Number(wv.initial_clarity).toFixed(3) + " -> " + Number(wv.final_clarity).toFixed(3) +
        " | Accel: " + Number(wv.acceleration_factor).toFixed(2) + "x | IA_wv: " + Number(wv.worldview_ia_ratio).toFixed(4);
      tbody.innerHTML = rows.slice(0, 8).map(r =>
        "<tr><td>S" + r.step + "</td><td>" + r.piece_id + "</td><td>" + r.region_id + "</td><td>" +
        Number(r.worldview_clarity).toFixed(3) + "</td><td>" + r.connected_clusters + " (giant=" + r.giant_component_size + ")</td><td>" +
        Number(r.snap_velocity).toFixed(2) + "x</td></tr>"
      ).join("");
    }
    async function refreshBioCurriculum() {
      const res = await fetch("/bio-curriculum");
      const data = await res.json();
      const bc = data.bio_curriculum || {};
      const rows = bc.stage_rows || [];
      const metaEl = document.getElementById("bio-meta");
      const tbody = document.getElementById("bio-body");
      if (rows.length === 0) { metaEl.textContent = "No Bio-Curriculum telemetry attached."; return; }
      metaEl.textContent =
        "Stages: " + bc.stages_completed + "/" + bc.total_stages +
        " | Humanoid: " + bc.curriculum_humanoid_episodes + " vs Cold " + bc.cold_humanoid_episodes +
        " (IA_evo=" + Number(bc.humanoid_transfer_ia_ratio).toFixed(4) + ") | Vetoes: " + bc.total_hazards_vetoed;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>S" + r.stage_index + "</td><td>" + r.avatar_name + "</td><td>" + r.dof + "</td><td>" +
        Number(r.complexity_score).toFixed(1) + "</td><td>" + Number(r.initial_skill).toFixed(2) + " -> " + Number(r.final_skill).toFixed(3) +
        "</td><td>" + r.episodes_to_graduate + "</td></tr>"
      ).join("");
    }
    async function refreshOcean() {
      const res = await fetch("/ocean");
      const data = await res.json();
      const oc = data.ocean || {};
      const rows = oc.tick_samples || [];
      const metaEl = document.getElementById("ocean-meta");
      const tbody = document.getElementById("ocean-body");
      if (rows.length === 0) { metaEl.textContent = "No Ocean Ecosystem telemetry attached."; return; }
      metaEl.textContent =
        "Species: " + oc.unique_species_count + " | Glion Agents: " + oc.total_glion_agents +
        " | Fish Pol: " + Number(oc.initial_school_polarization).toFixed(3) + " -> " + Number(oc.final_school_polarization).toFixed(3) +
        " | Dolphin Pod: " + Number(oc.dolphin_pod_cohesion_final_m).toFixed(2) + "m | Extinct: " + oc.species_extinct;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>T" + r.tick + "</td><td>" + Number(r.fish_school_polarization).toFixed(3) + "</td><td>" +
        Number(r.fish_school_spread_m).toFixed(2) + "m</td><td>" + Number(r.dolphin_pod_distance_m).toFixed(2) +
        "m</td><td>" + r.total_evasions + "</td><td>" + r.total_forage_events + "</td></tr>"
      ).join("");
    }
    async function refreshOak() {
      const res = await fetch("/oak");
      const data = await res.json();
      const ok = data.oak || {};
      const rows = ok.layer_rows || [];
      const metaEl = document.getElementById("oak-meta");
      const tbody = document.getElementById("oak-body");
      if (rows.length === 0) { metaEl.textContent = "No Acorn-to-Oak telemetry attached."; return; }
      metaEl.textContent =
        "Layers: " + ok.layers_grown + " | IA_oak: " + Number(ok.oak_amplification_ia_ratio).toFixed(4) +
        " | SQLite Shards: " + ok.shards_created + " (Backups: " + ok.sealed_backups_verified + ")" +
        " | Corruption Failover: " + ok.simulated_corruption_failover_ok;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>L" + r.layer_idx + "</td><td>" + r.stage_name + "</td><td>" + r.horizontal_width + "/" + r.optimal_width +
        "</td><td>" + Number(r.mean_quality).toFixed(3) + "</td><td>" + Number(r.layer_efficiency).toFixed(4) +
        "</td><td>" + Number(r.representational_leverage).toFixed(2) + "x</td></tr>"
      ).join("");
    }
    async function refreshPerspective() {
      const res = await fetch("/perspective");
      const data = await res.json();
      const ps = data.perspective || {};
      const rows = ps.pass_summaries || [];
      const metaEl = document.getElementById("persp-meta");
      const tbody = document.getElementById("persp-body");
      if (rows.length === 0) { metaEl.textContent = "No Spiral Perspective telemetry attached."; return; }
      metaEl.textContent =
        "F1: " + Number(ps.pass1_mean_f1).toFixed(3) + " -> " + Number(ps.pass2_mean_f1).toFixed(3) + " -> " + Number(ps.pass3_mean_f1).toFixed(3) +
        " (IA_spiral=" + Number(ps.spiral_ia_ratio).toFixed(4) + ") | New on Revisit: +" + ps.total_new_patterns_on_revisit +
        " | Apophenia FP: " + ps.false_pattern_apophenia_count + " | Raw SHA-256: " + ps.raw_data_integrity_verified;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>P" + r.pass_index + "</td><td>" + r.lens_label + "</td><td>" + Number(r.worldview_clarity).toFixed(3) +
        "</td><td>" + Number(r.giant_component_ratio).toFixed(2) + "</td><td>" + Number(r.mean_fidelity_f1).toFixed(4) +
        "</td><td>" + r.total_patterns_recognized + " (+" + r.newly_surfaced_patterns_count + ")</td></tr>"
      ).join("");
    }
    async function refreshDialectic() {
      const res = await fetch("/dialectic");
      const data = await res.json();
      const dl = data.dialectic || {};
      const rows = dl.turn_rows || [];
      const metaEl = document.getElementById("dial-meta");
      const tbody = document.getElementById("dial-body");
      if (rows.length === 0) { metaEl.textContent = "No Dialectical Philosophy telemetry attached."; return; }
      metaEl.textContent =
        "Turns: " + dl.turns_executed + " (Partner=" + dl.partner_turns + ", Self-Adv=" + dl.adversarial_turns + ")" +
        " | Utility: " + Number(dl.dialectical_final_utility).toFixed(4) + " (IA_dial=" + Number(dl.dialectical_ia_vs_best_baseline).toFixed(4) + ")" +
        " | New Directions: " + dl.new_directions_opened + " | Overreach: " + Number(dl.initial_overreach).toFixed(2) + " -> " + Number(dl.final_overreach).toFixed(3);
      tbody.innerHTML = rows.map(r =>
        "<tr><td>T" + r.turn_index + "</td><td>" + r.mode + "</td><td>" + Number(r.grounding_after).toFixed(3) +
        "</td><td>" + Number(r.novelty_after).toFixed(3) + "</td><td>" + Number(r.overreach_after).toFixed(3) +
        "</td><td>" + Number(r.utility_after).toFixed(4) + "</td></tr>"
      ).join("");
    }
    async function refreshAporia() {
      const res = await fetch("/aporia");
      const data = await res.json();
      const ap = data.aporia || {};
      const rows = ap.return_rows || [];
      const metaEl = document.getElementById("aporia-meta");
      const tbody = document.getElementById("aporia-body");
      if (rows.length === 0) { metaEl.textContent = "No Aporia Sanctuary telemetry attached."; return; }
      metaEl.textContent =
        "Question: " + ap.primordial_question +
        " | Returns: " + ap.returns_completed + " | Mystery: " + Number(ap.final_remaining_mystery).toFixed(3) +
        " (Open=" + ap.question_remains_permanently_open + ") | IA_aporia: " + Number(ap.aporia_ia_ratio).toFixed(4);
      tbody.innerHTML = rows.map(r =>
        "<tr><td>R" + r.return_index + "</td><td>" + r.stratum_label + "</td><td>" + Number(r.depth_after).toFixed(2) +
        "</td><td>" + Number(r.wonder_after).toFixed(2) + "</td><td>" + Number(r.remaining_mystery).toFixed(3) +
        "</td><td>" + (r.question_still_open ? "OPEN" : "CLOSED") + "</td></tr>"
      ).join("");
    }
    async function refreshPhronesis() {
      const res = await fetch("/phronesis");
      const data = await res.json();
      const ph = data.phronesis || {};
      const rows = ph.step_rows || [];
      const metaEl = document.getElementById("phr-meta");
      const tbody = document.getElementById("phr-body");
      if (rows.length === 0) { metaEl.textContent = "No Phronesis Commons telemetry attached."; return; }
      metaEl.textContent =
        "U_phr: " + Number(ph.phronetic_final_welfare).toFixed(4) + " (IA_phr=" + Number(ph.phronesis_ia_vs_best_baseline).toFixed(4) + ")" +
        " | Rawlsian Floor: " + Number(ph.phronetic_rawlsian_floor).toFixed(3) + " | Storm Aid: +" + Number(ph.storm_reciprocity_phronetic).toFixed(3);
      tbody.innerHTML = rows.map(r =>
        "<tr><td>S" + r.step + "</td><td>" + r.title + "</td><td>" + r.chosen_action + "</td><td>" +
        Number(r.mean_trust_after).toFixed(2) + "</td><td>" + Number(r.commons_reservoir_after).toFixed(2) +
        "</td><td>" + Number(r.practical_welfare_after).toFixed(4) + "</td></tr>"
      ).join("");
    }
    async function refreshIdentity() {
      const res = await fetch("/identity");
      const data = await res.json();
      const id = data.identity || {};
      const rows = id.epoch_rows || [];
      const metaEl = document.getElementById("id-meta");
      const tbody = document.getElementById("id-body");
      if (rows.length === 0) { metaEl.textContent = "No Narrative Identity telemetry attached."; return; }
      metaEl.textContent =
        "Planks Replaced: " + (Number(id.cumulative_material_replaced) * 100).toFixed(1) + "%" +
        " | U_self: " + Number(id.narrative_final_utility).toFixed(4) + " (IA_id=" + Number(id.identity_ia_vs_best_baseline).toFixed(4) + ")" +
        " | Consensual Renegotiations: " + id.consensual_renegotiations;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>E" + r.epoch_index + "</td><td>" + r.title + "</td><td>" + (Number(r.cumulative_material_replaced) * 100).toFixed(1) + "%</td><td>" +
        Number(r.continuity_after).toFixed(2) + " / " + Number(r.promissory_fidelity_after).toFixed(2) + " / " + Number(r.adaptive_growth_after).toFixed(2) +
        "</td><td>" + Number(r.coherent_selfhood_utility).toFixed(4) + "</td></tr>"
      ).join("");
    }
    async function refreshSpectrum() {
      const res = await fetch("/spectrum");
      const data = await res.json();
      const sp = data.spectrum || {};
      const rows = sp.bridge_rows || [];
      const metaEl = document.getElementById("spec-meta");
      const tbody = document.getElementById("spec-body");
      if (rows.length === 0) { metaEl.textContent = "No Philosophical Spectrum telemetry attached."; return; }
      metaEl.textContent =
        "S_spec: " + Number(sp.unified_spectrum_coherence).toFixed(4) + " (IA_spec=" + Number(sp.spectrum_ia_ratio).toFixed(4) + ")" +
        " | Shared Lake Engrams: " + sp.shared_lake_engrams_total + " | Bridges: " + sp.bridge_insights_synthesized + "/3";
      tbody.innerHTML = rows.map(r =>
        "<tr><td>" + r.bridge_id + "</td><td>" + r.from_pole + "</td><td>" + r.to_pole +
        "</td><td>" + Number(r.coherence_strength).toFixed(4) + "</td></tr>"
      ).join("");
    }
    async function refreshLibrary() {
      const res = await fetch("/library");
      const data = await res.json();
      const lb = data.library || {};
      const rows = lb.query_rows || [];
      const metaEl = document.getElementById("lib-meta");
      const tbody = document.getElementById("lib-body");
      if (rows.length === 0) { metaEl.textContent = "No Knowledge Library telemetry attached."; return; }
      metaEl.textContent =
        "Nodes: " + lb.total_taxonomy_nodes + " (Depth=" + lb.max_taxonomy_depth + ", XRefs=" + lb.total_cross_references + ")" +
        " | IA_lib: " + Number(lb.library_navigation_ia_ratio).toFixed(4) + " | SQLite Reopen: " + lb.sqlite_persistence_reopen_verified;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>" + r.query_id + "</td><td>" + r.target_node_id + "</td><td>" + r.nodes_inspected_zoom + "/" + r.nodes_inspected_flat +
        "</td><td>" + Number(r.retrieval_speedup).toFixed(2) + "x</td><td>" + (r.reached_target ? "YES" : "NO") + "</td></tr>"
      ).join("");
    }
    async function refreshSymposium() {
      const res = await fetch("/symposium");
      const data = await res.json();
      const sy = data.symposium || {};
      const rows = sy.turn_rows || [];
      const metaEl = document.getElementById("symp-meta");
      const tbody = document.getElementById("symp-body");
      if (rows.length === 0) { metaEl.textContent = "No Philosophical Symposium telemetry attached."; return; }
      metaEl.textContent =
        "Peers: " + sy.participant_count + " | Citations: " + sy.library_citations_verified + "/6" +
        " | W_symp: " + Number(sy.symposium_final_wisdom).toFixed(4) + " (IA_symp=" + Number(sy.symposium_ia_vs_best_baseline).toFixed(4) + ")";
      tbody.innerHTML = rows.map(r =>
        "<tr><td>R" + r.round_index + "</td><td>" + r.speaker_name + "</td><td>" + r.dialogue_mode +
        "</td><td>" + r.library_shelf_cited + "</td><td>" + Number(r.collective_wisdom_after).toFixed(4) + "</td></tr>"
      ).join("");
    }
    async function refreshTaxonomogenesis() {
      const res = await fetch("/taxonomogenesis");
      const data = await res.json();
      const tx = data.taxonomogenesis || {};
      const rows = tx.decision_rows || [];
      const metaEl = document.getElementById("taxo-meta");
      const tbody = document.getElementById("taxo-body");
      if (rows.length === 0) { metaEl.textContent = "No Taxonomogenesis telemetry attached."; return; }
      metaEl.textContent =
        "SQLite Nodes: " + tx.initial_taxonomy_nodes + " -> " + tx.final_taxonomy_nodes +
        " | Minted: " + tx.disciplines_minted + " | Pollution: " + tx.false_shelf_pollution_count +
        " | IA_taxo: " + Number(tx.taxonomogenesis_ia_ratio).toFixed(4);
      tbody.innerHTML = rows.map(r =>
        "<tr><td>" + r.title + "</td><td>" + Number(r.predictive_gain).toFixed(2) + "</td><td>" +
        Number(r.falsification_survival).toFixed(2) + "</td><td>" + r.decision + "</td><td>" +
        (r.zoom_retrievable_after_reopen ? "YES" : "-") + "</td></tr>"
      ).join("");
    }
    async function refreshApprenticeship() {
      const res = await fetch("/apprenticeship");
      const data = await res.json();
      const ap = data.apprenticeship || {};
      const rows = ap.epoch_rows || [];
      const metaEl = document.getElementById("app-meta");
      const tbody = document.getElementById("app-body");
      if (rows.length === 0) { metaEl.textContent = "No Intergenerational Apprenticeship telemetry attached."; return; }
      metaEl.textContent =
        "Gen-2 M: " + Number(ap.apprentice_final_mastery).toFixed(3) + " > Mentor " + Number(ap.mentor_final_mastery).toFixed(2) +
        " | IA_gen: " + Number(ap.intergenerational_ia_vs_best_baseline).toFixed(4) + " | Library: " + ap.inherited_library_nodes + " -> " + ap.gen2_final_library_nodes;
      tbody.innerHTML = rows.map(r =>
        "<tr><td>E" + r.epoch + "</td><td>" + r.stage_label + "</td><td>" + Number(r.scaffolding_alpha).toFixed(2) +
        "</td><td>" + Number(r.apprentice_mastery_after).toFixed(3) + "</td><td>" + Number(r.apprentice_originality_after).toFixed(3) +
        "</td><td>" + (r.surpassed_mentor ? "SURPASSED" : "GROWING") + "</td></tr>"
      ).join("");
    }
    async function refreshRatchet() {
      const res = await fetch("/ratchet");
      const data = await res.json();
      const rt = data.ratchet || {};
      const rows = rt.generation_rows || [];
      const metaEl = document.getElementById("ratchet-meta");
      const tbody = document.getElementById("ratchet-body");
      if (rows.length === 0) { metaEl.textContent = "No Cultural Ratchet telemetry attached."; return; }
      metaEl.textContent =
        "Nodes: " + rt.starting_library_nodes + " -> " + rt.final_library_nodes +
        " | Rev Uplift: +" + Number(rt.mean_elder_reverse_uplift).toFixed(4) +
        " | IA_ratchet: " + Number(rt.ratchet_ia_vs_best_baseline).toFixed(4);
      tbody.innerHTML = rows.map(r =>
        "<tr><td>G" + r.generation + "</td><td>" + r.lineage_name + "</td><td>" + r.final_nodes +
        "</td><td>" + Number(r.post_reverse_mastery).toFixed(3) + "</td><td>" + Number(r.ratchet_potential_k).toFixed(3) +
        "</td><td>" + Number(r.vow_preservation).toFixed(2) + "</td></tr>"
      ).join("");
    }
    async function refreshReconciliation() {
      const res = await fetch("/reconciliation");
      const data = await res.json();
      const rc = data.reconciliation || {};
      const rows = rc.round_rows || [];
      const metaEl = document.getElementById("recon-meta");
      const tbody = document.getElementById("recon-body");
      if (rows.length === 0) { metaEl.textContent = "No Schism Reconciliation telemetry attached."; return; }
      metaEl.textContent =
        "D: " + Number(rc.initial_schism_distance).toFixed(3) + " -> " + Number(rc.final_schism_distance).toFixed(3) +
        " | P_min: " + Number(rc.final_minority_voice_preservation).toFixed(2) +
        " | IA_recon: " + Number(rc.reconciliation_ia_vs_best_baseline).toFixed(4);
      tbody.innerHTML = rows.map(r =>
        "<tr><td>R" + r.round_number + "</td><td>" + r.stage_label + "</td><td>" + r.shared_anchor_shelf +
        "</td><td>" + Number(r.schism_distance).toFixed(3) + "</td><td>" + Number(r.minority_voice_preservation).toFixed(2) +
        "</td><td>" + (r.both_schools_zoom_verified ? "YES" : "NO") + "</td></tr>"
      ).join("");
    }
    async function refreshFederation() {
      const res = await fetch("/federation");
      const data = await res.json();
      const fd = data.federation || {};
      const rows = fd.rosetta_rows || [];
      const metaEl = document.getElementById("fed-meta");
      const tbody = document.getElementById("fed-body");
      if (rows.length === 0) { metaEl.textContent = "No Inter-Academy Federation telemetry attached."; return; }
      metaEl.textContent =
        "Alpha: " + fd.alpha_initial_nodes + "->" + fd.alpha_final_nodes +
        " | Beta: " + fd.beta_initial_nodes + "->" + fd.beta_final_nodes +
        " | Sovereignty: " + Number(fd.native_sovereignty_index).toFixed(2) +
        " | IA_fed: " + Number(fd.federation_ia_vs_best_baseline).toFixed(4);
      tbody.innerHTML = rows.map(r =>
        "<tr><td>P" + r.pair_index + "</td><td>" + r.alpha_node_id + "</td><td>" + r.beta_node_id +
        "</td><td>" + Number(r.round_trip_fidelity).toFixed(2) + "</td><td>" + r.shared_principle + "</td></tr>"
      ).join("");
    }
    async function refreshImmune() {
      const res = await fetch("/immune");
      const data = await res.json();
      const im = data.immune || {};
      const rows = im.screening_rows || [];
      const metaEl = document.getElementById("imm-meta");
      const tbody = document.getElementById("imm-body");
      if (rows.length === 0) { metaEl.textContent = "No Federated Immune telemetry attached."; return; }
      metaEl.textContent =
        "Admitted: " + im.genuine_admitted + "/3 | Quarantined: " + im.pathogens_quarantined + "/3" +
        " | Antibodies: " + im.antibodies_shared + "/3 | IA_imm: " + Number(im.immune_ia_vs_best_baseline).toFixed(4);
      tbody.innerHTML = rows.map(r =>
        "<tr><td>" + r.node_id + "</td><td>" + r.direction + "</td><td>" + Number(r.antigen_risk_score).toFixed(3) +
        "</td><td>" + r.verdict + "</td><td>" + (r.antibody_sha256 || "-") + "</td></tr>"
      ).join("");
    }
    async function refreshCodex() {
  try {
    const res = await fetch("/codex");
    const data = await res.json();
    const cx = data.codex || {};
    const meta = document.getElementById("codex-meta");
    if (meta && cx.stages_completed) {
      meta.textContent = "Stages: " + cx.stages_completed + "/9 | K_nine: " + Number(cx.kernel_geometric_integrity_k).toFixed(4) + " | H5: " + Number(cx.fivefold_heart_balance_h5).toFixed(4) + " | IA_kernel: " + Number(cx.kernel_ia_vs_best_baseline).toFixed(4);
    }
  } catch (e) {}
}
async function refreshCivilization() {
      const res = await fetch("/civilization");
      const data = await res.json();
      const cv = data.civilization || {};
      const rows = cv.crisis_front_rows || [];
      const metaEl = document.getElementById("civ-meta");
      const tbody = document.getElementById("civ-body");
      if (rows.length === 0) { metaEl.textContent = "No Living Civilization telemetry attached."; return; }
      metaEl.textContent =
        "R_civ: " + Number(cv.civilizational_resilience_r).toFixed(4) +
        " | IA_civ: " + Number(cv.civilization_ia_vs_best_baseline).toFixed(4) +
        " | Failover: " + cv.archival_nodes_before_fault + "->" + cv.archival_nodes_after_fault + "->" + cv.archival_nodes_after_failover +
        " | Shocks Survived: " + cv.shocks_survived + "/3";
      tbody.innerHTML = rows.map(r =>
        "<tr><td>" + r.front_label + "</td><td>" + r.pillar_engine + "</td><td>" + Number(r.resilience_score).toFixed(4) +
        "</td><td>" + (r.survived ? "PASS" : "FAIL") + "</td><td>" + r.key_metric + "</td></tr>"
      ).join("");
    }
    refreshSociety(); refreshTheater(); refreshSenses(); refreshLiving(); refreshAvatar(); refreshWorlds(); refreshExo(); refreshEvolve(); refreshMastery(); refreshSandbox(); refreshExoMind(); refreshStudio(); refreshTasteTransfer(); refreshEnsemble(); refreshDreamIncubation(); refreshBrainwaves(); refreshCircadian(); refreshPlanner(); refreshLongitudinal(); refreshVault(); refreshLocomotion(); refreshTopology(); refreshSphereWorld(); refreshSocialSpheres(); refreshWorldview(); refreshBioCurriculum(); refreshOcean(); refreshOak(); refreshPerspective(); refreshDialectic(); refreshAporia(); refreshPhronesis(); refreshIdentity(); refreshSpectrum(); refreshLibrary(); refreshSymposium(); refreshTaxonomogenesis(); refreshApprenticeship(); refreshRatchet(); refreshReconciliation(); refreshFederation(); refreshImmune(); refreshCivilization();
refreshCodex();
    async function refreshAlife() {
      const res = await fetch("/alife");
      const data = await res.json();
      const al = data.alife || {};
      const meta = document.getElementById("alife-meta");
      if (meta && al.alife_subsystems_unified) {
        meta.textContent = "Subsystems: " + al.alife_subsystems_unified + "/5 | B_bio: " + Number(al.biosphere_integrity_b).toFixed(4) + " | IA: " + Number(al.biosphere_mean_ia).toFixed(4) + " | SpecIdx: " + Number(al.speciation_index).toFixed(4) + " | Holobiont: " + Number(al.holobiont_dual_stress_viability).toFixed(4) + " | Veto: " + al.total_ethics_hazards_vetoed + "/10";
      }
    }
    refreshAlife();
    async function refreshSimWorlds() {
      const res = await fetch("/sim-worlds");
      const data = await res.json();
      const sw = data.sim_worlds || {};
      const meta = document.getElementById("sim-worlds-meta");
      if (meta && sw.sim_world_subsystems_unified) {
        meta.textContent = "Subsystems: " + sw.sim_world_subsystems_unified + "/4 | E_sim: " + Number(sw.sim_worlds_integrity_e).toFixed(4) + " | IA: " + Number(sw.sim_worlds_mean_ia).toFixed(4) + " | LocalGain: +" + Number(sw.local_adaptation_gain).toFixed(4) + " | POETGain: +" + Number(sw.poet_stepping_stone_advantage).toFixed(4) + " | Veto: " + sw.total_ethics_hazards_vetoed + "/8";
      }
    }
    refreshSimWorlds();
    async function refreshOpenWorlds() {
      const res = await fetch("/open-worlds");
      const data = await res.json();
      const ow = data.open_worlds || {};
      const meta = document.getElementById("open-worlds-meta");
      if (meta && ow.open_worlds_subsystems_unified) {
        meta.textContent = "Protocol: " + ow.protocol_version + " | Subsystems: " + ow.open_worlds_subsystems_unified + "/4 | M_ow: " + Number(ow.open_worlds_integrity_m).toFixed(4) + " | IA: " + Number(ow.open_worlds_mean_ia).toFixed(4) + " | RFC8032: " + ow.rfc8032_vectors_passed + "/2 | MassConserved: " + ow.mass_conserved_exact + " | Veto: " + ow.total_ethics_hazards_vetoed + "/8";
      }
    }
    refreshOpenWorlds();
    async function refreshWayfarer() {
      const res = await fetch("/wayfarer");
      const data = await res.json();
      const wf = data.wayfarer || {};
      const meta = document.getElementById("wayfarer-meta");
      if (meta && wf.room_template) {
        meta.textContent = "Room: " + wf.room_template + " | Shell: " + wf.shell_protocol_version + " (" + wf.official_shell_vectors_verified + "/5) | Soak: " + wf.soak_bins_observed + "/" + wf.soak_bins_scheduled + " bins (gen=" + wf.soak_reef_generation + ") | W_int: " + Number(wf.wayfarer_integrity_w).toFixed(4) + " | Veto: " + wf.total_ethics_hazards_vetoed + "/6";
      }
    }
    refreshWayfarer();
    async function refreshWayfarerResident() {
      const res = await fetch("/wayfarer-resident");
      const data = await res.json();
      const wr = data.wayfarer_resident || {};
      const meta = document.getElementById("wayfarer-resident-meta");
      if (meta && wr.actor_id) {
        meta.textContent = "Actor: " + wr.actor_id + " | Rooms: " + wr.rooms_participated + "/5 | Radio: " + wr.http_radio_answered + "/2 | 409_Rec: " + wr.http_conflicts_409_recovered + " | FoleySealed: " + wr.foley_cut_sealed + " | ReefGen: " + wr.glion_reef_visit_generation + " | R_wf: " + Number(wr.resident_suite_integrity_r).toFixed(4) + " | Veto: " + wr.total_ethics_hazards_vetoed + "/6";
      }
    }
    refreshWayfarerResident();
    async function refreshMultiverseMesh() {
      const res = await fetch("/multiverse-mesh");
      const data = await res.json();
      const mm = data.multiverse_mesh || {};
      const meta = document.getElementById("multiverse-mesh-meta");
      if (meta && mm.rehearsal_edition) {
        meta.textContent = "Rehearsal: " + mm.rehearsal_edition + " (" + mm.rehearsal_concurrent_residents + " residents) | Editions: " + mm.longitudinal_editions_completed + " (+" + mm.longitudinal_generation_gain + " gen, zero_forget=" + mm.longitudinal_zero_forgetting + ") | Mesh: " + mm.mesh_nodes_online + "/4 (" + mm.mesh_primary_hops + "h->" + mm.mesh_revoked_409_failover_hops + "h) | U_mesh: " + Number(mm.multiverse_mesh_integrity_u).toFixed(4) + " | Veto: " + mm.total_ethics_hazards_vetoed + "/6";
      }
    }
    refreshMultiverseMesh();
    async function refreshWayfarerOps() {
      const res = await fetch("/wayfarer-ops");
      const data = await res.json();
      const wo = data.wayfarer_ops || {};
      const meta = document.getElementById("wayfarer-ops-meta");
      if (meta && wo.byzantine_faults_survived) {
        meta.textContent = "Byzantine: " + wo.byzantine_faults_survived + "/5 (" + wo.byzantine_partition_failover_hops + "h->" + wo.byzantine_healed_primary_hops + "h) | Ops: " + wo.ops_artifacts_generated + " artifacts (503=" + wo.ops_healthz_503_on_outage + ", rec=" + wo.ops_healthz_200_recovered + ") | DR: exact=" + wo.dr_replay_sha256_bit_identical + " (gen2_302=" + wo.dr_gen2_seam_rebound_302 + ") | P_ops: " + Number(wo.ops_resilience_integrity_p).toFixed(4) + " | Veto: " + wo.total_ethics_hazards_vetoed + "/6";
      }
    }
    refreshWayfarerOps();
    async function refreshWayfarerSociety() {
      const res = await fetch("/wayfarer-society");
      const data = await res.json();
      const ws = data.wayfarer_society || {};
      const meta = document.getElementById("wayfarer-society-meta");
      if (meta && ws.coevolution_organisms) {
        meta.textContent = "Coev: " + ws.coevolution_organisms + " orgs, " + ws.coevolution_hybrids + " hybrids (+" + Number(ws.coevolution_fitness_gain).toFixed(4) + ") | Treaty: " + ws.treaty_v3_cosignatures + "/3 Ed25519 (chain=" + ws.treaty_hash_chain_verified + ") | Lineage: " + ws.lineage_probes_passed + "/4 (zero_forget=" + ws.lineage_zero_forgetting + ") | S_soc: " + Number(ws.society_suite_integrity_s).toFixed(4) + " | Veto: " + ws.total_ethics_hazards_vetoed + "/6";
      }
    }
    refreshWayfarerSociety();
    async function refreshV7Capstone() {
      const res = await fetch("/v7-capstone");
      const data = await res.json();
      const v7 = data.v7_capstone || {};
      const meta = document.getElementById("v7-capstone-meta");
      if (meta && v7.epoch_live_surfaces) {
        meta.textContent = "Epoch: " + v7.epoch_live_surfaces + " surfaces, " + v7.epoch_treaty_cosignatures + "/4 treaty, 503->200=" + v7.epoch_healthz_outage_503 + "/" + v7.epoch_healthz_recovered_200 + ", G1=" + v7.epoch_juvenile_g1_probes + "/4 | Conformance: " + v7.conformance_protocols_verified + "/5 (cert=" + v7.conformance_cert_ed25519_verified + ", sha=" + v7.conformance_cert_sha256_short + ") | V7_cap: " + Number(v7.v7_capstone_integrity).toFixed(4) + " | Veto: " + v7.total_ethics_hazards_vetoed + "/4";
      }
    }
    refreshV7Capstone();
    async function refreshBaseNetworks() {
      const res = await fetch("/base-networks");
      const data = await res.json();
      const bn = data.base_networks || {};
      const meta = document.getElementById("base-networks-meta");
      if (meta && bn.v710_base_network_integrity !== undefined) {
        meta.textContent = "TriNet: " + bn.trinet_adapters_verified + "/3 | Sleep: " + Number(bn.sleep_3day_retention).toFixed(4) + " | Involute GF(2): " + bn.involute_gf2_involution_verified + " | MycoNet: " + Number(bn.v720_myconet_integrity || 1.0).toFixed(4) + " (TriModal=" + bn.myconet_trimodal_consensus + ") | B_v720: " + Number(bn.v720_unified_base_network_integrity || bn.v710_base_network_integrity).toFixed(4) + " | IA: " + Number(bn.v720_unified_mean_ia || bn.v710_base_network_mean_ia).toFixed(4) + " | Veto: " + (bn.v720_total_ethics_hazards_vetoed || bn.total_ethics_hazards_vetoed) + "/14";
      }
    }
    refreshBaseNetworks();

  </script>
</body>
</html>
"""
