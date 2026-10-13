// Course content. Code for exercises (starter/solution/check) is injected as CODE.
const STAGES = [
  { id: "y1", label: "Year 1", name: "AI-native developer", units: [
    ["lu01", "AI stack and roles"], ["lu02", "AI-assisted coding"], ["lu03", "Designing an AI feature"],
    ["lu04", "First LLM API call"], ["lu05", "Prompts, structured output"], ["lu06", "Ship it: deploy"]] },
  { id: "y23", label: "Years 2–3", name: "Retrieval and agents", units: [
    ["lu07", "Embeddings and vector search"], ["lu08", "RAG chatbot"], ["lu09", "Tool calling by hand"],
    ["lu10", "Agent loop from scratch"], ["lu11", "Memory and state"], ["lu12", "Port to LangChain"]] },
  { id: "y4", label: "Year 4", name: "Production systems", units: [
    ["lu13", "MCP: the concepts"], ["lu14", "Build an MCP server"], ["lu15", "Workflows with LangGraph"],
    ["lu16", "Multi-agent with CrewAI"], ["lu17", "Production hardening"], ["lu18", "Capstone"]] },
];

const UNITS = {};
