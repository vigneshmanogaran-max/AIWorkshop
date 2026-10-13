// LU04: lesson, exercises, viva, laptop step.
UNITS.lu04 = {
    code: "LU4", title: "Talking to a model from your own code", stage: "Year 1", minutes: 100,
    goal: "Call Gemini from Python, keep a conversation going, and survive the errors real services throw.",
    playground: `from google import genai

client = genai.Client()  # reads GEMINI_API_KEY

reply = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Explain recursion simply")
print(reply.text)
`,
    learn: `
<p class="lede">Calling a model looks like calling a function. It is really a letter sent over the internet: it takes time, costs tokens, and can fail.</p>
<figure class="flow" aria-label="Request and response">
  <div class="node"><b>Your code</b><span>model, contents, config</span></div>
  <div class="arrow">request →</div>
  <div class="node accent"><b>Gemini API</b><span>turns text into tokens, runs the model</span></div>
  <div class="arrow">← response</div>
  <div class="node"><b>Your code</b><span>reply.text, reply.usage_metadata</span></div>
</figure>
<h3>Three facts that shape everything</h3>
<dl class="facts">
  <dt>Request in, text out</dt><dd>The model can't see your laptop, files or database. It only sees what your code puts in the request.</dd>
  <dt>Stateless</dt><dd>The server remembers nothing between calls. A chat that "remembers" is your code resending the whole history every time.</dd>
  <dt>Every call costs tokens and time</dt><dd>A token is roughly three-quarters of an English word. Because history is resent, each turn of a long chat costs more than the last.</dd>
</dl>
<p class="analogy"><b>Analogy.</b> You're writing to an expert by courier, and the expert keeps no files. Every envelope must carry the whole story so far. Longer envelopes cost more postage. Sometimes the courier is late or the office is closed.</p>
<h3>When things go wrong</h3>
<div class="tablewrap"><table>
  <thead><tr><th>You get</th><th>It means</th><th>What your code should do</th></tr></thead>
  <tbody>
    <tr><td><code>400</code>, <code>403</code></td><td>Bad request or wrong key</td><td>Stop. Retrying won't help.</td></tr>
    <tr><td><code>404</code></td><td>Model name retired or mistyped</td><td>Fix the <code>MODEL</code> line.</td></tr>
    <tr><td><code>429</code></td><td>Too many requests (free-tier limit)</td><td>Wait, then retry. Wait longer each time.</td></tr>
    <tr><td><code>500</code>–<code>504</code></td><td>Trouble on Google's side</td><td>Wait, then retry.</td></tr>
    <tr><td>No response</td><td>Network down or timed out</td><td>Tell the user plainly. No traceback.</td></tr>
  </tbody>
</table></div>
<p class="note"><b>Your key stays out of your code.</b> In this lab you enter it once in Settings, and it reaches your program as the <code>GEMINI_API_KEY</code> environment variable, which is how it works on a laptop too. Bots scan GitHub for keys within minutes of a push.</p>
<p class="try">Press <b>Run</b> on the playground to make your first call, then start Exercise 1.</p>`,
    exercises: [
      { id: "lu04-1", title: "Your first call", minutes: 15, live: true,
        brief: `<p>Send one question to Gemini and print three things: the answer, and the tokens that went in and came out.</p>
<ol><li>Call <code>client.models.generate_content</code> with <code>model=MODEL</code> and the recursion question.</li>
<li>Print <code>reply.text</code>.</li><li>Print the three counts from <code>reply.usage_metadata</code>.</li></ol>
<p class="small">Run it at least once with your own key: the check asks for one successful live call.</p>` },
      { id: "lu04-2", title: "A chat that remembers", minutes: 25,
        brief: `<p>Make <code>ask()</code> keep a <code>history</code> list and send all of it with every question. The second question, "How long should that take me?", only makes sense if the model sees the first.</p>
<p class="small">The check replaces the model with scripted replies and reads the requests your code sends, so you can pass it without spending any quota.</p>` },
      { id: "lu04-3", title: "A careful call", minutes: 30,
        brief: `<p>Finish <code>ask_safely()</code> so it never shows a traceback:</p>
<ul><li>Retry 429 and 5xx errors, waiting 2, 4, 8 seconds plus a little randomness (jitter).</li>
<li>Give up at once on other errors such as 403, with a friendly message that includes the code.</li>
<li>Catch a dead network and say so plainly.</li></ul>
<p class="small">The check simulates a busy server, a wrong key and a dropped network, and times your waits.</p>` },
    ],
    viva: [
      "Your chat app remembers the user's name. Where is that memory kept, and what does it cost as the chat grows?",
      "A call fails with 403. Should your code retry? Why or why not?",
      "Why must the API key never be in your code, even in a private repository?",
      "Your program printed a total token count larger than in plus out. What explains the difference?",
    ],
    laptop: `
<p>Everything you wrote here runs unchanged on your laptop with the real SDK.</p>
<ol>
<li>Finish <b>Chapter 0</b> of the study notes: Python 3.11+, a virtual environment, and <code>GEMINI_API_KEY</code> set as an environment variable.</li>
<li>In your project folder: <pre><code>mkdir lu04-first-api-call && cd lu04-first-api-call
pip install google-genai</code></pre></li>
<li>Copy each exercise into a file (<code>first_call.py</code>, <code>chat.py</code>, <code>robust_call.py</code>) and run it with <code>python chat.py</code>.</li>
<li>Switch off Wi-Fi and run <code>robust_call.py</code>. You should see one clear sentence, not a traceback.</li>
<li>Commit, then check the key never entered your history: <pre><code>git log -p | grep AIza</code></pre> It should print nothing.</li>
</ol>`,
  };
