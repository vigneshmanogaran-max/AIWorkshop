// LU01: lesson, exercises, viva, laptop step.
UNITS.lu01 = {
  code: "LU1", title: "The AI stack, layer by layer", stage: "Year 1", minutes: 75,
  goal: "Place any AI product, headline or line of code on a four-layer map, and know which layers you'll work in.",
  playground: `from google import genai

client = genai.Client()

# Layer 3 (model access): ask which layer-4 models this key can reach.
for model in client.models.list():
    if "generateContent" in (model.supported_actions or []):
        print(model.name)
`,
  learn: `
<p class="lede">The AI stack is a four-layer map of everything between a trained model and a person using an AI product. Each layer has its own kind of job, and its own kind of engineer.</p>
<div class="tablewrap"><table>
  <thead><tr><th>Layer</th><th>What lives here</th><th>Typical role</th></tr></thead>
  <tbody>
    <tr><td><b>1 · Your product</b></td><td>Screens, users, logins, deployment</td><td>Full-stack / product engineer</td></tr>
    <tr><td><b>2 · Orchestration</b></td><td>Prompts, retrieval (RAG), tools, agents, MCP</td><td>AI application engineer</td></tr>
    <tr><td><b>3 · Model access</b></td><td>APIs (Gemini, Claude, GPT) and hosted open models</td><td>Platform / MLOps engineer</td></tr>
    <tr><td><b>4 · Models</b></td><td>Trained by labs on huge data and compute</td><td>ML researcher</td></tr>
  </tbody>
</table></div>
<h3>How one request travels</h3>
<figure class="flow" aria-label="A request through the stack">
  <div class="node"><b>1 · Product</b><span>the user types a question</span></div>
  <div class="arrow">→</div>
  <div class="node"><b>2 · Orchestration</b><span>your code adds instructions and documents</span></div>
  <div class="arrow">→</div>
  <div class="node"><b>3 · Model access</b><span>an API call carries it</span></div>
  <div class="arrow">→</div>
  <div class="node accent"><b>4 · Model</b><span>generates the reply, which travels back up</span></div>
</figure>
<p class="analogy"><b>Analogy.</b> A restaurant chain. Farms grow the produce (models). Wholesalers deliver it on demand (model access). Kitchens turn ingredients into dishes with recipes (orchestration). The restaurant, with its menu and waiters, is what customers experience (your product). Few people own farms; many run kitchens and restaurants.</p>
<h3>Why it matters at work</h3>
<p>The map turns AI news into career sense. "New model beats benchmark" is layer 4. "Cheaper API pricing" is layer 3. "New agent framework" is layer 2. "AI feature in a banking app" is layer 1. Most graduates will work in layers 1 and 2, which is where this workshop spends nearly all its time.</p>
<p class="note"><b>A better model can't fix a bad prompt or missing documents.</b> When an answer is wrong, check orchestration (what the model was shown) before blaming the model.</p>
<p class="try">Press <b>Run</b> on the playground: you're using layer 3 to list layer-4 models.</p>`,
  exercises: [
    { id: "lu01-1", title: "Place the headlines", minutes: 15,
      brief: "<p>Put each item on a layer of the stack. Every wrong answer comes with a note explaining why.</p>",
      quiz: [
        { q: "\"Lab releases new model that tops a reasoning benchmark\"", options: ["1 · Your product", "2 · Orchestration", "3 · Model access", "4 · Models"], answer: 3, why: "Training and releasing a model is layer-4 work, done by labs." },
        { q: "\"API prices for Flash models cut by half\"", options: ["1 · Your product", "2 · Orchestration", "3 · Model access", "4 · Models"], answer: 2, why: "Price per token is about how you reach the model: the API, layer 3." },
        { q: "\"Bank launches a WhatsApp assistant for loan queries\"", options: ["1 · Your product", "2 · Orchestration", "3 · Model access", "4 · Models"], answer: 0, why: "Something customers use is a product, layer 1, even though it rests on the layers below." },
        { q: "\"New open-source framework for building agents\"", options: ["1 · Your product", "2 · Orchestration", "3 · Model access", "4 · Models"], answer: 1, why: "Agent frameworks decide what the model sees and does next: orchestration." },
        { q: "\"Cloud provider adds GPUs for hosting open models\"", options: ["1 · Your product", "2 · Orchestration", "3 · Model access", "4 · Models"], answer: 2, why: "Hosting and serving a model, even an open one, is model access." },
        { q: "\"Company connects its HR database to AI tools via MCP\"", options: ["1 · Your product", "2 · Orchestration", "3 · Model access", "4 · Models"], answer: 1, why: "MCP connectors feed tools and data to the model: orchestration." },
        { q: "Your campus chatbot gives wrong timetable answers. The prompt never includes the timetable. What should you fix first?", options: ["Switch to a bigger model", "Put the timetable into what the model sees (orchestration)", "Raise the temperature", "Retrain the model"], answer: 1, why: "The model can't know what it isn't shown. That's a layer-2 fix; a bigger model would still be guessing." },
        { q: "Which statement is true?", options: ["Working in AI mostly means training models", "Open models remove the need for a model-access layer", "Most AI jobs for graduates are in the product and orchestration layers", "The model is the product"], answer: 2, why: "Someone still hosts open models (layer 3), and a raw model has no users or screens. Most jobs are in layers 1 and 2." },
      ] },
    { id: "lu01-2", title: "See the model-access layer", minutes: 20,
      brief: `<p>List the models your key can reach. Keep only the ones that can write text replies, print the first eight with their <b>input limit</b> (the context window, in tokens), and count them all.</p>
<p class="small">Keep this script. When a tutorial's model name stops working, it tells you what to use instead.</p>` },
    { id: "lu01-3", title: "Label every layer", minutes: 25,
      brief: `<p>A campus helper in three functions, one per layer you write:</p>
<ol><li><code>build_prompt</code> (orchestration): put the campus note and the question into the prompt, with a rule to answer only from the note and say "I don't know" otherwise.</li>
<li><code>call_model</code> (model access): the one API call.</li>
<li><code>show</code> (product): already done.</li></ol>
<p class="small">Run it. The hostel-fee question should get "I don't know". That refusal is designed in layer 2, not layer 4.</p>` },
  ],
  viva: [
    "Place three AI headlines from this week's news on the stack and justify each.",
    "In your Exercise 3 code, which lines belong to which layer?",
    "An answer is wrong. Why check orchestration before switching models?",
    "Name a realistic job for each layer. Which layer do you want to work in, and why?",
  ],
  laptop: `
<ol>
<li><pre><code>mkdir lu01-ai-stack && cd lu01-ai-stack</code></pre></li>
<li>Save Exercise 2 as <code>list_models.py</code> and run it: <pre><code>python list_models.py</code></pre></li>
<li>Save Exercise 3 as <code>layers.py</code>. On the laptop you can make it interactive: replace the loop with <code>question = input("You: ")</code> inside <code>while True:</code>, stopping when the user types <code>quit</code>.</li>
<li>Change only <code>MODEL</code> to another name from <code>list_models.py</code> and ask the same questions. Did the answers change much? What does that tell you about where answer quality comes from?</li>
</ol>`,
};
