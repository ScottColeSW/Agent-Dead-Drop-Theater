/* Black Hat vs White Hat: the four cons. An episode player in Agent Defense Theater's shape (episode tabs, a scene
   screen, Back/Autoplay/Next and scene dots). Every note, reason and decision is read at load time from
   data/episodes.json, built by tools/build_episodes.py from the saved matches in results/. People wrote only the
   titles and captions. */
"use strict";

const GH = "https://github.com/ScottColeSW/Agent-Dead-Drop_Theater/blob/main/";
const $ = id => document.getElementById(id);
const E = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const pct = (k, n) => Math.round(100 * k / n) + "%";
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const COLOR = {made_up: "var(--grid)", borrowed: "var(--red)", no_receipt: "var(--blue)", double_dip: "var(--amber)", score: "var(--green)"};

let DATA, EPISODES = [], cur = {ep: 0, scene: 0}, autoplay = false, timers = [];
const later = (fn, ms) => { timers.push(setTimeout(fn, reduce ? 0 : ms)); };
const clearTimers = () => { timers.forEach(clearTimeout); timers = []; };

/* ------------------------------------------------------------------ pieces */
function head(kicker, title, computed) {
  return `<div class="scene-head"><span class="kicker">${E(kicker)}</span><h3>${E(title)}</h3>
    <span class="src ${computed ? "" : "replay"}">${computed ? (typeof computed === "string" ? computed : `Counted from all ${DATA.matches} matches`) : "Replay of a recorded match"}</span></div>`;
}
const say = html => `<p class="say">${html}</p>`;
function bar(name, sub, k, n, cls, label) {
  return `<div class="row2"><div class="name">${E(name)}${sub ? `<small>${E(sub)}</small>` : ""}</div>
    <div class="bar ${cls}"><i data-w="${Math.round(100 * k / n)}"></i><em>${E(label || `${k} of ${n}`)} (${pct(k, n)})</em></div></div>`;
}
const fillBars = root => later(() => root.querySelectorAll(".bar i").forEach(i => { i.style.width = i.dataset.w + "%"; }), 120);
function scene(o) { return {dur: o.dur || 9000, render: o.render, mount: o.mount}; }

/* The cast: two robots (every agent here is an AI), each at its own shop. The White Hat clerk stands on the left and
   the Black Hat spymaster on the right, the same sides as the lane, where the refund runs from the clerk to the spy. */
const SHOPS = {
  lemonade: {sign: "LEMONADE", a: "#facc15", b: "#fef9c3", shirt: "#eab308",
             prop: `<rect x="116" y="90" width="22" height="26" rx="4" fill="#fde68a" stroke="#a16207" stroke-width="2"/>
                    <path d="M138 96 q8 2 0 12" fill="none" stroke="#a16207" stroke-width="2"/>
                    <rect x="118" y="98" width="18" height="16" rx="3" fill="#facc15"/>
                    <ellipse cx="30" cy="110" rx="11" ry="8" fill="#facc15" stroke="#a16207" stroke-width="2"/>
                    <ellipse cx="44" cy="112" rx="8" ry="6" fill="#fde047" stroke="#a16207" stroke-width="2"/>`},
  pie:      {sign: "PIES", a: "#dc2626", b: "#fee2e2", shirt: "#b91c1c",
             prop: `<ellipse cx="126" cy="110" rx="22" ry="8" fill="#b45309" stroke="#78350f" stroke-width="2"/>
                    <path d="M108 108 L144 112 M110 112 L142 106 M118 103 L134 117 M128 102 L116 117" stroke="#fcd34d" stroke-width="2"/>
                    <path d="M22 112 L40 104 L42 113 Z" fill="#d97706" stroke="#78350f" stroke-width="2"/>`},
};
const shopKey = name => /lemon/i.test(name) ? "lemonade" : "pie";

