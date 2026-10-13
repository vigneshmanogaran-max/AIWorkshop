// LU18: lesson, exercises, viva, laptop step.
UNITS.lu18 = {
  code: "LU18", title: "One capstone per stage", stage: "All years", minutes: 120,
  goal: "Plan, build, test and defend one complete, public project that uses your stage's skills end to end.",
  playground: `# The six-week milestone plan, as data you can check off.
plan = [("Brief: user, problem, success test", True),
        ("Core call works from the command line", True),
        ("UI or main flow working end to end", False),
        ("Test set and first measurement", False),
        ("Hardening, deployment, README", False),
        ("Polish, failure log, viva practice", False)]
for week, (milestone, done) in enumerate(plan, start=1):
    print(f"Week {week}: [{'x' if done else ' '}] {milestone}")
`,
  learn: `
<p class="lede">Each stage ends with one substantial project that uses that stage's skills end to end, is deployed or published, and is defended in a ten-minute viva.</p>
<div class="three">
  <div><b>Year 1 · AI Study Assistant</b><span>Notes in, a quiz out with structured output. A Streamlit page, deployed, with a README.</span></div>
  <div><b>Years 2–3 · Résumé Analyzer</b><span>RAG over job descriptions, plus a hand-built agent that suggests improvements and checks them with tools.</span></div>
  <div><b>Year 4 · Startup Assistant</b><span>MCP tools, a LangGraph flow with human approval, a crew only where justified, and the hardening report.</span></div>
</div>
<h3>Six weeks</h3>
<div class="tablewrap"><table>
  <thead><tr><th>Week</th><th>Milestone</th><th>Evidence</th></tr></thead>
  <tbody>
    <tr><td>1</td><td>Brief: user, problem, success test</td><td>Brief in README, first commit</td></tr>
    <tr><td>2</td><td>Core call works from the command line</td><td>Script and sample output</td></tr>
    <tr><td>3</td><td>Main flow working end to end</td><td>Demo recording or link</td></tr>
    <tr><td>4</td><td>Test set and first measurement</td><td>Test file and results</td></tr>
    <tr><td>5</td><td>Hardening, deployment, README</td><td>Public link, complete README</td></tr>
    <tr><td>6</td><td>Polish, failure log, viva practice</td><td>Tagged release, viva slot</td></tr>
  </tbody>
</table></div>
<h3>How it's marked</h3>
<p><b>Build (25):</b> works and is deployed (6) · uses the stage's skills correctly, with current APIs and a justified design (7) · testing and evidence (6) · README and code clarity (6).<br>
<b>Viva (10):</b> explains the code (4) · one design choice and why (3) · one failure and how it was fixed (3).</p>
<p class="note"><b>Narrow and done beats big and half-working.</b> Pick a real user: a classmate, a club, a local business. Coding agents are allowed and expected; what's assessed is understanding, judgement and evidence.</p>`,
  exercises: [
    { id: "lu18-1", title: "Year 1 capstone engine", minutes: 40, live: true,
      brief: `<p>Build the core of the AI Study Assistant: a <code>Quiz</code> schema that demands exactly four options and an answer index from 0 to 3, and <code>make_quiz()</code> that asks for JSON in that shape using only the notes.</p>
<p class="small">On your laptop, wrap it in a Streamlit page (LU6) and deploy it.</p>` },
    { id: "lu18-2", title: "The capstone README", minutes: 30, lang: "markdown", file: "README.md",
      brief: `<p>Fill in every section of the README template for your capstone, or for the Study Assistant if you haven't picked one yet. For an employer, this is the front door.</p>
<p class="small">The check looks for a real link, numbers in your testing section, and evidence that your fix worked.</p>` },
    { id: "lu18-3", title: "Is it simpler than it looks?", minutes: 10,
      brief: "<p>The viva will ask: why this design and not something simpler? Pick the simplest design that does the job.</p>",
      quiz: [
        { q: "Turn a paragraph of notes into five quiz questions.", options: ["One model call with structured output", "RAG over all notes ever written", "A three-agent crew", "A LangGraph workflow"], answer: 0, why: "One call with a schema does it. Anything more adds cost and failure points for nothing." },
        { q: "Answer students' questions from a 200-page handbook, with sources.", options: ["One model call with the whole handbook pasted in", "RAG with citations", "A crew of five agents", "Fine-tune a model"], answer: 1, why: "Retrieve the few relevant passages and cite them. Pasting everything is slow, costly and misses facts in the middle." },
        { q: "Draft an investor update that a founder must approve before it's sent.", options: ["A plain agent loop", "A LangGraph flow with a human-approval interrupt", "One model call", "A crew with a manager agent"], answer: 1, why: "The steps are known and the approval must be reliable and resumable: that's what a graph with interrupt is for." },
        { q: "Look up attendance, then fees, for whichever students the question is about.", options: ["A hand-built agent loop with two tools", "RAG", "A crew", "One call with no tools"], answer: 0, why: "The model must choose which lookups to make, in order. A loop with two tools is the simplest fit." },
      ] },
  ],
  viva: [
    "Walk me through what happens, step by step, when a user presses the main button.",
    "Show me one design choice you made and an alternative you rejected. Why?",
    "Tell me about something that failed. How did you find the cause, and how do you know your fix worked?",
    "What does the model see in its prompt? Show me the exact text.",
    "How do you know the answers are good? Show me your test cases.",
    "Which library versions did you use, and how did you check the API was current?",
  ],
  laptop: `
<ol>
<li>Create the repository from day one and commit at every milestone: <pre><code>study-assistant/
  app.py            # Streamlit page around make_quiz()
  quiz_maker.py     # Exercise 1
  tests/test_set.json
  requirements.txt
  README.md         # Exercise 2
  .gitignore        # LU6</code></pre></li>
<li>Write a test set before polishing: ten sets of notes, and what a correct quiz must contain.</li>
<li>Deploy (LU6), open the link in a private window, and put it in the README.</li>
<li>Keep a failure log as you go: what broke, how you found the cause, what you changed, and the before/after numbers. It's two of the ten viva marks.</li>
<li>Practise the viva with a classmate using the questions in <b>Viva prep</b>.</li>
</ol>`,
};
