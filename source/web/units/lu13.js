// LU13: lesson, exercises, viva, laptop step.
UNITS.lu13 = {
  code: "LU13", title: "MCP: a USB-C port for AI tools", stage: "Year 4", minutes: 90, mcp: true,
  goal: "Explain what MCP is and isn't, name its three roles, and speak its messages by hand.",
  playground: `from mcp.server import MCPServer

mcp = MCPServer("hello")

@mcp.tool()
def greet(name: str) -> str:
    """Say hello to someone by name."""
    return f"Hello, {name}!"

if __name__ == "__main__":
    mcp.run()   # then open the Inspector tab and call greet by hand
`,
  learn: `
<p class="lede">MCP (Model Context Protocol) is an open standard: wrap a tool or data source once as an MCP server, and any MCP-aware AI app can use it without custom connector code.</p>
<figure class="flow" aria-label="Host, client, server">
  <div class="node accent"><b>Host</b><span>the AI app the user talks to: Claude Desktop, Cursor, VS Code, your agent</span></div>
  <div class="arrow">contains</div>
  <div class="node"><b>Client</b><span>one connection to one server, inside the host</span></div>
  <div class="arrow">⇄ JSON-RPC</div>
  <div class="node"><b>Server</b><span>offers tools, resources and prompts: GitHub, a database, campus data</span></div>
</figure>
<p class="analogy"><b>Analogy.</b> USB-C. Before it, every phone had its own charger. Before MCP, every AI app wrote its own connector to every tool, repeated in each app. Now the GitHub team writes one server and every host can plug it in.</p>
<h3>The conversation, step by step</h3>
<ol class="seq">
  <li><code>initialize</code>: client and server greet each other and agree what each supports.</li>
  <li><code>tools/list</code>: the server replies with names, descriptions and input schemas, the same descriptions you wrote by hand in LU9.</li>
  <li>The host gives those to its model. When the model asks for a tool, the client sends <code>tools/call</code> and returns the result.</li>
</ol>
<p>So MCP doesn't replace the agent loop from LU10. It standardises the "run the tool" part, so tools become plug-and-play.</p>
<h3>What MCP is not</h3>
<ul>
<li><b>Not a model.</b> It contains no AI. It's an agreed message format.</li>
<li><b>Not a framework</b> like LangChain. It doesn't run your loop or choose steps.</li>
<li><b>Not one company's product.</b> Anthropic introduced it; many hosts use it.</li>
</ul>
<p class="note"><b>MCP doesn't make tools safe.</b> A server can do anything its code allows. Grant access narrowly and keep approvals on.</p>
<p class="try">Run the playground, then call <code>greet</code> in the <b>Inspector</b> tab and read the messages in <b>Protocol</b>.</p>`,
  exercises: [
    { id: "lu13-1", title: "What MCP is, and isn't", minutes: 15,
      brief: "<p>The questions you'll be asked by academics and employers.</p>",
      quiz: [
        { q: "MCP is best described as…", options: ["A new AI model from Anthropic", "A framework that runs agent loops", "An open standard for plugging tools and data into AI apps", "A vector database"], answer: 2, why: "It's a protocol: an agreed message format. No model, no loop." },
        { q: "Claude Desktop is the…", options: ["Host", "Client", "Server", "Model"], answer: 0, why: "The host is the app the user talks to. It contains one client per server it connects to." },
        { q: "A program that offers a <code>search_tickets</code> tool to any AI app is an MCP…", options: ["Host", "Client", "Server", "Prompt"], answer: 2, why: "Servers offer tools, resources and prompts in the standard format." },
        { q: "Who runs the tool's code when the model asks for it?", options: ["The model", "The server, on the machine where it runs, when the host sends tools/call", "Anthropic's cloud", "The client's model"], answer: 1, why: "The model only asks. The host sends tools/call; the server runs its own function." },
        { q: "\"We added an MCP server, so our HR data is now safe to expose.\" True?", options: ["True: MCP encrypts everything", "False: a server can do anything its code allows, so safety comes from what you expose and approve", "True: hosts block risky tools", "True: MCP servers are read-only"], answer: 1, why: "MCP is a plug shape, not a lock. Expose only what's safe and keep approvals on." },
        { q: "How does MCP relate to your LU10 agent loop?", options: ["It replaces it", "It standardises the \"run the tool\" step inside it", "It has nothing to do with agents", "It's the same thing"], answer: 1, why: "The loop still decides; MCP makes the tools plug-and-play." },
      ] },
    { id: "lu13-2", title: "Speak the protocol", minutes: 30,
      brief: `<p>You are the host. Write the four JSON-RPC messages a host sends: <code>initialize</code>, <code>tools/list</code>, <code>tools/call</code> for <code>open_vacancies("lpu")</code>, and <code>resources/read</code>. Run it and read both directions in the output.</p>
<p class="small">Hosts write these for you, but when a server won't connect, the messages in the log are what you read.</p>` },
    { id: "lu13-3", title: "Tool, resource or prompt?", minutes: 10,
      brief: "<p>A server can offer three things. Pick the right one for each.</p>",
      quiz: [
        { q: "Create a support ticket in the helpdesk", options: ["Tool", "Resource", "Prompt"], answer: 0, why: "An action with an effect is a tool, and a risky one: the host should ask before running it." },
        { q: "The current list of campus codes", options: ["Tool", "Resource", "Prompt"], answer: 1, why: "Read-only data the host can fetch by URI, like campus://list, is a resource." },
        { q: "\"Write a 4-line weekly hiring update for {campus}\"", options: ["Tool", "Resource", "Prompt"], answer: 2, why: "A reusable request template a user picks from a menu is a prompt." },
        { q: "Look up the vacancies at one campus", options: ["Tool", "Resource", "Prompt"], answer: 0, why: "It takes an input and the model decides when to call it, so it's a tool (a read-only one)." },
        { q: "The text of the fee policy document", options: ["Tool", "Resource", "Prompt"], answer: 1, why: "A document to read, with no side effects, is a resource." },
      ] },
  ],
  viva: [
    "What is MCP not? Give three answers.",
    "Name the host, client and server in a setup you've used.",
    "Walk through the messages between initialize and a tool result.",
    "Why would a company expose its ticketing system as one MCP server instead of writing connectors?",
  ],
  laptop: `
<p>Use servers other people built, inside a real host.</p>
<ol>
<li>Install Node.js 22+ and Claude Desktop. In Claude Desktop: Settings → Developer → Edit Config.</li>
<li>Add the official filesystem server, pointed at one safe folder: <pre><code>{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/Users/you/ai-workshop/sandbox"]
    }
  }
}</code></pre></li>
<li>Quit Claude Desktop fully and reopen it. Ask it to list and summarise the files in that folder. Notice it asks your permission before each tool call.</li>
<li>Try the MCP Inspector on the same server: <pre><code>npx @modelcontextprotocol/inspector npx -y @modelcontextprotocol/server-filesystem ./sandbox</code></pre> Find <code>initialize</code>, <code>tools/list</code> and <code>tools/call</code> in its history.</li>
</ol>`,
};
