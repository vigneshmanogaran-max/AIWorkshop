"""LU16 · Exercise 2: one agent vs a crew."""
from crewai import LLM, Agent, Crew, Process, Task

llm = LLM(model="gemini/gemini-3.8-flash", temperature=0.3)
BRIEF = """Budget: Rs 40,000 for new student clubs this semester. Faculty mentors free: 2.
Ideas: Competitive Coding (cost Rs 8,000, 120 interested), Robotics (kits Rs 60,000,
45 interested), Hackathon Team (Rs 12,000, 80 interested), Open Source (Rs 5,000, 60 interested)."""


def run_crew():
    r = Agent(role="Student researcher", goal="List every fact in the brief", backstory="You never guess.", llm=llm)
    a = Agent(role="Programme analyst", goal="Score each club", backstory="You check every sum.", llm=llm)
    w = Agent(role="Proposal writer", goal="Write a memo a dean can approve", backstory="You write plainly.", llm=llm)
    t1 = Task(description="List the facts:\n" + BRIEF, expected_output="Bullet facts", agent=r)
    t2 = Task(description="Score clubs 1-5 and shortlist within budget.", expected_output="Scores + shortlist", agent=a, context=[t1])
    t3 = Task(description="Memo to the dean.", expected_output="Under 150 words", agent=w, context=[t2])
    return Crew(agents=[r, a, w], tasks=[t1, t2, t3], process=Process.sequential).kickoff()


def run_single():
    """The same job: ONE agent, ONE task that asks for facts, scores and memo."""
    advisor = Agent(role="Student programmes advisor",
                    goal="Recommend which clubs to launch, with checked numbers",
                    backstory="You read carefully, check sums and write plainly.", llm=llm)
    job = Task(description=("Using only this brief, (1) list the key facts, (2) score each club "
                            "1-5 on demand, cost and feasibility, (3) write a memo to the dean "
                            "under 150 words recommending clubs within budget.\n\n" + BRIEF),
               expected_output="Facts, a score table, then the memo", agent=advisor)
    return Crew(agents=[advisor], tasks=[job]).kickoff()


crew_result = run_crew()
single_result = run_single()

print(f"{'':8}{'calls':>6}{'tokens':>9}")
for name, res in [("crew", crew_result), ("single", single_result)]:
    print(f"{name:8}{res.token_usage.successful_requests:>6}{res.token_usage.total_tokens:>9}")

DECISION = """Single agent. For a four-club brief it made one call instead of three
and used about a third of the tokens, and its memo was as accurate as the crew's.
A crew would earn its cost only if research, scoring and writing needed different
tools, or if campuses could be researched in parallel."""
