# agent.py
from crewai import Agent

def create_parser_agent():
    return Agent(
        role="Slack Message Analyzer",
        goal="Detect whether a Slack message contains TODO and/or EOD",
        backstory="You are an expert at understanding messy Slack updates from employees.",
        verbose=True,
        llm="groq/llama-3.3-70b-versatile"   # ✅ FIX HERE
    )