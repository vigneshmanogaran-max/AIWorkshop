"""LU16 · Exercise 2: the same job with ONE agent. Do you really need a crew?

Employers ask you to justify an architecture. "One agent was as good and
three times cheaper, so I shipped one" is good engineering.
"""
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
    # TODO 1: one Agent (role "Student programmes advisor") and one Task whose
    #         description asks it to (1) list the key facts, (2) score each club
    #         1-5 on demand, cost and feasibility, (3) write a memo under 150
    #         words, using only the BRIEF. Return Crew(...).kickoff().
    return None


crew_result = run_crew()
single_result = run_single()

# TODO 2: print a comparison: model calls (token_usage.successful_requests)
#         and total tokens (token_usage.total_tokens) for each approach.

# TODO 3: your decision, in two or more sentences: crew or single agent for this
#         job, and why? Refer to the calls/tokens and to the quality you saw.
DECISION = """"""
