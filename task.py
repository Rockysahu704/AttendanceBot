from crewai import Task, Crew
from agent import create_parser_agent

# ✅ Create agent only once
agent = create_parser_agent()


def ai_detect_status(text):
    task = Task(
        description=f"""
Message: "{text}"

Return ONLY JSON:
{{"todo": true/false, "eod": true/false}}

Rules:
- TODO = planned work
- EOD = completed work
- Ignore chat, questions, mentions
""",
        expected_output='{"todo": false, "eod": false}',
        agent=agent
    )

    crew = Crew(
        agents=[agent],
        tasks=[task]
    )

    return crew.kickoff()