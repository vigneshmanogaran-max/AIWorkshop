// LU08: lesson, exercises, viva, laptop step.
UNITS.lu08 = {
  code: "LU8", title: "RAG: an open-book exam for the model", stage: "Years 2–3", minutes: 130,
  goal: "Build a chatbot that answers from your own documents, cites them, says \"I don't know\", and is tested after every change.",
  playground: `# Retrieval without a model: which passage would you hand the examiner?
handbook = {
    "fees-2": "A late payment fine of Rs 500 is added for each week after the due date.",
    "library-1": "The library is open from 8 am to 10 pm on weekdays.",
}
question = "How much is the late fine?"
words = set(question.lower().strip("?").split())
for cid, text in handbook.items():
    shared = words & set(text.lower().replace(".", "").split())
    print(cid, "shares", sorted(shared))
`,
  learn: `
<p class="lede">Retrieval-augmented generation (RAG) finds the passages from your documents that best match a question, pastes them into the prompt, and makes the model answer from them with citations.</p>
<figure class="flow" aria-label="Prepare once">
  <div class="node"><b>Prepare once</b><span>documents → chunk → embed → store</span></div>
  <div class="arrow">then, every question:</div>
  <div class="node accent"><b>Retrieve</b><span>embed the question, find the top 3 chunks</span></div>
  <div class="arrow">→</div>
  <div class="node"><b>Ground</b><span>numbered chunks + strict instructions + question</span></div>
  <div class="arrow">→</div>
  <div class="node"><b>Answer</b><span>with [1] citations, or "I don't know"</span></div>
</figure>
<p class="analogy"><b>Analogy.</b> A closed-book exam tests memory, and students may bluff. An open-book exam lets them look things up, and a good examiner asks them to quote the page. Your code is the librarian fetching the three best pages; the model reads them and writes the answer with page references.</p>
<h3>Where RAG goes wrong</h3>
<div class="tablewrap"><table>
  <thead><tr><th>Symptom</th><th>Usual cause</th><th>Fix</th></tr></thead>
  <tbody>
    <tr><td>Misses an obvious fact</td><td>Chunk cut mid-thought</td><td>Overlapping, section-aware chunks</td></tr>
    <tr><td>Confident but wrong</td><td>Wrong passages found</td><td>Better embeddings; keyword + vector</td></tr>
    <tr><td>Ignores the documents</td><td>Prompt doesn't insist</td><td>"Answer only from the sources below"</td></tr>
    <tr><td>Slow or costly</td><td>Too much text sent</td><td>Fewer, better chunks; re-rank first</td></tr>
  </tbody>
</table></div>
<p><b>Diagnose by looking at what was retrieved, not only at the answer.</b> If the right passage isn't in the top 3, no prompt will save you.</p>
<p class="note"><b>"I don't know" is a feature.</b> A confident wrong answer about a fee deadline costs far more than an honest gap. And without a fixed set of test questions, every change is a guess.</p>
<p class="small">RAG teaches the model nothing permanently: the passages are pasted in fresh for every question. When a policy changes, re-ingest the document.</p>`,
  exercises: [
    { id: "lu08-1", title: "Chunk with overlap", minutes: 25,
      brief: `<p>Write <code>chunk(text, size, overlap)</code>: windows of <code>size</code> words, each repeating the last <code>overlap</code> words of the previous one, so a rule and its exception stay together.</p>` },
    { id: "lu08-2", title: "Retrieve, ground, cite", minutes: 45, live: true,
      brief: `<p>Finish <code>ask()</code>:</p>
<ol><li>If nothing scores above <code>MIN_SCORE</code>, say "I don't know" without paying for a chat call.</li>
<li>Number the retrieved chunks <code>[1]</code>, <code>[2]</code>, <code>[3]</code>.</li>
<li>Tell the model to answer only from them, cite them, and admit when they don't cover the question.</li></ol>
<p class="small">Run it live, then print <code>retrieve(q)</code> for a few questions. The scores tell you where to set <code>MIN_SCORE</code> for the real embedding model.</p>` },
    { id: "lu08-3", title: "A regression test", minutes: 25,
      brief: `<p>Write <code>evaluate(ask, tests)</code>: run every question, count a pass when the expected text appears in the answer, and list the failures. One crash must not stop the run.</p>
<p class="small">On your laptop, point it at your real <code>ask()</code> and re-run it after every change to chunking or the prompt. Systematic evaluation is taught in depth on TinkerLLM.</p>` },
  ],
  viva: [
    "Walk through what happens between a student's question and the cited answer.",
    "An answer is wrong. How do you tell a retrieval problem from a generation problem?",
    "Why chunk with overlap? What goes wrong with chunks that are too big or too small?",
    "Your score went from 7/10 to 9/10 after a change. What exactly did you run to know that?",
  ],
  laptop: `
<ol>
<li><pre><code>mkdir -p lu08-rag/docs && cd lu08-rag
pip install google-genai chromadb</code></pre></li>
<li>Write two short policy files in <code>docs/</code> (fees, attendance), with blank lines between paragraphs.</li>
<li><code>ingest.py</code>: read each file, <code>chunk()</code> it, embed the chunks with <code>RETRIEVAL_DOCUMENT</code> and add them to a Chroma collection with ids like <code>fee_policy-0</code>. Run it once.</li>
<li><code>ask.py</code>: your Exercise 2 <code>ask()</code>, using <code>col.query(...)</code> for retrieval. <pre><code>python ask.py "If I pay three weeks late, how much extra do I owe?"
python ask.py "What time does the library close?"</code></pre></li>
<li><code>test_rag.py</code>: ten questions with known answers through <code>evaluate()</code>. Change the chunk size, re-ingest, re-test, and keep the better setting.</li>
</ol>`,
};
