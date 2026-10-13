// LU07: lesson, exercises, viva, laptop step.
UNITS.lu07 = {
  code: "LU7", title: "Embeddings: meaning as coordinates", stage: "Years 2–3", minutes: 100,
  goal: "Turn text into vectors, measure closeness in meaning, and search by meaning where keywords fail.",
  playground: `from google import genai

client = genai.Client()
result = client.models.embed_content(
    model="gemini-embedding-001",
    contents=["fees due date", "When is the tuition deadline?", "mess timings"])

for e in result.embeddings:
    print(len(e.values), "numbers, starting", [round(x, 3) for x in e.values[:4]])
`,
  learn: `
<p class="lede">An embedding is a long list of numbers a model produces for a piece of text, arranged so that texts with similar meanings get similar numbers. Close means related, even with no words in common.</p>
<figure class="flow" aria-label="Meaning space">
  <div class="node accent"><b>Money</b><span>"fees due date" · "tuition deadline?" · "late payment fine"</span></div>
  <div class="arrow">far apart</div>
  <div class="node"><b>Food</b><span>"hostel menu" · "mess timings"</span></div>
</figure>
<h3>How search by meaning works</h3>
<ol>
<li>Send each document to an <b>embedding model</b> (trained only to place text on the meaning map, not to chat). It returns a vector: 3,072 numbers for <code>gemini-embedding-001</code>.</li>
<li>Do the same for the question.</li>
<li>Measure how close the question is to each document. The usual measure is <b>cosine similarity</b>: 1.0 means pointing the same way, near 0 means unrelated.</li>
<li>Return the closest ones.</li>
</ol>
<p class="analogy"><b>Analogy.</b> A campus map. The library and the reading room are close together; the hostel mess is across campus. You don't need to read the signs to know two places are related: you measure the distance. The meaning map has thousands of directions instead of two.</p>
<h3>Why it matters at work</h3>
<p>A student types "When must I clear my dues?"; the policy says "Semester tuition fees are due by the 10th". Keyword search finds nothing. Search by meaning finds it. This is the engine under every "chat with your documents" product.</p>
<p>With millions of vectors, comparing against every one is slow. A <b>vector database</b> (Chroma on a laptop, pgvector inside Postgres, Pinecone in the cloud) stores them and finds the nearest fast. It's storage plus search; the intelligence is in the embedding model.</p>
<p class="note"><b>Keywords still matter.</b> Roll numbers, course codes and "Rs 500" are found better by exact words. Good systems combine both (LU8). And only compare vectors made by the same model: different models draw different maps.</p>`,
  exercises: [
    { id: "lu07-1", title: "Cosine similarity by hand", minutes: 20,
      brief: `<p>Write <code>cosine_similarity(a, b)</code> from the formula in the file. It's the one piece of maths behind every vector search.</p>` },
    { id: "lu07-2", title: "Rank sentences by meaning", minutes: 30, live: true,
      brief: `<p>Rank sentences against a query: embed all the sentences in <b>one</b> call, embed the query, score each with your cosine function and sort, best first.</p>
<p class="small">Use task type <code>RETRIEVAL_DOCUMENT</code> for what you search and <code>RETRIEVAL_QUERY</code> for the question; the model places them better for matching.</p>` },
    { id: "lu07-3", title: "A tiny vector store", minutes: 35, live: true,
      brief: `<p>Finish <code>VectorStore.search</code>: embed the query, score every stored vector, return the top <code>k</code> texts. Then run the demo, where keyword search finds nothing for "When must I clear my dues?" and your store finds the fees rule.</p>
<p class="small">This is what Chroma does for you, with an index that stays fast for millions of vectors.</p>` },
  ],
  viva: [
    "Show a question that keyword search misses but vector search finds, and explain why.",
    "What does a cosine similarity of 0.9 mean? Of 0.1?",
    "Why must documents and questions be embedded by the same model?",
    "When would you still want keyword search?",
  ],
  laptop: `
<ol>
<li><pre><code>mkdir lu07-embeddings && cd lu07-embeddings
pip install google-genai chromadb</code></pre></li>
<li>Save Exercise 2 as <code>rank.py</code> and run it with a few queries of your own.</li>
<li>Replace your <code>VectorStore</code> with Chroma, which keeps the vectors on disk: <pre><code>import chromadb
col = chromadb.PersistentClient(path="store").get_or_create_collection("faq")
col.add(ids=[f"faq-{i}" for i in range(len(FAQ))], documents=FAQ,
        embeddings=embed(FAQ, "RETRIEVAL_DOCUMENT"))
res = col.query(query_embeddings=embed(["When must I clear my dues?"], "RETRIEVAL_QUERY"), n_results=2)
print(res["documents"][0])</code></pre></li>
<li>Run it twice: the second time the store is already on disk, so nothing is re-embedded for the documents.</li>
</ol>`,
};
