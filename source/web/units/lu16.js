// LU16: lesson, exercises, viva, laptop step.
UNITS.lu16 = {
  code: "LU16", title: "Multi-agent teams: when more agents help", stage: "Year 4", minutes: 100,
  goal: "Build a CrewAI team, measure it against one agent, and justify which one you'd ship.",
  playground: `from crewai import LLM, Agent, Crew, Task

llm = LLM(model="gemini/gemini-3.8-flash", temperature=0.3)
critic = Agent(role="Friendly code reviewer", goal="Give one specific improvement",
               backstory="You review first-year Python kindly and precisely.", llm=llm)
task = Task(description="Review: for i in range(len(names)): print(names[i])",
            expected_output="One sentence with one improvement", agent=critic)
result = Crew(agents=[critic], tasks=[task]).kickoff()
print(result.raw)
print(result.token_usage)
`,
  learn: `
<p class="lede">A multi-agent system splits one job across several model-driven workers, each with its own role, instructions and tools. In CrewAI you describe the team and its tasks, and the framework passes the work along.</p>
<dl class="facts">
  <dt>Agent</dt><dd>A worker: <code>role</code>, <code>goal</code>, <code>backstory</code> (a short persona that shapes care and tone), <code>llm</code>, and optionally tools.</dd>
  <dt>Task</dt><dd>A piece of work: <code>description</code>, <code>expected_output</code>, the <code>agent</code> responsible, and <code>context=[…]</code>, the earlier tasks it reads.</dd>
  <dt>Crew</dt><dd>Agents plus tasks plus a process. <code>Process.sequential</code> runs tasks in order, each passing its output on.</dd>
  <dt>kickoff()</dt><dd>Runs everything and returns the final text (<code>.raw</code>) and token usage.</dd>
</dl>
<p><b>LangGraph:</b> you design the flow. <b>CrewAI:</b> you design the team, and they find the flow.</p>
<div class="tablewrap"><table>
  <thead><tr><th>Helps when…</th><th>Hurts when…</th></tr></thead>
  <tbody>
    <tr><td>The task splits into distinct specialities</td><td>One agent with good tools would do</td></tr>
    <tr><td>Each role needs different tools or instructions</td><td>Cost and delay multiply with each agent</td></tr>
    <tr><td>Parts can run in parallel</td><td>Errors are passed along and amplified</td></tr>
  </tbody>
</table></div>
<p class="analogy"><b>Analogy.</b> A placement report for the dean: one person collects campus numbers, an analyst checks them, a writer drafts the note. That works for a big report. For three paragraphs, splitting it three ways adds meetings, hand-offs and chances for a wrong number to be copied forward.</p>
<p class="note"><b>Most student projects need one agent.</b> "I tried one agent; it was as good and three times cheaper, so I shipped one" shows better judgement than five agents because it looked impressive. Every crew in your capstone needs a measured single-agent baseline.</p>
<p class="small">This lab includes a workshop edition of CrewAI (sequential process only) with the same spelling as <code>pip install "crewai[google-genai]"</code>.</p>`,
  exercises: [
    { id: "lu16-1", title: "A three-agent crew", minutes: 40, live: true,
      brief: `<p>Finish the crew: a scoring task for the analyst that reads the researcher's facts, a memo task for the writer that reads the scores, and a sequential <code>Crew</code>. Print the memo and the token usage.</p>
<p class="small">Look for the error amplification risk: if the researcher misreads the Robotics cost, does the writer repeat it?</p>` },
    { id: "lu16-2", title: "Do you need a crew?", minutes: 35, live: true,
      brief: `<p>Do the same job with one agent and one task. Print calls and tokens for both approaches side by side, then write your decision: crew or single agent, and why.</p>
<p class="small">Run it live a few times: outputs vary. Judge quality as well as cost.</p>` },
  ],
  viva: [
    "Why does your project need more than one agent? Show the single-agent baseline.",
    "How does the analyst see the researcher's work? What happens if the researcher is wrong?",
    "LangGraph or CrewAI: which for a fixed, reliable process, and why?",
    "Three agents made how many model calls? What would that cost for 1,000 runs?",
  ],
  laptop: `
<ol>
<li>CrewAI pulls in many packages, so give it its own environment: <pre><code>mkdir lu16-crewai && cd lu16-crewai
python -m venv .venv-crew && source .venv-crew/bin/activate
pip install "crewai[google-genai]"</code></pre></li>
<li>Save the exercises as <code>club_crew.py</code> and <code>club_single.py</code>. Add <code>verbose=True</code> to the Crew to watch each agent work.</li>
<li>Run each three times and fill in a table: time, total tokens, and whether the memo got the budget right.</li>
<li>Try <code>Process.hierarchical</code> (read the CrewAI docs for <code>manager_llm</code>) and write three sentences on when a manager agent is worth it.</li>
</ol>`,
};