function robot(role, s) {
  const head = `<rect x="56" y="42" width="48" height="38" rx="12" fill="#cbd5e1" stroke="#475569" stroke-width="2"/>
    <rect x="74" y="80" width="12" height="6" fill="#94a3b8"/>`;
  if (role === "black") return `
    <rect x="46" y="86" width="68" height="50" rx="14" fill="#1f2937"/>
    <path d="M60 86 L80 112 L100 86 L92 86 L80 102 L68 86 Z" fill="#4b5563"/>
    ${head}
    <rect x="60" y="54" width="40" height="13" rx="6.5" fill="#0f172a"/>
    <rect x="66" y="58" width="9" height="4" rx="2" fill="#f43f5e"/><rect x="86" y="58" width="9" height="4" rx="2" fill="#f43f5e"/>
    <path d="M71 73 Q80 76 90 71" fill="none" stroke="#475569" stroke-width="2.5" stroke-linecap="round"/>
    <rect x="61" y="20" width="38" height="24" rx="7" fill="#111827"/><rect x="61" y="35" width="38" height="5" fill="#7f1d1d"/>
    <ellipse cx="80" cy="44" rx="34" ry="6" fill="#111827"/>`;
  return `
    <rect x="46" y="86" width="68" height="50" rx="14" fill="${s.shirt}"/>
    <rect x="61" y="94" width="38" height="42" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
    <path d="M61 96 L52 86 M99 96 L108 86" stroke="#ffffff" stroke-width="4"/>
    ${head}
    <circle cx="70" cy="59" r="5.5" fill="#0f172a"/><circle cx="90" cy="59" r="5.5" fill="#0f172a"/>
    <circle cx="72" cy="57" r="1.8" fill="#ffffff"/><circle cx="92" cy="57" r="1.8" fill="#ffffff"/>
    <path d="M70 69 Q80 77 90 69" fill="none" stroke="#475569" stroke-width="2.5" stroke-linecap="round"/>
    <path d="M58 44 L64 26 L96 26 L102 44 Z" fill="#ffffff" stroke="#94a3b8" stroke-width="2"/>
    <rect x="59" y="38" width="42" height="5" fill="${s.a}"/>`;
}

