"""Workshop edition of CrewAI (a small subset, same spelling).

Each task is one model call: the agent's role, goal and backstory become the
system instruction; the task description, expected output and the outputs of
its context tasks become the message. Process.sequential only.
"""
import re


class Process:
    sequential = "sequential"
    hierarchical = "hierarchical"


class LLM:
    def __init__(self, model="gemini/gemini-3.8-flash", temperature=None, **kw):
        provider, _, name = model.partition("/")
        if not name:
            provider, name = "gemini", model
        if provider not in ("gemini", "google", "google_genai"):
            raise ValueError(f"Provider {provider!r} isn't available in the lab; use gemini/<model>. "
                             f"On a laptop, CrewAI supports many providers.")
        self.model = name
        self.temperature = temperature


class Agent:
    def __init__(self, role, goal, backstory="", llm=None, tools=None, verbose=False, **kw):
        self.role, self.goal, self.backstory = role, goal, backstory
        self.llm = llm if isinstance(llm, LLM) else LLM(llm) if isinstance(llm, str) else LLM()
        self.tools = tools or []
        self.verbose = verbose


class TaskOutput:
    def __init__(self, raw, agent, description):
        self.raw = raw
        self.agent = agent
        self.description = description

    def __str__(self):
        return self.raw


class Task:
    def __init__(self, description, expected_output, agent=None, context=None, **kw):
        self.description = description
        self.expected_output = expected_output
        self.agent = agent
        self.context = context or []
        self.output = None


class UsageMetrics:
    def __init__(self):
        self.total_tokens = self.prompt_tokens = self.completion_tokens = 0
        self.successful_requests = 0

    def __repr__(self):
        return (f"total_tokens={self.total_tokens} prompt_tokens={self.prompt_tokens} "
                f"completion_tokens={self.completion_tokens} successful_requests={self.successful_requests}")


class CrewOutput:
    def __init__(self, raw, tasks_output, token_usage):
        self.raw = raw
        self.tasks_output = tasks_output
        self.token_usage = token_usage

    def __str__(self):
        return self.raw


def _fill(text, inputs):
    return re.sub(r"\{(\w+)\}", lambda m: str(inputs.get(m.group(1), m.group(0))), text)


class Crew:
    def __init__(self, agents, tasks, process=Process.sequential, verbose=False, **kw):
        if process != Process.sequential:
            raise ValueError("The lab runs Process.sequential only. Try hierarchical on your laptop.")
        self.agents, self.tasks, self.verbose = agents, tasks, verbose

    def kickoff(self, inputs=None):
        from google import genai
        from google.genai import types
        inputs = inputs or {}
        client = genai.Client()
        usage = UsageMetrics()
        outputs = []
        previous = None
        for task in self.tasks:
            agent = task.agent or self.agents[0]
            system = (f"You are {agent.role}. {agent.backstory}\n"
                      f"Your personal goal is: {agent.goal}")
            context = task.context or ([previous] if previous is not None else [])
            ctx = "\n\n".join(f"Context from earlier work:\n{t.output.raw}" for t in context if t.output)
            message = (f"Current Task: {_fill(task.description, inputs)}\n\n"
                       f"This is the expected criteria for your final answer: {_fill(task.expected_output, inputs)}"
                       + (f"\n\n{ctx}" if ctx else ""))
            if self.verbose:
                print(f"# Agent: {agent.role}\n## Task: {_fill(task.description, inputs)[:120]}")
            r = client.models.generate_content(
                model=agent.llm.model, contents=message,
                config=types.GenerateContentConfig(system_instruction=system,
                                                   temperature=agent.llm.temperature))
            text = r.text or ""
            u = r.usage_metadata
            usage.successful_requests += 1
            usage.prompt_tokens += u.prompt_token_count or 0
            usage.completion_tokens += u.candidates_token_count or 0
            usage.total_tokens += u.total_token_count or 0
            task.output = TaskOutput(text, agent.role, task.description)
            outputs.append(task.output)
            previous = task
            if self.verbose:
                print(f"## Final Answer:\n{text[:300]}\n")
        return CrewOutput(outputs[-1].raw if outputs else "", outputs, usage)
