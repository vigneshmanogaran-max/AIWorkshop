"""LU16 · Exercise 1: a three-agent crew — Researcher, Analyst, Writer.

In LangGraph you design the flow. In CrewAI you design the team, and the
work is handed from one member to the next.
"""
from crewai import LLM, Agent, Crew, Process, Task

llm = LLM(model="gemini/gemini-3.8-flash", temperature=0.3)
BRIEF = """Budget: Rs 40,000 for new student clubs this semester. Faculty mentors free: 2.
Ideas: Competitive Coding (cost Rs 8,000, 120 interested), Robotics (kits Rs 60,000,
45 interested), Hackathon Team (Rs 12,000, 80 interested), Open Source (Rs 5,000, 60 interested)."""

researcher = Agent(role="Student researcher",
                   goal="Pull every fact, number and constraint out of the brief",
                   backstory="You never guess. If the brief does not say it, say so.", llm=llm)
analyst = Agent(role="Programme analyst",
                goal="Score each club idea on demand, cost and feasibility",
                backstory="You were a finance controller; you check every sum.", llm=llm)
writer = Agent(role="Proposal writer",
               goal="Write a one-page recommendation a dean can approve",
               backstory="You write plainly for busy academic leaders.", llm=llm)

facts = Task(description="Read this brief and list the facts:\n" + BRIEF,
             expected_output="A bullet list of facts and constraints", agent=researcher)
# TODO 1: scores = a Task for the analyst: score each club 1-5 on demand, cost
#         and feasibility, and shortlist two or three within budget. It must
#         read the facts: context=[facts].
# TODO 2: memo = a Task for the writer: a memo to the dean under 150 words with
#         a clear decision, reading the scores: context=[scores].
# TODO 3: crew = Crew(agents=[...], tasks=[facts, scores, memo], process=Process.sequential)
#         result = crew.kickoff(); print result.raw and result.token_usage
