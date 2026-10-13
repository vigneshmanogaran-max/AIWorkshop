// LU11: lesson, exercises, viva, laptop step.
UNITS.lu11 = {
  code: "LU11", title: "Three kinds of remembering", stage: "Years 2–3", minutes: 100,
  goal: "Keep short-term memory affordable, long-term facts persistent, and task state reliable after a crash.",
  playground: `import json, os

# State lives in YOUR code, saved to disk. Run this twice.
state = json.load(open("demo_state.json")) if os.path.exists("demo_state.json") else {"step": 0}
state["step"] += 1
json.dump(state, open("demo_state.json", "w"))
print("This task is now at step", state["step"])
`,
  learn: `
<p class="lede">The model remembers nothing between calls. "Memory" in an AI app is whatever your code chooses to send on each call, and there are three different kinds.</p>
<div class="three">
  <div><b>Short-term · the desk</b><span>The conversation so far, resent with each call. Long chats get summarised to fit the context window.</span></div>
  <div><b>Long-term · the filing cabinet</b><span>Facts saved to a file or database, such as a student's goals, and loaded into the system instruction.</span></div>
  <div><b>State · the to-do list</b><span>Where a task stands: step 3 of 5, waiting for approval. Kept and saved by your code, not the model.</span></div>
</div>
<h3>How it fits together</h3>
<ol>
<li>At start-up, load long-term facts and saved state from disk.</li>
<li>Build the system instruction from those facts.</li>
<li>On each turn, send the summary plus recent messages.</li>
<li>When history grows too long, ask the model to summarise the oldest part.</li>
<li>After each real step of a task, update and save the state.</li>
</ol>
<p class="analogy"><b>Analogy.</b> A campus manager has today's papers on the desk, each mentor's records in the filing cabinet, and a to-do list showing which tasks are half done. Nobody confuses the three. AI apps shouldn't either.</p>
<p class="note"><b>Never let the model track progress.</b> It can describe progress, but the reliable record must be in code. You never want a model guessing whether a reminder or a payment already went out.</p>
<p class="small">"Just send the whole history forever" gets slower and more expensive with every turn, and eventually doesn't fit.</p>`,
  exercises: [
    { id: "lu11-1", title: "A chat that summarises itself", minutes: 40, live: true,
      brief: `<p>When the history passes <code>MAX_MESSAGES</code>, fold the oldest turns into a short summary (one model call), keep only the recent messages, and send the summary in the system instruction.</p>
<p class="small">Run it live: on the last question the mentor should still know your name and interest, from the summary, while each call resends only a few messages.</p>` },
    { id: "lu11-2", title: "Facts and resumable state", minutes: 35,
      brief: `<p>Two kinds of persistence, both plain Python with JSON files:</p>
<ol><li><code>remember</code> / <code>load_facts</code>: facts that survive a restart, without duplicates.</li>
<li><code>send_reminders</code>: save progress after every send, so a crash halfway never sends anyone a second reminder.</li></ol>
<p class="small">The check crashes your sender on the third student, restarts it, and counts who got what.</p>` },
  ],
  viva: [
    "Name the three kinds of memory in your app and where each one lives.",
    "Why summarise instead of resending the whole history? What can a summary lose?",
    "Your reminder job crashed halfway. How does your code know where to resume?",
    "Does the model learn from your chats? Explain what actually happens.",
  ],
  laptop: `
<ol>
<li>Save both exercises in <code>lu11-memory/</code> and run Exercise 2 twice: <code>facts.json</code> appears next to your script.</li>
<li>Add a <code>remember</code> tool to your LU10 agent, so the model can ask to save a lasting fact, and load facts into the system instruction at start-up.</li>
<li>Kill the reminder script part-way with Ctrl+C, run it again, and confirm from <code>reminder_state.json</code> that nobody was sent twice.</li>
</ol>`,
};
