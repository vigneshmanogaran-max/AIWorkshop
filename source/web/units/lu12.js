// LU12: lesson, exercises, viva, laptop step.
UNITS.lu12 = {
  code: "LU12", title: "Then the framework: same agent, less code", stage: "Years 2–3", minutes: 90,
  goal: "Port your hand-built agent to LangChain, and say clearly what the framework did for you and what it hid.",
  playground: `from langchain.tools import tool

@tool
def get_attendance(student_id: str) -> dict:
    """Attendance percent for one student."""
    return {"pct": 68}

# What you typed by hand as a FunctionDeclaration in LU9, LangChain builds for you:
print(get_attendance.name)
print(get_attendance.description)
print(get_attendance.args)
`,
  learn: `
<p class="lede">You built tool calling, the agent loop and memory by hand. Now the framework: the same agent in a fraction of the code, as long as you know what it's doing underneath.</p>
<div class="tablewrap"><table>
  <thead><tr><th>Task</th><th>By hand (LU9–11)</th><th>With LangChain</th></tr></thead>
  <tbody>
    <tr><td>Describing tools</td><td>Write the JSON yourself</td><td>Built from <code>@tool</code> docstrings and type hints</td></tr>
    <tr><td>Switching models</td><td>Rewrite the API calls</td><td>Change one string</td></tr>
    <tr><td>The loop</td><td>Forty lines you wrote</td><td><code>create_agent(model, tools)</code></td></tr>
    <tr><td>Seeing what happens</td><td>Everything visible</td><td>Hidden unless you stream or trace</td></tr>
    <tr><td>When it breaks</td><td>You know where</td><td>You dig into the framework</td></tr>
  </tbody>
</table></div>
<h3>The four steps</h3>
<ol>
<li>Mark each function with <code>@tool</code>. Its name, type hints and docstring become the tool description.</li>
<li>Create a chat model: <code>ChatGoogleGenerativeAI(model=…)</code> or the generic <code>init_chat_model("provider:model")</code>.</li>
<li><code>create_agent(model, tools=[…])</code> builds the LU10 loop.</li>
<li><code>agent.invoke({"messages": […]}, {"recursion_limit": 12})</code>. The last message is the answer; <code>recursion_limit</code> is the step limit.</li>
</ol>
<p class="analogy"><b>Analogy.</b> You learnt to drive in a manual car. Now you get an automatic: less to do, but you still need to know what the gearbox is doing when it makes a strange noise.</p>
<p class="note"><b>Frameworks save time only when you know what they're doing.</b> Use <code>agent.stream(…, stream_mode="updates")</code> to see every step, the way your LU10 log did.</p>
<p class="small">This lab includes a workshop edition of LangChain 1.x with the same spelling as <code>pip install langchain langchain-google-genai</code> (verified against langchain 1.4 in the study notes). The laptop step runs the real thing.</p>`,
  exercises: [
    { id: "lu12-1", title: "Port the LU10 agent", minutes: 35, live: true,
      brief: `<p>Turn three plain functions into tools with <code>@tool</code>, docstrings and type hints. Build the agent with <code>create_agent</code>, run it with a step limit, and print the answer.</p>
<p class="small">Compare line counts with your LU10 file. What disappeared?</p>` },
    { id: "lu12-2", title: "Swap the model, see every step", minutes: 30, live: true,
      brief: `<p>Create the model with one string, <code>init_chat_model("google_genai:gemini-3.8-flash")</code>. Then stream the run and print one line per step: each tool the model wants, each tool result, and the final answer.</p>
<p>Finish with a short note: what LangChain did for you, and what it hid.</p>` },
  ],
  viva: [
    "What did LangChain build for you from your docstrings and type hints?",
    "Your LangChain agent gives a wrong answer. How do you see which step went wrong?",
    "What does recursion_limit do, and why is it roughly double your LU10 step limit?",
    "When would you choose to write the loop by hand instead?",
  ],
  laptop: `
<ol>
<li><pre><code>mkdir lu12-langchain && cd lu12-langchain
pip install langchain langchain-google-genai</code></pre> <code>langchain-google-genai</code> reads <code>GOOGLE_API_KEY</code>, then <code>GEMINI_API_KEY</code>, so your Chapter 0 key works.</li>
<li>Save the exercises as <code>lc_agent.py</code> and <code>lc_swap_trace.py</code> and run them.</li>
<li>Add <code>system_prompt="Answer in one sentence."</code> to <code>create_agent</code> and compare.</li>
<li>For an even louder view: <code>from langchain_core.globals import set_debug; set_debug(True)</code> at the top.</li>
<li>If <code>create_agent</code> won't import, you have LangChain 0.x: <code>pip install -U langchain langchain-google-genai</code>.</li>
</ol>`,
};
