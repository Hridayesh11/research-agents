# Research and Report Assistant

Give the assistant a topic and it saves a Markdown report to `report.md`.

The Planner breaks the topic into three or four questions. The Researcher
answers each one. The Writer drafts a report from the combined notes. The
Reviewer compares the draft with those notes and can request revisions.
The program allows up to two review rounds. If neither round approves the
draft, it saves the latest revision and says that it was saved without approval.

## Setup on Windows

Use Python 3.12 and open Command Prompt in the project folder.

```cmd
python -m venv venv
venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

Create a `.env` file beside `main.py` with this line:

```dotenv
GEMINI_API_KEY=your_key_here
```

Replace `your_key_here` with a key from a Free Tier project in Google AI
Studio. Keep the key private. `.gitignore` excludes `.env` and `venv/`.

## Run

```cmd
python main.py "Impact of AI on farming"
```

Open `report.md` to read the result. Each successful run replaces the
previous report.

## Run in a browser

With the virtual environment active, start the local server:

```cmd
python web.py
```

Open http://127.0.0.1:8765, enter a topic, and select **Generate report**.
The report appears on the page and can be downloaded as Markdown. Press
`Ctrl+C` in Command Prompt to stop the server.

## Deploy on Render

Create a Python Web Service from this repository's `main` branch. Set the build
command to `pip install -r requirements.txt` and the start command to
`python web.py`. Set `PYTHON_VERSION` to `3.12.10` and add
`GEMINI_API_KEY` in the service's environment settings. Render provides
`PORT` automatically. Open the service URL and submit a test topic.

Anyone with access to the deployed page can generate reports using the
server's Gemini quota.

## Research limitations

The Researcher uses Gemini's existing knowledge. Live Google Search
grounding was unavailable to the Free Tier project used for this build.
Verify important claims against independent sources before relying on them.
