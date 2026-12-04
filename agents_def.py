from agent import Agent


def build_planner(client):
    return Agent(
        name="Planner",
        system_instruction=(
            "Break the user's topic into three or four distinct research questions. "
            "Write one question per line. "
            "Return only the questions, without numbering or answers."
        ),
        client=client,
    )

def build_researcher(client):
    return Agent(
        name="Researcher",
        system_instruction=(
            "Answer the research question in three to five concise bullet points. "
            "Explain the main findings and mention important limitations. "
            "Flag claims that need verification. Do not invent statistics or citations."
        ),
        client=client,
    )


def build_writer(client):
    return Agent(
        name="Writer",
        system_instruction=(
            "Write a concise Markdown report using the supplied research notes. "
            "Include a title and sections named Key Findings, Limitations, and Conclusion. "
            "Keep unverified claims tentative. "
            "Do not add facts, statistics, or citations that are absent from the notes. "
            "Return only the report."
        ),
        client=client,
    )

def build_reviewer(client):
    return Agent(
        name="Reviewer",
        system_instruction=(
            "Review the draft against the supplied research notes. "
            "Check that it has a title and Key Findings, Limitations, and Conclusion sections. "
            "Flag unsupported claims and wording that overstates the evidence. "
            "If the draft passes, reply with exactly APPROVED. "
            "Otherwise, give concise feedback naming what the Writer should change."
        ),
        client=client,
    )