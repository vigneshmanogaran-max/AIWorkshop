// LU09: lesson, exercises, viva, laptop step.
UNITS.lu09 = {
  code: "LU9", title: "The model asks; your code acts", stage: "Years 2–3", minutes: 100,
  goal: "Give a model a menu of tools, run what it asks for through your own checks, and hand back the results.",
  playground: `from google import genai
from google.genai import types

client = genai.Client()
weather = types.FunctionDeclaration(
    name="get_weather", description="Current weather in a city.",
    parameters_json_schema={"type": "object", "required": ["city"],
                            "properties": {"city": {"type": "string"}}})
reply = client.models.generate_content(
    model="gemini-3.8-flash", contents="Should I carry an umbrella in Chennai today?",
    config=types.GenerateContentConfig(tools=[types.Tool(function_declarations=[weather])]))

# Not an answer: a request. Nothing has run.
print(reply.function_calls)
`,
  learn: `
<p class="lede">In tool calling you give the model a menu of functions it may ask for. When it wants one, it sends back a structured request. Your code decides whether to run it, runs it, and returns the result so the model can write the answer.</p>
<ol class="seq">
  <li>Your app sends the question plus a <b>menu of tools</b>: name, purpose, inputs. Only the description is sent, never your code.</li>
  <li>The model replies with a <b>request</b>, such as <code>get_fees_due(student_id="KAL101")</code>. It's just data.</li>
  <li>Your code <b>checks it, runs the real function</b> and sends the result back with the conversation so far.</li>
  <li>The model writes the <b>final answer</b> from that result.</li>
</ol>
<p class="analogy"><b>Analogy.</b> A campus manager phones the accounts office: "How much does KAL101 owe?" The manager can't open the accounts system. The clerk checks who's asking, looks it up, writes it in the register and reads out the figure. The model is the manager; your code is the clerk.</p>
<p class="note"><b>The model never runs anything.</b> It can only ask. That's why every action can be <b>checked</b> (is this id valid? is this user allowed?), <b>limited</b> (refuse anything not on the menu) and <b>logged</b> (who asked for what, when). Most real failures of AI tools happen at this boundary.</p>
<h3>Things that go wrong</h3>
<ul>
<li>The model invents a student id, or asks for a tool that doesn't exist. Validate everything.</li>
<li>A vague tool description gives poor calls. The model reads it to decide when and how to call.</li>
<li>Newer Gemini models attach hidden "thought signatures" to their requests. Always send the model's own turn back unchanged.</li>
</ul>
<p class="small">One request and one answer is a round trip, not an agent. An agent is a loop of many (LU10). Google's SDK can run Python functions for you automatically; here every call comes back to your code so you see each step.</p>`,
  exercises: [
    { id: "lu09-1", title: "One tool, one round trip", minutes: 35, live: true,
      brief: `<p>Describe <code>get_fees_due</code> to the model, then complete the round trip: run the function the model asked for, send the result back with the model's own request, and print the final answer.</p>` },
    { id: "lu09-2", title: "A gatekeeper and a log", minutes: 40,
      brief: `<p>Every request passes through <code>handle_call</code>. Refuse tools that aren't on the menu and ids that don't exist or don't look like <code>KAL</code> + three digits, returning an error the model can read. Log every request, allowed or not.</p>
<p class="small">The check asks for <code>delete_student</code>, an invented id and an injection attempt. None of them may reach a real function.</p>` },
  ],
  viva: [
    "Who runs the function: the model or your code? Walk through one round trip.",
    "Why must the model's own request be sent back before your result?",
    "The model asks for a tool that isn't on the menu. What does your code do, and why not crash?",
    "What would you log for a tool call, and who would read that log?",
  ],
  laptop: `
<ol>
<li><pre><code>mkdir lu09-tools && cd lu09-tools
pip install google-genai</code></pre></li>
<li>Save the exercises as <code>one_tool.py</code> and <code>gatekeeper.py</code> and run them.</li>
<li>Write the log to a file instead of a list: one JSON line per request (<code>json.dumps(entry)</code> appended to <code>tool_log.jsonl</code>).</li>
<li>Ask the model for a student that doesn't exist and read the log: the refusal should be there, with the time.</li>
</ol>`,
};
