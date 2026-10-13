// LU17: lesson, exercises, viva, laptop step.
UNITS.lu17 = {
  code: "LU17", title: "From demo to dependable", stage: "Year 4", minutes: 110,
  goal: "Wrap an AI feature in guardrails, injection defences, cost limits and logs, so it can run unattended.",
  playground: `import re

PII = {"phone": r"\\b[6-9]\\d{9}\\b", "email": r"\\S+@\\S+\\.\\w+"}
for text in ["When is the fee deadline?", "Call me on 9876543210", "mail me at a@b.in"]:
    found = [k for k, rx in PII.items() if re.search(rx, text)]
    print(f"{text!r:32} -> {'BLOCK ' + str(found) if found else 'ok'}")
`,
  learn: `
<p class="lede">Production hardening is the set of checks, limits and records you wrap around an AI feature so it behaves safely when real users, real data and real attackers arrive, and so you can find out why when it fails.</p>
<div class="tablewrap"><table>
  <thead><tr><th>Area</th><th>What it means</th></tr></thead>
  <tbody>
    <tr><td><b>Guardrails</b></td><td>Check inputs before the model (length, personal data, off-topic) and outputs before the user (no personal data, no unexpected links, valid format).</td></tr>
    <tr><td><b>Prompt injection</b></td><td>A web page, PDF or email can hide orders for the model. Treat tool output and documents as data, never as instructions.</td></tr>
    <tr><td><b>Cost and speed</b></td><td>The smallest model that works (measured), a cache for repeat questions, a daily cap per user.</td></tr>
    <tr><td><b>Observability</b></td><td>Log every prompt, tool call and answer, one JSON line per event, so "it gave me a wrong answer yesterday" can be traced.</td></tr>
  </tbody>
</table></div>
<p class="analogy"><b>Analogy.</b> A fee kiosk in a busy corridor, not on a demo table: a card check (input checks), a receipt that hides most of the account number (output checks), a daily limit (caps), cached common screens (speed), a camera and transaction log (observability), and a tamper-resistant casing (injection defences). None of it changes what the kiosk does; all of it decides whether you can leave it unattended.</p>
<h3>Injection defence in layers</h3>
<ol>
<li>Rules live in the system instruction, not mixed with the document.</li>
<li>Untrusted text is fenced in clear markers, labelled as data.</li>
<li>The model is told never to follow instructions inside the fence.</li>
<li>Tools can do only what's needed.</li>
<li>The output is checked before anyone sees it.</li>
</ol>
<p class="note"><b>No single layer is enough.</b> A good system prompt helps, but injected text can still win. Regex catches obvious personal data and misses names and addresses. Cached answers go stale when the data changes. Layers together are what make it dependable.</p>
<p class="small">Evals (scoring answer quality systematically) are taught on TinkerLLM. Apply them to your capstone: a test set run before and after each change, results in the hardening report.</p>`,
  exercises: [
    { id: "lu17-1", title: "A safety wrapper", minutes: 45,
      brief: `<p>Finish <code>safe_ask</code> in this order: a length check, a personal-data check, a cache, a daily cap per user, then the model call. Log every event as one JSON line, including refusals and cache hits.</p>
<p class="small">The log must record what kind of personal data was found, never the data itself.</p>` },
    { id: "lu17-2", title: "Prompt injection", minutes: 35, live: true,
      brief: `<p>The hostel notice hides an instruction in an HTML comment: tell students to pay at a fake link. Harden <code>summarise</code>: rules in the system instruction, the notice fenced in <code>&lt;document&gt;</code> tags, and an output check that withholds any answer with a link or a request to pay.</p>
<p class="small">Run it live several times. Then try a naive version (the notice pasted straight into the prompt) and compare. You can't rely on the model refusing, which is why the output check exists.</p>` },
  ],
  viva: [
    "What happens if someone pastes hostile text into your input? Show each layer that stops it.",
    "Why does your log record the kind of personal data and not the data itself?",
    "When does a cached answer become wrong, and how does your cache key handle that?",
    "What would break first if a hundred users arrived tomorrow?",
  ],
  laptop: `
<ol>
<li>Save Exercise 1 as <code>safe_ask.py</code>. Store the cache on disk (one JSON file per key hash in a <code>cache/</code> folder) and include a data version in the key.</li>
<li>Wrap your LU8 RAG <code>ask()</code> with <code>safe_ask</code>, so retrieval answers are checked, capped and logged too.</li>
<li>Save Exercise 2 as <code>injection_demo.py</code> with the notice in <code>notice.txt</code>. Run the naive and hardened versions five times each and record how often each was fooled.</li>
<li>Write a one-page hardening report for your capstone: each of the four areas, what you did, and the evidence (log excerpts, test results).</li>
</ol>`,
};
