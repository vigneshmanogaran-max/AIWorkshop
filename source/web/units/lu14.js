// LU14: lesson, exercises, viva, laptop step.
UNITS.lu14 = {
    code: "LU14", title: "A useful MCP server fits on one screen", stage: "Year 4", minutes: 130, mcp: true,
    goal: "Build an MCP server, harden it, use it from a host, and plug it into a real app on your laptop.",
    playground: `from mcp.server import MCPServer

mcp = MCPServer("demo")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b

@mcp.resource("greeting://{name}")
def greeting(name: str) -> str:
    """Greet someone by name."""
    return f"Hello, {name}!"

if __name__ == "__main__":
    mcp.run()
`,
    learn: `
<p class="lede">An MCP server is a small program that offers a few clearly described abilities to any AI app that speaks the Model Context Protocol. Write it once; Claude Desktop, Cursor, VS Code agents and your own agents can all use it.</p>
<div class="three">
  <div><b>Tools</b><span>Actions the model may ask for. <code>@mcp.tool()</code></span></div>
  <div><b>Resources</b><span>Read-only data, addressed by a URI. <code>@mcp.resource("campus://list")</code></span></div>
  <div><b>Prompts</b><span>Ready-made requests a user picks from a menu. <code>@mcp.prompt()</code></span></div>
</div>
<h3>What happens when a user asks a question</h3>
<ol class="seq">
  <li><b>Host → server</b> <code>initialize</code>, then <code>tools/list</code>. The server replies with each tool's name, input schema and <b>docstring</b>.</li>
  <li><b>Host → model</b> the question plus that tool list.</li>
  <li><b>Model → host</b> "please call <code>open_vacancies(campus="lpu")</code>". The model only asks; it never runs anything.</li>
  <li><b>Host → server</b> <code>tools/call</code>. Your Python function runs, on your machine.</li>
  <li><b>Host → model</b> the result. The model writes the answer.</li>
</ol>
<p class="analogy"><b>Analogy.</b> The fees counter at the college office. Students don't walk into the accounts room; they use the window. The sign listing what the counter does is your tool list. The rack of forms is your prompts. The notice board is your resources. The clerk who checks your roll number before doing anything is input validation.</p>
<p class="note"><b>The docstring is the instruction manual the model reads.</b> A vague docstring means the tool is ignored or misused. And MCP is a plug shape, not a lock: safety comes from what you choose to expose and how you check inputs.</p>
<p class="small"><b>Versions.</b> This lab uses version 2 of the official SDK: <code>from mcp.server import MCPServer</code>. Tutorials showing <code>FastMCP</code> are version 1 and need <code>pip install "mcp&lt;2"</code>. Here, <code>mcp.run()</code> connects your server to a host built into the lab; on your laptop it talks to Claude Desktop over stdio.</p>
<p class="try">Press <b>Run</b> on the playground, then open the <b>Inspector</b> tab and call <code>add</code> by hand. Watch the <b>Protocol</b> tab.</p>`,
    exercises: [
      { id: "lu14-1", title: "Your first MCP server", minutes: 30,
        brief: `<p>Complete the campus server: a second tool with a docstring the model can act on, a <code>campus://list</code> resource, and a <code>weekly_hiring_note</code> prompt.</p>
<p>Run it, then use the <b>Inspector</b> tab to call each tool, read the resource and fetch the prompt, the way you would with the MCP Inspector on a laptop.</p>
<p class="small">Try <code>open_vacancies</code> with <code>" LPU "</code> or <code>xyz</code>. What does the model get back? Exercise 2 fixes it.</p>` },
      { id: "lu14-2", title: "Harden it", minutes: 30,
        brief: `<p>Route every input through <code>find()</code>:</p>
<ol><li>Trim spaces and lower-case.</li><li>Refuse anything that isn't a short code, with <code>ToolError</code>.</li>
<li>For an unknown campus, raise <code>ToolError</code> listing the valid codes, so the model can correct itself.</li>
<li>Label both tools read-only with <code>annotations=READ_ONLY</code>.</li></ol>
<p class="small">An ordinary Python error inside a tool reaches the model only as "Error executing tool". A <code>ToolError</code>'s message reaches it in full.</p>` },
      { id: "lu14-3", title: "Use it from a host", minutes: 25, live: true, interactive: true,
        brief: `<p>Press <b>Run</b>, then open the <b>Ask</b> tab. It's a small host app with Gemini inside, doing what Claude Desktop does. Ask two questions and watch the <b>Protocol</b> tab:</p>
<ul><li>"How many mentor vacancies are open at LPU, and who joins SRM AP this week?"</li>
<li>"How many vacancies are open at Vellore?"</li></ul>
<p>Then change the docstring of <code>open_vacancies</code> to "gets data", run again and ask again. Does the model still choose the tool? Put it back.</p>` },
      { id: "lu14-4", title: "Plug it into Claude Desktop", minutes: 30, lang: "json", file: "claude_desktop_config.json",
        brief: `<p>This step happens on your laptop. Follow <b>On your laptop</b> below to install the real SDK and save your hardened server as <code>campus_server_safe.py</code>.</p>
<p>Then paste your <code>claude_desktop_config.json</code> here and press <b>Check</b>. The check catches the mistakes that stop most servers from appearing: relative paths, the wrong Python, and single backslashes on Windows.</p>
<p class="small">Evidence for your mentor: a screenshot of Claude answering the LPU question with your tools.</p>` },
    ],
    viva: [
      "Who runs your tool's code: the model, the host or the server? Walk through one tools/call.",
      "Why does the docstring matter more than an ordinary comment?",
      "When should something be a resource rather than a tool?",
      "What does read_only_hint promise, and what actually keeps the server safe?",
    ],
    laptop: `
<ol>
<li>Install the real SDK in your venv: <pre><code>mkdir lu14-mcp-server && cd lu14-mcp-server
pip install "mcp[cli]>=2"</code></pre></li>
<li>Save your Exercise 2 code as <code>campus_server_safe.py</code>. <button class="linkbtn" data-copy-ex="lu14-2" type="button">Copy my Exercise 2 code</button></li>
<li>Test it by hand with the MCP Inspector (needs Node.js 22.19+): <pre><code>npx @modelcontextprotocol/inspector python campus_server_safe.py</code></pre></li>
<li>In Claude Desktop: Settings → Developer → Edit Config. Add your server under <code>mcpServers</code> with <b>full paths</b> to the venv's Python and to your file.</li>
<li>Quit Claude Desktop completely and reopen it. Under the <b>+</b> button → Connectors, <code>campus</code> should list two tools. Ask the LPU question.</li>
</ol>
<p class="small">Server missing? Check the JSON (Exercise 4 does this), then the log: <code>~/Library/Logs/Claude/mcp-server-campus.log</code> on macOS, <code>%APPDATA%\\Claude\\logs</code> on Windows. Never <code>print()</code> inside a stdio server; it corrupts the protocol.</p>`,
  };
