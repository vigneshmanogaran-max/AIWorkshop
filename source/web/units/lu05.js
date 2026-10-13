// LU05: lesson, exercises, viva, laptop step.
UNITS.lu05 = {
    code: "LU5", title: "A prompt is a specification", stage: "Year 1", minutes: 100,
    goal: "Write prompts as specifications, and get answers your code can use directly.",
    playground: `from google import genai
from google.genai import types

client = genai.Client()
reply = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Score this résumé for a data role: Priya S. Python, SQL, Excel.",
    config=types.GenerateContentConfig(
        system_instruction="You are a placement mentor. Reply in one line.",
        temperature=0.2),
)
print(reply.text)
`,
    learn: `
<p class="lede">A prompt inside a product runs thousands of times. A vague one gives answers someone has to clean by hand. A specification gives answers your code can check and store.</p>
<div class="tablewrap"><table class="six">
  <thead><tr><th>Part</th><th>Purpose</th><th>Example</th></tr></thead>
  <tbody>
    <tr><td>Role</td><td>Expertise and tone</td><td>"You are a placement mentor."</td></tr>
    <tr><td>Task</td><td>The one job</td><td>"Score this résumé for a data role, 1 to 10."</td></tr>
    <tr><td>Context</td><td>Facts to work from</td><td>The résumé and the job description</td></tr>
    <tr><td>Constraints</td><td>Limits and rules</td><td>"Under 100 words. Don't invent skills."</td></tr>
    <tr><td>Example</td><td>One model answer</td><td>One résumé already scored</td></tr>
    <tr><td>Output format</td><td>The exact shape</td><td>JSON: name, skills, score</td></tr>
  </tbody>
</table></div>
<h3>Where each part goes</h3>
<figure class="flow" aria-label="Prompt layout">
  <div class="node"><b>System instruction</b><span>role · task · constraints · example. Same for every call.</span></div>
  <div class="arrow">+</div>
  <div class="node"><b>Message</b><span>context: this résumé, this job. Changes every call.</span></div>
  <div class="arrow">+</div>
  <div class="node accent"><b>Schema</b><span>output format, enforced by the API</span></div>
</figure>
<p>Ask for JSON in words and it usually works, but sometimes the reply arrives wrapped in a code fence or after a chatty sentence. Pass a <b>schema</b> and the API returns JSON in exactly that shape, which the SDK turns into a Python object at <code>reply.parsed</code>.</p>
<pre class="sample"><code>{"name": "Priya S", "skills": ["Python", "SQL"], "score": 7}</code></pre>
<p class="note"><b>Shape is not truth.</b> A schema guarantees a whole number from 1 to 10. It doesn't guarantee the number is a good judgement, or that the skills are really on the résumé. You still check the content (Exercise 3), and you evaluate quality systematically on TinkerLLM.</p>
<p class="analogy"><b>Analogy.</b> Briefing a new audit assistant. "Have a look at these accounts" gets you something. "You're the audit senior; check March vouchers against the ledger; nothing above five lakh without me; here's last year's working paper; give me voucher number, amount, issue" gets you something you can file.</p>`,
    exercises: [
      { id: "lu05-1", title: "Write the specification", minutes: 25,
        brief: `<p>Rewrite <code>SYSTEM_PROMPT</code> so it contains the four stable parts: role, task with its 1–10 scale, constraints (no invented skills, a word limit) and one example answer in JSON. Then pass it as a system instruction with a low temperature.</p>
<p class="small">Keep Arjun's résumé out of the system instruction. It is this call's context, so it belongs in the message.</p>` },
      { id: "lu05-2", title: "Structured output", minutes: 30,
        brief: `<p>Turn the output format into a contract:</p>
<ol><li>Finish the <code>ResumeScore</code> class. Use <code>Field(ge=1, le=10)</code> so a score of 0 or 11 is rejected.</li>
<li>Pass it as <code>response_schema</code>, with <code>response_mime_type="application/json"</code>.</li>
<li>When <code>reply.parsed</code> is <code>None</code>, print the raw text and move on instead of crashing.</li></ol>
<p class="small">The check feeds your program one reply that breaks the contract (a score of 11).</p>` },
      { id: "lu05-3", title: "Catch invented skills", minutes: 25, live: true,
        brief: `<p>Write <code>invented_skills(skills, resume)</code>: return every skill the model listed that doesn't appear in the résumé text. Then run the batch live and see how often a loose prompt at temperature 0.7 breaks the "never invent" rule.</p>
<p class="small">Discuss: what would you change first, the prompt, the temperature or the schema?</p>` },
    ],
    viva: [
      "Point to the six parts of your prompt. Which part would you change first if scores jump around between runs?",
      "What does response_schema guarantee, and what does it not guarantee?",
      "Why put the stable parts in the system instruction and the résumé in the message?",
      "How would you measure how often the model breaks the 'never invent' rule?",
    ],
    laptop: `
<ol>
<li><pre><code>mkdir -p lu05-prompts/prompts && cd lu05-prompts
pip install google-genai pydantic</code></pre></li>
<li>Move your system prompt into <code>prompts/resume_scorer_v1.txt</code> and load it with <code>Path("prompts/resume_scorer_v1.txt").read_text("utf-8")</code>. This is the start of a <b>prompt library</b>: one file per prompt, versioned in git.</li>
<li>When you improve it, save <code>resume_scorer_v2.txt</code> and keep v1, so you can compare results on the same résumés.</li>
<li>Commit both versions. A change to a prompt is a change to the product, so it gets reviewed like code.</li>
</ol>`,
  };
