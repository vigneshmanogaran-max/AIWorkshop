// LU15: lesson, exercises, viva, laptop step.
UNITS.lu15 = {
  code: "LU15", title: "LangGraph: a workflow you can steer", stage: "Year 4", minutes: 110,
  goal: "Build a workflow as a graph with loops, branches and a human approval that pauses and resumes.",
  playground: `from typing import TypedDict
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    count: int

def add_one(state: State) -> dict:
    print("node add_one sees", state)
    return {"count": state["count"] + 1}

g = StateGraph(State)
g.add_node("add_one", add_one)
g.add_edge(START, "add_one")
g.add_conditional_edges("add_one", lambda s: "again" if s["count"] < 3 else "stop",
                        {"again": "add_one", "stop": END})
app = g.compile()
print(app.invoke({"count": 0}))
print(app.get_graph().draw_mermaid())
`,
  learn: `
<p class="lede">LangGraph turns a workflow into a graph. Steps are <b>nodes</b>; rules for what comes next are <b>edges</b>; a shared <b>state</b> flows through. You get loops, branches, pauses for a human, and resuming after a crash.</p>
<figure class="flow" aria-label="The reply workflow">
  <div class="node"><b>Draft reply</b><span>writes into state.draft</span></div>
  <div class="arrow">→</div>
  <div class="node"><b>Check quality</b><span>writes state.notes</span></div>
  <div class="arrow">→</div>
  <div class="node accent"><b>Human approves</b><span>interrupt(): the graph stops and saves</span></div>
  <div class="arrow">→</div>
  <div class="node"><b>Send</b></div>
</figure>
<p class="small">Fails the check? A conditional edge loops back to Draft, carrying the reviewer's notes.</p>
<h3>The building blocks</h3>
<dl class="facts">
  <dt>State</dt><dd>A <code>TypedDict</code>: the shared notebook. Each node returns only the keys it changes.</dd>
  <dt>Edges</dt><dd><code>add_edge("draft", "check")</code>: after draft, always check. <code>START</code> and <code>END</code> are the entry and exit.</dd>
  <dt>Conditional edges</dt><dd><code>add_conditional_edges("check", route, {...})</code>: a small function looks at the state and picks the next node.</dd>
  <dt>interrupt</dt><dd>Inside a node, stops the run and hands a value to whoever drives the program. <code>Command(resume=answer)</code> carries on from exactly there.</dd>
  <dt>Checkpointer</dt><dd>Saves the state after every step, per <code>thread_id</code>. Needed for pausing. <code>InMemorySaver</code> for learning, a database in production.</dd>
</dl>
<p class="analogy"><b>Analogy.</b> A file moving through a government office: clerk, section officer, back to the clerk with remarks, then the signing authority. The file (state) carries every remark; the routing rules decide the next desk; it can wait on the signing desk for days without being lost.</p>
<p class="note"><b>When to use it:</b> the steps are known and must be reliable. When the path is open-ended, a plain agent loop (LU10) is simpler. An interrupt doesn't wait on screen: it stops and saves, so a web app can resume hours later.</p>
<p class="small">This lab includes a workshop edition of LangGraph 1.x with the same spelling as <code>pip install langgraph</code> (verified against langgraph 1.2 in the study notes).</p>`,
  exercises: [
    { id: "lu15-1", title: "Draft, check, loop back", minutes: 45, live: true,
      brief: `<p>Write <code>route()</code> and wire the graph: draft → check, then loop back to draft with the reviewer's notes until the reviewer says OK, or three drafts have been made.</p>
<p class="small">The check gives your graph a reviewer who is happy on the second try, and one who is never happy.</p>` },
    { id: "lu15-2", title: "Pause for a human", minutes: 40,
      brief: `<p>Make <code>approve</code> pause with <code>interrupt()</code>, compile with a checkpointer, and drive the run: show each draft, take the next human answer, and resume with <code>Command(resume=…)</code>. A "no" goes back to the drafter with the human's notes; only an approved draft is sent.</p>` },
  ],
  viva: [
    "Draw your graph: nodes, edges and the conditional edge. What's in the state?",
    "What stops your draft-check loop from running forever?",
    "What does interrupt() actually do, and why does it need a checkpointer and a thread_id?",
    "When would you use a plain agent loop instead of LangGraph?",
  ],
  laptop: `
<ol>
<li><pre><code>mkdir lu15-langgraph && cd lu15-langgraph
pip install langgraph langchain-google-genai</code></pre></li>
<li>Save the exercises as <code>reply_graph.py</code> and <code>approval_graph.py</code>. In the second, replace <code>ANSWERS</code> with <code>input("Approve? (yes, or your notes) ")</code>.</li>
<li>Print <code>app.get_graph().draw_mermaid()</code> and paste it into a Mermaid viewer to see your graph.</li>
<li>Swap <code>InMemorySaver</code> for the SQLite checkpointer (<code>pip install langgraph-checkpoint-sqlite</code>). Stop the program at the approval prompt, start it again with the same thread_id, and resume.</li>
</ol>`,
};
