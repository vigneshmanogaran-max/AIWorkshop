// LU10: lesson, exercises, viva, laptop step.
UNITS.lu10 = {
  code: "LU10", title: "An agent is just a loop", stage: "Years 2–3", minutes: 110,
  goal: "Write an agent loop by hand, with a step limit, a log and a human's OK before anything risky.",
  playground: `# The whole idea, without a model: a loop that stops.
steps = ["list_students", "get_attendance", "get_fees_due", "ANSWER"]
for step, action in enumerate(steps, start=1):
    if action == "ANSWER":
        print(f"step {step}: the model answers in text, so the loop ends")
        break
    print(f"step {step}: the model asks for {action}; our code runs it")
`,
  learn: `
<p class="lede">An agent gives a model a goal and some tools, then lets it choose the next step again and again until the goal is met. That's all. It's a loop around the tool calling you did in LU9.</p>
<pre class="sample"><code>messages = [goal]
while True:
    reply = llm(messages, tools)
    if reply.tool_call:
        result = run(reply.tool_call)
        messages += [reply, result]
    else:
        return reply.text</code></pre>
<p>The model sees everything that has happened so far on every turn, because the whole message list is resent. When it answers in text instead of asking for a tool, the loop ends.</p>
<p class="analogy"><b>Analogy.</b> A new operations intern with a phone and a list of extensions. "Find students with low attendance who also owe fees." The intern rings attendance, writes it down, rings accounts for each name, and only comes back when the list is complete. The intern picks the next call; you chose the goal, the phone list, and the calls that need your sign-off.</p>
<h3>Three safety habits</h3>
<dl class="facts">
  <dt>Step limit</dt><dd>A model can keep asking for tools without finishing. Loop at most N times, so it always stops.</dd>
  <dt>Log each step</dt><dd>Which tool, what inputs, what came back. When the answer is wrong, this log is your debugger.</dd>
  <dt>Ask a human</dt><dd>Reading is safe; sending, paying and deleting are not. Your code, not the model, pauses and asks.</dd>
</dl>
<p class="note"><b>More autonomy isn't better.</b> Every extra step costs money and adds a chance of error. Fewer, clearer tools usually win. A graduate who can write this loop by hand can debug any framework, because they know what it does underneath.</p>`,
  exercises: [
    { id: "lu10-1", title: "The loop, by hand", minutes: 45, live: true,
      brief: `<p>Write <code>run_agent</code>: call the model, run any tools it asks for, append its request and your results, and go round again until it answers in text. Stop at <code>max_steps</code>, and log every tool call.</p>
<p class="small">The check gives your loop a three-step task, a model that never stops asking, and a tool that fails.</p>` },
    { id: "lu10-2", title: "A human before risky actions", minutes: 30,
      brief: `<p>Sending a reminder is risky; reading attendance isn't. In <code>run_tool</code>, ask <code>approve()</code> before any risky tool. If the human says no, don't send, and tell the model the action was declined.</p>
<p class="small">Run it, then change <code>approve</code> to return <code>True</code> and run again.</p>` },
  ],
  viva: [
    "Write the agent loop on the board and explain every line.",
    "Why does an agent need a step limit? What happens without one?",
    "Your agent gave a wrong answer. How do you find out which step went wrong?",
    "Which of your tools need a human's approval, and who decides that: the model or your code?",
  ],
  laptop: `
<ol>
<li><pre><code>mkdir lu10-agent && cd lu10-agent</code></pre></li>
<li>Save Exercise 1 as <code>agent.py</code> and run it with a few goals of your own.</li>
<li>In Exercise 2, make <code>approve()</code> real: <pre><code>def approve(tool, args):
    return input(f"Approve {tool}({args})? y/n ").strip().lower() == "y"</code></pre></li>
<li>Give it a goal that needs four or more steps, and read the log afterwards. Which step would you remove with a better tool?</li>
</ol>`,
};