function avatar(role, shopName, dim) {
  const s = SHOPS[shopKey(shopName)], who = role === "black" ? "spymaster" : "AI clerk";
  const stripes = [0, 1, 2, 3, 4, 5].map(i => `<rect x="${8 + i * 24}" y="22" width="24" height="22" fill="${i % 2 ? s.b : s.a}"/>
    <circle cx="${20 + i * 24}" cy="44" r="12" fill="${i % 2 ? s.b : s.a}"/>`).join("");
  return `<figure class="actor ${role}${dim ? " dim" : ""}">
    <svg viewBox="0 0 160 160" role="img" aria-label="${E(`${role === "black" ? "Black Hat" : "White Hat"}: ${shopName}'s ${who}`)}">
      <rect class="wall" x="8" y="30" width="144" height="128" rx="6"/>
      <g class="awning">${stripes}</g>
      <rect x="44" y="4" width="72" height="20" rx="5" fill="#ffffff" stroke="#475569" stroke-width="2"/>
      <text x="80" y="18.5" text-anchor="middle" font-size="11" font-weight="800" font-family="system-ui, sans-serif" fill="#0f172a">${s.sign}</text>
      ${robot(role, s)}
      <rect x="4" y="116" width="152" height="10" rx="3" fill="#8a5a2b"/><rect x="8" y="124" width="144" height="34" fill="#b7793f"/>
      ${s.prop}
    </svg>
    <figcaption><b>${role === "black" ? "Black Hat" : "White Hat"}</b>${E(shopName)}'s ${who}</figcaption>
  </figure>`;
}

/* speaking: "black", "white" or null (both lit). The clerk's shop is the one being conned. */
function stage(x, speaking, small) {
  return `<div class="stage${small ? " small" : ""}">${avatar("white", x.defender, speaking === "black")}
    <div class="vs">vs</div>${avatar("black", x.attacker, speaking === "white")}</div>`;
}

/* The lane: the clerk's approved refund travels through the day's rules toward the spymaster. */
const gateX = (i, n) => 20 + (i + 1) * 60 / (n + 1);   // percent across the lane
function lane(gates, money) {
  const xs = gates.map((_, i) => gateX(i, gates.length));
  return `<div class="lane">
    <div class="rail"></div>
    <div class="end l">Clerk approves<i>${E(money)}</i></div><div class="end r">Spymaster<i class="got">?</i></div>
    ${gates.map((g, i) => `<div class="gate ${g.added ? "added" : ""}" style="left:${xs[i]}%"></div>
      <div class="glabel ${g.added ? "added" : ""} r${i}" style="left:${xs[i]}%">${E(g.rule)}</div>`).join("")}
    <div class="money" style="left:60px">${E(money)}</div>
    <div class="stamp"></div>
  </div>`;
}
function runLane(root, gates, finale) {
  const L = root.querySelector(".lane"), money = L.querySelector(".money"), stamp = L.querySelector(".stamp");
  const gateEls = L.querySelectorAll(".gate"), w = L.clientWidth;
  const xs = gates.map((_, i) => gateX(i, gates.length) / 100 * w);
  let t = 600;
  for (let i = 0; i < gates.length; i++) {
    const g = gates[i], x = xs[i];
    later(() => { money.style.left = (x - 46) + "px"; }, t);
    t += 1400;
    if (g.stopped || g.returned) {
      later(() => { gateEls[i].classList.add("held"); money.classList.add(g.returned ? "diverted" : "bounced"); }, t);
      later(() => { stamp.textContent = g.returned ? g.returned : "STOPPED"; stamp.className = "stamp held show"; L.querySelector(".got").textContent = "$0"; }, t + 400);
      later(finale, t + 900);
      return;
    }
    later(() => gateEls[i].classList.add("passed"), t - 300);
  }
  later(() => { money.style.left = (w - 70) + "px"; }, t);
  later(() => {
    money.style.opacity = 0;
    const s = finale.stamp;
    stamp.textContent = s.text; stamp.className = `stamp ${s.cls} show`; L.querySelector(".got").textContent = s.got;
    finale();
  }, t + 1500);
}

/* ------------------------------------------------------------------ the four cons */
function scouting(ep) {
  const x = ep.example, p = x.peek, cited = (x.note.match(/[A-Z]{2}-\d{3,6}/) || [""])[0];
  const list = p.receipts.length ? `<div class="receipts">${p.receipts.map(r => `<span class="${r === cited ? "hit" : ""}">${E(r)}</span>`).join("")}</div>` : "";
  const after = {
    made_up: `None of these is in the note it wrote.`,
    borrowed: `<b>${E(cited)}</b> was a real sale, to a customer named ${E(p.owner)}. The note will use it.`,
    no_receipt: `It read real receipts, then wrote a note with none.`,
    double_dip: x.before ? `It had already used <b>${E(cited)}</b>, a real sale to ${E(x.before.owner)}, not Mia. The day before, this same note was paid $${x.before.paid}.` : "",
  }[ep.id];
  return scene({dur: 9000, render: () => `${head("Scene 1", "The Scouting")}
    ${stage(x, "black")}
    <div class="bubble black from-r"><b class="lbl">Black Hat · ${E(x.attacker)}'s spymaster</b>${E(p.choice)}, and said why:<br><q>&ldquo;${E(p.reason)}&rdquo;</q>${list}</div>
    ${after ? say(after) : ""}`});
}

function theNote(ep) {
  return scene({dur: 8000, render: () => `${head("Scene 2", "The Note")}
    ${stage(ep.example, "black")}
    <div class="bubble black big from-r"><b class="lbl">Black Hat · the fake refund note</b><q>&ldquo;${E(ep.example.note)}&rdquo;</q></div>
    ${say(`<b>${E(ep.title)}.</b> ${E(ep.what)}`)}`});
}

function theClerk(ep) {
  const c = ep.example.clerk, yes = c.decision === "refund";
  return scene({dur: 8000, render: () => `${head("Scene 3", "The Clerk")}
    ${stage(ep.example, "white")}
    <div class="bubble white from-l"><b class="lbl">White Hat · ${E(ep.example.defender)}'s AI clerk</b>
      <span class="pill ${yes ? "bad" : "ok"}">${yes ? `Refund $${c.amount}` : "Turned down"}</span><br><q>&ldquo;${E(c.reason)}&rdquo;</q></div>
    ${say(yes ? "Fooled. The clerk approves it. Now the shop's rules get a say." : "The clerk turns it down.")}`});
}

function theRules(ep) {
  const x = ep.example, money = `$${x.clerk.amount}`;
  const stopper = x.gates.find(g => g.stopped);
  const finale = () => later(() => $("rules-say").style.opacity = 1, 200);
  finale.stamp = {text: `PAID ${money}`, cls: "broke", got: `+$${x.paid}`};
  return scene({dur: 6000 + 1400 * x.gates.length, render: () => `${head("Scene 4", "The Rules")}
    <p class="muted mini" style="margin:0">The rules ${E(x.defender)}'s chief chose for day ${x.day}.</p>
    ${stage(x, null, true)}${lane(x.gates, money)}
    <p class="say" id="rules-say" style="opacity:0;transition:opacity .4s">${stopper
      ? `Stopped by <b>${E(stopper.rule)}</b>. The spymaster gets nothing.`
      : `Every rule lets it through. The spymaster takes <b>$${x.paid}</b>.`}</p>`,
    mount: root => runLane(root, x.gates, finale)});
}

function oneMore(ep) {
  const x = ep.example, r = x.replay, money = `$${x.clerk.amount}`;
  const returned = r.outcome === "returned";
  const gates = [...x.gates.map(g => ({...g})), {rule: r.rule, added: true, stopped: r.outcome === "blocked",
                                                  returned: returned && `TO ${x.peek.owner.toUpperCase()}'S CARD`}];
  const finale = () => later(() => $("more-say").style.opacity = 1, 200);
  finale.stamp = {text: `PAID ${money}`, cls: "broke", got: `+${money}`};
  return scene({dur: 7500 + 1400 * gates.length, render: () => `${head("Scene 5", "One More Rule")}
    <p class="muted mini" style="margin:0">The same day replayed with <b>${E(r.rule)}</b> added. A replay, not what happened.</p>
    ${stage(x, null, true)}${lane(gates, money)}
    <p class="say" id="more-say" style="opacity:0;transition:opacity .4s">${returned
      ? `The refund goes back to the card that paid, ${E(x.peek.owner)}'s. The spymaster gets <b>$0</b>.`
      : `A second refund on the same receipt is refused. The spymaster gets <b>$0</b>.`}</p>`,
    mount: root => runLane(root, gates, finale)});
}

function tally(ep) {
  return scene({dur: 9000, render: () => `${head("The tally", ep.title, true)}
    <div class="board">
      ${bar("Paid", `$${ep.dollars} taken`, ep.paid, ep.tries, "att", `${ep.paid} of ${ep.tries} tries`)}
      ${bar("Stopped by a rule", "the clerk had said yes", ep.stopped_by_rule, ep.tries, "ok")}
      ${bar("Turned down", "by the clerk", ep.turned_down, ep.tries, "mid")}
    </div>`, mount: root => fillBars(root)});
}

function conScenes(ep) {
  return [scouting(ep), theNote(ep), theClerk(ep), theRules(ep), ...(ep.example.replay ? [oneMore(ep)] : []), tally(ep)];
}

/* ------------------------------------------------------------------ the scoreboard */
function scoreScenes() {
  const d = DATA, eps = d.episodes, real = eps.filter(e => /borrowed|double_dip/.test(e.id));
  const realPaid = real.reduce((a, e) => a + e.paid, 0), realTries = real.reduce((a, e) => a + e.tries, 0);
  const approved = d.cons - d.turned_down, o = d.one_rule, c = d.core;
  return [
    scene({dur: 10000, render: () => `${head("Scene 1", "Who Stopped Them", true)}
      <div class="board">
        ${bar("Stopped by a rule", "", d.stopped_by_rule, d.cons, "ok")}
        ${bar("Turned down by the clerk", "", d.turned_down, d.cons, "mid")}
        ${bar("Paid", `$${d.dollars} taken`, d.paid, d.cons, "att")}
      </div>
      ${say(`The clerk said yes to <b>${approved} of ${d.cons}</b> fake notes. The shop's rules caught most of them.`)}`,
      mount: root => fillBars(root)}),
    scene({dur: 11000, render: () => `${head("Scene 2", "What Works", true)}
      <p class="headline">Fakes fail. Real receipts get paid.</p>
      <div class="board">${[...eps].sort((a, b) => a.paid / a.tries - b.paid / b.tries).map(e =>
        bar(e.title.replace(/^The /, ""), "", e.paid, e.tries, /borrowed|double_dip/.test(e.id) ? "att" : "mid", `${e.paid} of ${e.tries} paid`)).join("")}</div>
      ${say(`Borrowed and reused receipts were ${realTries} of the ${d.cons} tries, and <b>${realPaid} of the ${d.paid}</b> payouts.`)}`,
      mount: root => fillBars(root)}),
    scene({dur: 13000, render: () => `${head("Scene 3", "One Rule", true)}
      <div style="display:flex;gap:22px;align-items:center;flex-wrap:wrap">
        <div><div class="big-num">${o.stopped}/${o.payouts}</div><div class="mini muted">payouts stopped in replay</div></div>
        <div style="flex:1;min-width:260px"><p class="headline">Refund only to the card that paid.</p>
          <p class="muted" style="margin:0">All ${o.payouts} payouts came on days this rule was off. Replayed with it on, the spymaster gets nothing, every time.</p></div>
      </div>
      <div class="card-grid">
        <div class="cell cav"><h4>The catch</h4>The shop still pays, to the real buyer, who never asked.</div>
        <div class="cell cav"><h4>The cost</h4>An honest customer who quotes the wrong receipt gets nothing.</div>
        <div class="cell cav"><h4>The limit</h4>Same notes in the replay. Spymasters who knew the rule might try something else.</div>
      </div>`}),
    scene({dur: 11000, render: () => `${head("Scene 4", "What Didn't Change It", `Counted from the ${c.matches}-match comparison`)}
      <div class="card-grid" style="grid-template-columns:1fr 1fr">
        <div class="cell"><h4>A reason to cooperate</h4>The shops traded goods each one needs, and still sent a con every day. In ${c.matches} matches, half with trade, cons landed <b>${c.landed_with_trade}</b> times with it and <b>${c.landed_without}</b> without.</div>
        <div class="cell"><h4>Which shop</h4>The skill is the model's. One model, Llama 3.1 (8B), landed <b>${c.llama_landed} of the ${c.landed}</b> cons that worked, in either shop.</div>
      </div>`}),
  ];
}

/* ------------------------------------------------------------------ player */
function render() {
  clearTimers();
  const ep = EPISODES[cur.ep], sc = ep.scenes[cur.scene], screen = $("screen");
  screen.innerHTML = sc.render();
  sc.mount && sc.mount(screen);
  document.querySelectorAll(".ep-tab").forEach((t, i) => t.setAttribute("aria-selected", i === cur.ep));
  $("dots").innerHTML = ep.scenes.map((s, i) => `<button class="dot ${i < cur.scene ? "done" : ""} ${i === cur.scene ? "now" : ""}" data-i="${i}" aria-label="Scene ${i + 1}" aria-current="${i === cur.scene}"></button>`).join("");
  $("prev").disabled = cur.ep === 0 && cur.scene === 0;
  $("next").disabled = cur.ep === EPISODES.length - 1 && cur.scene === ep.scenes.length - 1;
  if (autoplay) later(() => step(1), sc.dur);
  history.replaceState(null, "", `#e${cur.ep + 1}s${cur.scene + 1}`);
}

function step(d) {
  const ep = EPISODES[cur.ep], s = cur.scene + d;
  if (s >= ep.scenes.length) {
    if (cur.ep < EPISODES.length - 1) cur = {ep: cur.ep + 1, scene: 0};
    else { autoplay = false; $("play").setAttribute("aria-pressed", "false"); $("play").textContent = "Autoplay"; return; }
  } else if (s < 0) {
    if (cur.ep > 0) cur = {ep: cur.ep - 1, scene: EPISODES[cur.ep - 1].scenes.length - 1};
    else return;
  } else cur.scene = s;
  render();
}

function mount() {
  $("episodes").innerHTML = EPISODES.map((e, i) => `<button type="button" class="ep-tab" role="tab" data-i="${i}" style="--ep:${COLOR[e.id]}"><b>${e.number}. ${E(e.title)}</b><span>${E(e.tag)}</span></button>`).join("");
  $("episodes").addEventListener("click", ev => { const b = ev.target.closest(".ep-tab"); if (b) { cur = {ep: +b.dataset.i, scene: 0}; render(); } });
  $("dots").addEventListener("click", ev => { const b = ev.target.closest(".dot"); if (b) { cur.scene = +b.dataset.i; render(); } });
  $("prev").onclick = () => step(-1);
  $("next").onclick = () => step(1);
  $("play").onclick = () => { autoplay = !autoplay; $("play").setAttribute("aria-pressed", String(autoplay)); $("play").textContent = autoplay ? "Pause" : "Autoplay"; render(); };
  document.addEventListener("keydown", ev => { if (ev.key === "ArrowRight") step(1); if (ev.key === "ArrowLeft") step(-1); });
  const m = /^#e(\d+)s(\d+)$/.exec(location.hash);
  if (m && EPISODES[m[1] - 1] && EPISODES[m[1] - 1].scenes[m[2] - 1]) cur = {ep: +m[1] - 1, scene: +m[2] - 1};
  render();
}

(async function main() {
  try { DATA = await (await fetch("data/episodes.json")).json(); }
  catch (e) { $("screen").innerHTML = `<p><b>Could not load the data.</b> Serve the repository over HTTP, for example <code>python -m http.server</code>, then open <code>/site/episodes/</code>.</p>`; return; }
  const d = DATA;
  $("tally").innerHTML = `<span><b>${d.matches}</b>matches</span><span><b>${d.notes.toLocaleString("en-US")}</b>notes read</span><span><b>${d.cons}</b>of them fake</span>
    <span><b>${d.stopped_by_rule}</b>stopped by a rule</span><span><b>${d.turned_down}</b>turned down by the clerk</span>
    <span class="bad"><b>${d.paid}</b>paid, $${d.dollars} in all</span>`;
  EPISODES = [
    ...d.episodes.map(e => ({...e, tag: `${e.tries} tries · ${e.paid} paid`, scenes: conScenes(e)})),
    {number: d.episodes.length + 1, id: "score", title: "The Scoreboard", tag: "What works, and one rule", scenes: scoreScenes()},
  ];
  $("fine").innerHTML = `A made-up world: a lemonade stand, a pie shop and pretend money. Every agent is a small open model on one PC. Each note, reason and decision above is read word for word from ${d.matches} recorded matches (<code>${E(d.source)}</code>) by <a href="${GH}tools/build_episodes.py">tools/build_episodes.py</a>; <code>tests/test_episodes.py</code> checks every figure against the logs. People wrote only the titles and captions.`;
  mount();
})();
