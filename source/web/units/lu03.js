// LU03: lesson, exercises, viva, laptop step.
UNITS.lu03 = {
  code: "LU3", title: "Decide what the model does, and what it doesn't", stage: "Year 1", minutes: 100,
  goal: "Design an AI feature as a sandwich: plain code around one carefully checked model step.",
  playground: `# Plain code for anything exact. Same answer every time, instantly, free.
marks = [78, 92, 64, 88, 71]
print("Average:", sum(marks) / len(marks))
print("Top score:", max(marks))
print("Passed (40+):", sum(1 for m in marks if m >= 40), "of", len(marks))
`,
  learn: `
<p class="lede">Designing an AI feature means deciding, step by step, which parts plain code does and which single part the language model does. The usual shape is a sandwich.</p>
<figure class="flow" aria-label="The sandwich">
  <div class="node"><b>Plain code</b><span>check the input, fetch the data</span></div>
  <div class="arrow">→</div>
  <div class="node accent"><b>The LLM</b><span>understand, judge, summarise, draft</span></div>
  <div class="arrow">→</div>
  <div class="node"><b>Plain code</b><span>validate, store, count, display</span></div>
</figure>
<h3>How to decide</h3>
<ol>
<li>List every step from input to screen.</li>
<li>Is there one exactly right answer? Totals, dates, fee rules, table lookups, "is this field empty?". <b>Plain code.</b></li>
<li>Does it need reading, judging or writing language? Summarising feedback, labelling tone, drafting an email. <b>The LLM.</b></li>
<li>Wrap the LLM step: clean and limit what goes in, check what comes out, and decide what happens when it's wrong.</li>
</ol>
<p class="analogy"><b>Analogy.</b> A bank's loan desk. The clerk checks your documents are complete (rules). The credit officer reads your file and writes a judgement (fuzzy). The system checks the amount is within the officer's limit, records it and prints the letter (rules again). Nobody asks the credit officer to add up the EMIs in their head.</p>
<h3>Why it matters</h3>
<p>A model is slower than a function (seconds, not microseconds), costs money per call, and can give a different answer to the same question. It can be confidently wrong with numbers. A finance team would never accept a report whose totals change on a re-run.</p>
<pre class="sample"><code>STEP 1  [CODE] trim text; reject empty, &gt;1000 chars, or phone numbers
STEP 2  [LLM ] read text → category + sentiment
STEP 3  [CODE] category and sentiment on the allowed lists? else needs_review
STEP 4  [CODE] count totals and percentages
WHEN THE LLM IS WRONG: label needs_review; a person checks weekly</code></pre>
<p class="note"><b>The model's reply is untrusted input.</b> Treat it like a form a stranger filled in. A wrong silent guess is worse than an honest "needs review".</p>`,
  exercises: [
    { id: "lu03-1", title: "Code or model?", minutes: 15,
      brief: "<p>For each step of a feature, decide who should do it.</p>",
      quiz: [
        { q: "Work out a student's attendance percentage from the register.", options: ["Plain code", "The LLM"], answer: 0, why: "One exact answer. Arithmetic is code's job: fast, free and the same every time." },
        { q: "Summarise 40 open-ended mentor comments into three themes.", options: ["Plain code", "The LLM"], answer: 1, why: "Reading and grouping free text is fuzzy work, where a model adds real value." },
        { q: "Check that a submitted email address has an @ and a domain.", options: ["Plain code", "The LLM"], answer: 0, why: "A rule with a right answer. Use a check in code (or a library), not a model call." },
        { q: "Label the tone of a complaint as calm, frustrated or angry.", options: ["Plain code", "The LLM"], answer: 1, why: "Judging tone is language work. Then check the label is one of the three in code." },
        { q: "Count how many complaints were labelled \"facilities\".", options: ["Plain code", "The LLM"], answer: 0, why: "Counting is len() or Counter. A model may miscount and sound sure about it." },
        { q: "Look up a student's hostel block from the allocation sheet.", options: ["Plain code", "The LLM"], answer: 0, why: "A table lookup has one right answer. Asking a model invites a confident guess." },
        { q: "Draft a polite reminder email to students who missed a deadline.", options: ["Plain code", "The LLM"], answer: 1, why: "Writing language is the model's strength. Who gets the email is still decided by code." },
        { q: "The model replied \"Facilities - negative\" instead of \"facilities,negative\". Your code should…", options: ["Guess it meant facilities,negative", "Store needs_review so a person checks it", "Ask the model to count again", "Crash"], answer: 1, why: "Never guess for the model. An honest gap is better than a silent wrong label." },
      ] },
    { id: "lu03-2", title: "Build the sandwich", minutes: 35,
      brief: `<p>Finish the two plain-code layers around the model call:</p>
<ol><li><code>clean_input</code>: trim the text, and stop empty, oversized or phone-number feedback before it costs a call.</li>
<li><code>check_label</code>: accept the model's reply only if both words are on the allowed lists; otherwise <code>needs_review</code>.</li></ol>
<p class="small">The check feeds <code>check_label</code> the kinds of untidy replies real models give.</p>` },
    { id: "lu03-3", title: "Let Python count", minutes: 20,
      brief: `<p>The starter asks the model to count the labels. Replace that with plain Python: totals per category, the share of negative feedback, and how many need review.</p>
<p class="small">If the director asks "how did you get 33%?", you can show ten lines of code that give the same answer every time.</p>` },
  ],
  viva: [
    "Draw the sandwich for a feature you'd build. Which single step needs the model, and why?",
    "Why is the model's reply treated as untrusted input?",
    "What does your feature do when the model returns rubbish or nothing?",
    "Why should totals never be written by the model?",
  ],
  laptop: `
<ol>
<li><pre><code>mkdir lu03-feature-design && cd lu03-feature-design</code></pre></li>
<li>Save Exercise 2 as <code>classify_feedback.py</code> and make it write a CSV with <code>csv.writer</code>: one row per feedback with category and sentiment.</li>
<li>Save Exercise 3 as <code>count_feedback.py</code>, reading that CSV with <code>csv.DictReader</code>. It makes no API call and runs instantly.</li>
<li>Fill in the whiteboard template (STEP / CODE or LLM / failure path) for a "mentor weekly report summariser" before writing any code, and show it to your mentor.</li>
</ol>`,
};
