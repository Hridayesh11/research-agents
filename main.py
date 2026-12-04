import os
import sys
from pathlib import Path

from dotenv import dotenv_values
from google import genai
from google.genai import errors

from agents_def import build_planner, build_researcher, build_reviewer, build_writer


def generate_report(topic):
    project_dir = Path(__file__).resolve().parent
    api_key = os.environ.get("GEMINI_API_KEY") or dotenv_values(project_dir / ".env").get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Set GEMINI_API_KEY in the server environment or in your local .env file.")

    with genai.Client(api_key=api_key) as client:
        print("Planning research...")
        plan = build_planner(client).run(topic)
        questions = [line.strip() for line in (plan or "").splitlines() if line.strip()]
        if len(questions) not in (3, 4):
            raise ValueError("Expected three or four questions from the Planner.")

        researcher = build_researcher(client)
        findings = []
        for question in questions:
            print(f"Researching: {question}")
            answer = researcher.run(question)
            if not answer or not answer.strip():
                raise ValueError("The Researcher returned an empty answer.")
            findings.append(f"Question: {question}\nFindings:\n{answer}")

        print("Writing report...")
        notes = "\n\n".join(findings)
        writer_prompt = f"Topic: {topic}\n\nResearch notes:\n{notes}"
        writer = build_writer(client)
        reviewer = build_reviewer(client)

        report = writer.run(writer_prompt)
        if not report or not report.strip():
            raise ValueError("The Writer returned an empty report.")

        for round_number in (1, 2):
            print(f"Review round {round_number}...")
            feedback = reviewer.run(f"{writer_prompt}\n\nDraft:\n{report}")
            if not feedback or not feedback.strip():
                raise ValueError("The Reviewer returned an empty reply.")

            if feedback.strip() == "APPROVED":
                print("Reviewer approved the report.")
                return report, True

            print("Revising report...")
            report = writer.run(
                f"{writer_prompt}\n\nDraft:\n{report}\n\n"
                f"Reviewer feedback:\n{feedback}\n\n"
                "Revise the draft to address the feedback."
            )
            if not report or not report.strip():
                raise ValueError("The Writer returned an empty revision.")

            if round_number == 2:
                print("Review limit reached. Saving the latest revision without approval.")
    return report, False


def main():
    if len(sys.argv) != 2 or not sys.argv[1].strip():
        raise SystemExit('Usage: python main.py "Your research topic"')

    report, _ = generate_report(sys.argv[1].strip())
    report_path = Path(__file__).resolve().parent / "report.md"
    report_path.write_text(report, encoding="utf-8")
    print(f"Saved {report_path}")


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(str(error))
    except errors.APIError as error:
        raise SystemExit(f"Gemini request failed ({error.code}): {error.message}")
