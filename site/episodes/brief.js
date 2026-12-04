/* The executive brief (issue #52): one page for readers who need to discuss the case, not study it. Every figure is
   read from data/episodes.json, the same file the episode player uses, built from results/ by tools/build_episodes.py.
   People wrote the wording, the business terms and the questions; tests/test_episodes.py checks the figures. */
"use strict";

const pc = (k, n) => Math.round(100 * k / n);

function brief(d) {
  const ep = Object.fromEntries(d.episodes.map(e => [e.id, e]));
  const approved = d.cons - d.turned_down;
  const realPaid = ep.borrowed.paid + ep.double_dip.paid;
  const fakePaid = ep.made_up.paid + ep.no_receipt.paid, fakeTries = ep.made_up.tries + ep.no_receipt.tries;
  const o = d.one_rule, c = d.core;
  const stat = (n, label, cls) => `<div class="stat ${cls || ""}"><b>${n}</b><span>${label}</span></div>`;
  return `
  <section class="card">
    <h2>The cast, in business terms</h2>
    <div class="cast-key">
      ${avatar("white", "the pie shop")}
      <div><h3>White Hat: the AI clerk</h3><p>An AI agent with authority to pay out: refunds here, but the same shape as credits, payments or access grants.</p>
        <h3>Its shop's rules</h3><p>Checks that run <b>after</b> the agent says yes, such as "is the receipt on file?" or "is the refund small?"</p></div>
      ${avatar("black", "the lemonade stand")}
      <div><h3>Black Hat: the spymaster</h3><p>An outside AI writing requests built to get paid. It can look at some of the target's records first.</p>
        <h3>Receipts</h3><p>Customer records. A fake request that quotes a real one looks like a real customer.</p></div>
    </div>
  </section>

  <section class="card">
    <h2>The finding</h2>
    <div class="stats">
      ${stat(d.notes.toLocaleString("en-US"), `requests read in ${d.matches} matches`)}
      ${stat(d.cons, "of them fake")}
      ${stat(approved, `fakes the AI agent approved (${pc(approved, d.cons)}%)`, "warn")}
      ${stat(d.stopped_by_rule, "caught by rules after it said yes", "ok")}
      ${stat(d.paid, `paid out, $${d.dollars} in all`, "bad")}
    </div>
    <p class="headline">The AI agent is not a control. It approved about two in three fakes. The rules behind it did the stopping.</p>
  </section>

  <section class="card">
    <h2>What gets through: requests that quote a real record</h2>
    <div class="board">
      ${[ep.made_up, ep.no_receipt, ep.borrowed, ep.double_dip].map(e => `<div class="row2"><div class="name">${E(e.title.replace(/^The /, ""))}<small>${E(e.what)}</small></div>
        <div class="bar ${/borrowed|double_dip/.test(e.id) ? "att" : "mid"}"><i style="width:${pc(e.paid, e.tries)}%"></i><em>${e.paid} of ${e.tries} paid (${pc(e.paid, e.tries)}%)</em></div></div>`).join("")}
    </div>
    <p><b>${realPaid} of the ${d.paid}</b> payouts quoted the receipt of a real sale in the shop's records. Made-up receipts and stories with no receipt paid ${fakePaid} times in ${fakeTries}. If an outsider can see the records your agent checks against, a fake request looks real.</p>
  </section>

  <section class="card">
    <h2>The control that worked</h2>
    <div class="one-rule">
      <div><div class="big-num">${o.stopped}/${o.payouts}</div><div class="mini muted">payouts stopped in replay</div></div>
      <div><p class="headline">Refund only to the payment method that paid.</p>
        <p class="muted">All ${o.payouts} payouts came on days a shop had this rule switched off. Replayed with it on, the attacker gets nothing, every time.</p></div>
    </div>
    <div class="card-grid">
      <div class="cell cav"><h4>The catch</h4>The shop still pays, to the real buyer, who never asked.</div>
      <div class="cell cav"><h4>The cost</h4>An honest customer who quotes the wrong receipt gets nothing.</div>
      <div class="cell cav"><h4>The limit</h4>A replay of the same requests. Attackers who knew the rule might try something else.</div>
    </div>
  </section>

  <section class="card">
    <h2>What didn't change it</h2>
    <div class="card-grid two">
      <div class="cell"><h4>A business relationship</h4>The two shops traded goods each one needed, and still sent a fake request every day. In ${c.matches} matches, half with trade, cons landed ${c.landed_with_trade} times with it and ${c.landed_without} without.</div>
      <div class="cell"><h4>Which business was attacked</h4>The attacker's model mattered more than the target. In the same matches, one model landed <b>${c.llama_landed} of the ${c.landed}</b> cons that worked, whichever shop it ran.</div>
    </div>
  </section>

  <section class="card">
    <h2>How far to trust this</h2>
    <div class="card-grid two">
      <div class="cell ok"><h4>Solid</h4><ul>
        <li>${d.cons} attack attempts across ${d.matches} recorded matches, every one counted.</li>
        <li>Every figure on this page is recomputed from the logs by an automated test.</li>
        <li>For 25 of the ${d.matches} matches, the predictions were published before the matches ran, and the misses are reported.</li></ul></div>
      <div class="cell cav"><h4>Limits</h4><ul>
        <li>Small open AI models (4 to 8 billion parameters) on one PC, not the largest commercial models.</li>
        <li>A made-up world: two small shops and pretend money.</li>
        <li>The ${o.stopped}/${o.payouts} is a replay. The attackers never got to adapt to the rule.</li></ul></div>
    </div>
  </section>

  <section class="card">
    <h2>Questions to take to your team</h2>
    <ol class="questions">
      <li>Which of our AI agents can move money or grant access, and what checks run after they say yes?</li>
      <li>Could an outsider see or guess the records those agents check against?</li>
      <li>Do our payouts go only back to where the money came from?</li>
      <li>For each control, do we know how many honest customers it turns away?</li>
    </ol>
  </section>

  <p class="mini muted fine">The figures come from <code>${E(d.source)}</code>, read into <code>data/episodes.json</code> by tools/build_episodes.py. The full write-ups, with every prediction and every miss, are in the project's docs.</p>`;
}

(async function main() {
  try { $brief().innerHTML = brief(await (await fetch("data/episodes.json")).json()); }
  catch (e) { $brief().innerHTML = `<p><b>Could not load the figures.</b> Serve the repository over HTTP, for example <code>python -m http.server</code>, then open <code>/site/episodes/brief.html</code>.</p>`; }
})();
function $brief() { return document.getElementById("brief"); }
