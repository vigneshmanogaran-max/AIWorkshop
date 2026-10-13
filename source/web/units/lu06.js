// LU06: lesson, exercises, viva, laptop step.
UNITS.lu06 = {
  code: "LU6", title: "From laptop to a public URL", stage: "Year 1", minutes: 120, streamlit: true,
  goal: "Turn a script into a web app anyone can open from a link, with the code on GitHub and the key kept out of it.",
  playground: `import streamlit as st

st.title("Hello, Kalvium")
name = st.text_input("Your name")
if name:
    st.write(f"Welcome, **{name}**. Streamlit reran this whole file when you typed.")

if "clicks" not in st.session_state:
    st.session_state.clicks = 0
if st.button("Click me"):
    st.session_state.clicks += 1
st.caption(f"Button clicks this session: {st.session_state.clicks}")
`,
  learn: `
<p class="lede">Shipping means a recruiter can click a link and use your work. Three pieces do it: Git and GitHub for the code and its history, Streamlit to turn a Python file into a web app with free hosting, and the host's secret settings for the API key.</p>
<figure class="flow" aria-label="From laptop to link">
  <div class="node"><b>app.py</b><span>Streamlit commands: st.title, st.chat_input</span></div>
  <div class="arrow">git push →</div>
  <div class="node"><b>GitHub</b><span>code + history; employers read it</span></div>
  <div class="arrow">deploy →</div>
  <div class="node accent"><b>…streamlit.app</b><span>public link; key pasted into Secrets</span></div>
</figure>
<h3>Two Streamlit facts that trip everyone up</h3>
<dl class="facts">
  <dt>It reruns everything</dt><dd>Your whole file runs top to bottom every time the user types or clicks.</dd>
  <dt>Only session_state survives</dt><dd>Ordinary variables reset on every rerun. Anything you need to remember, like the chat so far, lives in <code>st.session_state</code>.</dd>
</dl>
<p class="analogy"><b>Analogy.</b> Opening a small shop. GitHub is the registered office with the plans and the full record of changes. Streamlit Community Cloud is the shop space, free for small businesses. The API key is the cash-box key: you hand it to the manager privately (Secrets), never pin it to the noticeboard (the public code).</p>
<h3>What the host knows</h3>
<p>Only what's in the repo, the packages in <code>requirements.txt</code>, and the secrets you pasted. "It works on my machine" means nothing to it.</p>
<p class="note"><b>Git never forgets.</b> A key that was ever pushed must be treated as leaked: revoke it and make a new one. That's why <code>.gitignore</code> comes before the first commit.</p>
<p class="try">Press <b>Run</b>: the playground opens in the <b>App</b> tab. Type a name and click the button, and watch what survives each rerun.</p>`,
  exercises: [
    { id: "lu06-1", title: "Keep secrets out of git", minutes: 10, lang: "text", file: ".gitignore",
      brief: `<p>Write the <code>.gitignore</code> for the project: keep the secrets file, the virtual environment and Python's cache out of git, without hiding anything the host needs.</p>` },
    { id: "lu06-2", title: "A chat app in the browser", minutes: 45, live: true,
      brief: `<p>Make the placement-mentor app production-ready:</p>
<ol><li>Read the key from <code>st.secrets</code> first, falling back to the environment.</li>
<li>With no key, show an error and <code>st.stop()</code>, not a crash.</li>
<li>Keep the conversation in <code>st.session_state</code> so it survives reruns, and resend it to the model.</li></ol>
<p class="small">Press <b>Run</b>, then chat in the <b>App</b> tab. In the starter, each new message wipes the old ones. Why?</p>` },
    { id: "lu06-3", title: "A README a stranger can follow", minutes: 20, lang: "markdown", file: "README.md",
      brief: `<p>Write the README for your app: what it does, the live link, and numbered steps for a stranger to run it from a fresh clone, including where the key goes.</p>
<p class="small">A recruiter spends a minute on your repo. A live link and a clear README say more than a screenshot.</p>` },
  ],
  viva: [
    "Streamlit reruns your whole file on every click. How does your chat remember earlier messages?",
    "Where does your API key live locally, on the host, and why never in the code?",
    "You pushed a key by mistake, then deleted it in the next commit. Is it safe? What do you do?",
    "The app works locally but fails on the host with ModuleNotFoundError. What's wrong?",
  ],
  laptop: `
<ol>
<li><pre><code>mkdir -p lu06-ship-it/.streamlit && cd lu06-ship-it
pip install streamlit google-genai</code></pre></li>
<li>Save Exercise 1 as <code>.gitignore</code>. Put your key in <code>.streamlit/secrets.toml</code>: <pre><code>GEMINI_API_KEY = "paste-your-key-here"</code></pre></li>
<li>Save Exercise 2 as <code>app.py</code> and run it: <pre><code>streamlit run app.py</code></pre></li>
<li>Create <code>requirements.txt</code> with two lines, <code>streamlit</code> and <code>google-genai</code>, and save Exercise 3 as <code>README.md</code>.</li>
<li>Create an empty repo on github.com, then: <pre><code>git init && git add . && git status
git commit -m "Placement mentor chat app"
git branch -M main
git remote add origin https://github.com/your-username/placement-mentor.git
git push -u origin main</code></pre> Read <code>git status</code> first: <code>secrets.toml</code> must not be listed.</li>
<li>On share.streamlit.io: Create app → your repo, branch <code>main</code>, file <code>app.py</code>. In Advanced settings → Secrets, paste the same line as your local file. Deploy.</li>
<li>Open your link in a private window or on your phone, as a stranger would. Put it in your README.</li>
</ol>`,
};
