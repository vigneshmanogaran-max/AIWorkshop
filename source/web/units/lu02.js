// LU02: lesson, exercises, viva, laptop step.
UNITS.lu02 = {
  code: "LU2", title: "Coding with an AI agent is a loop", stage: "Year 1", minutes: 120,
  goal: "Work with a coding agent the way employers expect: specify precisely, verify everything, and catch the agent's mistakes.",
  playground: `# Verify: a test is code that checks other code.
def is_valid_roll(roll):
    """Kalvium-style roll numbers: 2 letters then 6 digits, e.g. CS240117."""
    return len(roll) == 8 and roll[:2].isalpha() and roll[2:].isdigit()

checks = [("CS240117", True), ("cs240117", True), ("CS24011", False), ("CS2401177", False)]
for roll, want in checks:
    got = is_valid_roll(roll)
    print("PASS" if got == want else "FAIL", roll, got)
`,
  learn: `
<p class="lede">A coding agent reads your project, plans a change, edits code across several files and runs commands. You stay in charge by working in a loop. The skill employers test is specifying and reviewing, not typing.</p>
<figure class="flow" aria-label="The agent loop">
  <div class="node"><b>1 Specify</b><span>what to build, the limits, what "done" means</span></div>
  <div class="arrow">→</div>
  <div class="node"><b>2 Generate</b><span>the agent plans, then writes code</span></div>
  <div class="arrow">→</div>
  <div class="node accent"><b>3 Verify</b><span>run it, run the tests, read every changed line</span></div>
  <div class="arrow">→</div>
  <div class="node"><b>4 Refine</b><span>paste the exact error back; ask for a fix and a test</span></div>
</figure>
<p class="analogy"><b>Analogy.</b> A site engineer managing a contractor. She doesn't lay bricks. She hands over a drawing with measurements, lets the crew build, walks the site with a tape measure, and sends back a list of corrections. She's judged by the drawing and the inspection.</p>
<h3>A good spec</h3>
<pre class="sample"><code>INPUT:     a CSV with columns date, campus, mentor, status
OUTPUT:    one row per campus with counts of present / absent / leave
RULES:     status is case-insensitive; unknown status → error naming the line
LIMITS:    standard library only; one file; put counting in summarise(rows)
DONE WHEN: python attendance_summary.py attendance.csv prints the table</code></pre>
<p>Precise beats long. "Done when" must be something a machine can check.</p>
<h3>Why tests come before features</h3>
<p>Agents sometimes write tests that test the wrong thing, or quietly weaken a test to make it pass. Your own tests, written from the spec, are how you catch an agent that "tidied up" working code into broken code.</p>
<p class="note"><b>If you can't explain a line, you haven't verified it.</b> In every viva you'll be asked to explain code you accepted, and to find a bug an agent introduced.</p>
<p class="small">Tools: Claude Code, Cursor, GitHub Copilot, Gemini CLI. They share the loop and differ in cost and free limits. Learn the loop; the tool will change. You'll use a real agent in <b>On your laptop</b>.</p>`,
  exercises: [
    { id: "lu02-1", title: "Tests that catch an agent", minutes: 35,
      brief: `<p>An agent wrote <code>summarise()</code> from a five-rule spec. Write one test per rule. Press <b>Run</b> to see your tests pass.</p>
<p>Then press <b>Check</b>. It plants four different bugs, the kind an agent introduces when asked to "tidy up", and your tests must fail for every one, while still passing on the correct code.</p>
<p class="small">This is called mutation testing: a test suite is only as good as the bugs it catches.</p>` },
    { id: "lu02-2", title: "Run the loop by hand", minutes: 40, live: true,
      brief: `<p>Run the whole loop for one function, <code>grade(marks)</code>:</p>
<ol><li><b>Specify:</b> complete the spec with INPUT, OUTPUT, RULES and DONE WHEN.</li>
<li><b>Generate:</b> already written: the model writes the code.</li>
<li><b>Verify:</b> already written: your tests run against it.</li>
<li><b>Refine:</b> send the exact failures back and ask for a fix. Give up after three rounds.</li></ol>
<p class="small">The check gives your loop a model that gets the 90-mark boundary wrong first time. Watch whether your refinement fixes it.</p>` },
    { id: "lu02-3", title: "Review like an engineer", minutes: 15,
      brief: "<p>Short scenarios from real agent sessions.</p>",
      quiz: [
        { q: "The agent changed <code>status = row[\"status\"].strip().lower()</code> to <code>status = row[\"status\"].strip()</code> while \"tidying up\". What breaks?", options: ["Nothing, it's equivalent", "\"Present\" with a capital P is now rejected as an unknown status", "Campus names stop being trimmed", "Empty files crash"], answer: 1, why: "Without .lower(), \"Present\" no longer matches \"present\". A test with mixed-case input catches it at once." },
        { q: "The agent says \"all tests pass\". What do you check first?", options: ["Nothing; trust it", "That it didn't weaken or delete a test, by reading the diff of the test file", "That the code is shorter", "That it used the latest library"], answer: 1, why: "Agents sometimes make tests pass by changing the tests. Read the test diff before believing the result." },
        { q: "Which spec line is the best \"done when\"?", options: ["Make it work well", "It should handle errors properly", "python attendance_summary.py nofile.csv prints one line starting with Error:", "Write clean, professional code"], answer: 2, why: "Only the third can be checked by running a command. The others are wishes." },
        { q: "Before starting an agent session you should…", options: ["Delete your tests so they don't confuse it", "Commit with git, so any bad change can be undone", "Turn off your linter", "Give it access to your whole home folder"], answer: 1, why: "A checkpoint commit makes every agent change reversible: git diff shows it, git checkout undoes it." },
        { q: "In the viva, a student says \"the AI wrote that line\" when asked to explain it. This shows…", options: ["Good use of tools", "They accepted code without verifying it", "The agent was wrong", "The spec was too long"], answer: 1, why: "Using AI is allowed; not understanding the result isn't. Verification includes being able to explain every accepted line." },
      ] },
  ],
  viva: [
    "Walk through Specify, Generate, Verify, Refine for a change you made with an agent.",
    "Explain three lines of code an agent wrote for you, and why you accepted them.",
    "Your tests all pass. How do you know they would catch a real bug?",
    "What makes a \"done when\" line good?",
  ],
  laptop: `
<p>Now the real thing, with a coding agent on your own project.</p>
<ol>
<li>Install Node.js 20+, then Gemini CLI (free daily allowance with a Google account): <pre><code>npm install -g @google/gemini-cli
mkdir lu02-coding-agent && cd lu02-coding-agent
pip install pytest
git init && git add -A && git commit --allow-empty -m "checkpoint before agent"
gemini</code></pre> Claude Code works the same way, and needs a paid Claude plan.</li>
<li>Paste the attendance-summary spec from the study notes (LU2, Example 1). Ask for the plan first, then the code.</li>
<li>Verify: run the done-when commands, then read every line with <code>git diff</code>.</li>
<li>Ask for pytest tests. Plant the <code>.lower()</code> bug yourself and watch a test fail: <pre><code>pytest -q</code></pre></li>
<li>Commit only after the review checklist: does exactly what the spec says, nothing extra; edge cases handled; no secrets or hard-coded paths.</li>
</ol>`,
};
