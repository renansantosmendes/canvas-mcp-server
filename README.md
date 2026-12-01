# canvas-mcp-server

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![MCP](https://img.shields.io/badge/MCP-2.0.0-000000) ![FastAPI](https://img.shields.io/badge/FastAPI-0.141.1-009688?logo=fastapi&logoColor=white) ![httpx](https://img.shields.io/badge/httpx-0.29.0-2CA5E0) ![pytest](https://img.shields.io/badge/pytest-9.0.3-0A9EDC?logo=pytest&logoColor=white) ![Vercel](https://img.shields.io/badge/Vercel-deploy-000000?logo=vercel&logoColor=white)

<p align="center">
  <img src="assets/canvas-mcp-logo.png" alt="Canvas and MCP logos, unofficial project" width="520">
</p>

An [MCP](https://modelcontextprotocol.io) server that exposes the [Canvas LMS](https://www.instructure.com/canvas) REST API as tools.
An AI agent can read courses and modules, and, when you allow it, create modules in a course.

This is an unofficial project. It is not affiliated with Instructure.

## Features

- 42 tools for the Canvas API: 40 read-only tools covering courses, people, assignments, content, grading, settings, analytics, communication and the institution, plus two tools that create modules and quizzes with their questions.
- Streamable HTTP transport, served by FastAPI, ready to deploy on Vercel.
- Pagination through the `Link` header, so long lists are returned in full.
- Readable errors: a failed call returns `{"error": "..."}` instead of breaking the MCP session.
- The Canvas API key is read from the environment and is never printed or returned by a tool.

## Architecture

```mermaid
flowchart LR
    agent[MCP client or agent] -->|POST /mcp| vercel[Vercel function]
    vercel --> entry[api/index.py loads the app]
    entry --> server[FastAPI and FastMCP server]
    server --> tools[Tools]
    tools --> client[Canvas client]
    client -->|HTTPS with bearer token| canvas[Canvas REST API]
```

A tool call follows the same path on every request:

```mermaid
sequenceDiagram
    autonumber
    participant A as Agent
    participant S as MCP server
    participant T as Tool function
    participant C as Canvas client
    participant API as Canvas API
    A->>S: tools/call list_courses
    S->>T: run the tool
    T->>C: get_all on /api/v1/courses
    C->>API: GET with bearer token
    API-->>C: page of courses and a Link header
    C->>API: GET next page, while there is one
    API-->>C: last page
    C-->>T: all courses
    T-->>S: list of summaries
    S-->>A: result
```

Project layout:

- `api/index.py`: Vercel entry point. It adds `src/` to the import path and exposes the app.
- `src/canvas_mcp/server.py`: creates the FastMCP server, registers the tools and mounts the app.
- `src/canvas_mcp/tools/`: the tools, grouped by Canvas area. Each tool returns a summary or an error result.
- `src/canvas_mcp/canvas/`: the HTTP client and the error types. This is the only code that talks to Canvas.
- `src/canvas_mcp/config.py`: reads the settings from the environment.
- `tests/`: unit tests with mocked HTTP. They never call Canvas.

## Tools

The server exposes 42 tools. Forty are read-only, and two write to Canvas: `create_module` and `create_quiz`. The full reference,
with arguments and descriptions, is in [docs/tools.md](docs/tools.md).

| Area | Read tools | Write tools |
| --- | --- | --- |
| Courses | `list_courses`, `get_course` | none |
| Your account | `get_my_account`, `get_my_profile`, `list_my_courses`, `list_my_favorite_courses`, `list_my_todo_items`, `list_my_upcoming_events`, `list_my_missing_submissions`, `list_my_activity_stream`, `list_my_files` | none |
| People and groups | `list_course_users`, `list_enrollments`, `list_sections`, `list_groups` | none |
| Assignments | `list_assignments`, `list_assignment_groups` | none |
| Modules | `list_modules` | `create_module` |
| Quizzes | none | `create_quiz` |
| Content | `list_pages`, `list_course_files`, `list_discussion_topics` | none |
| Assessment and grading | `list_quizzes`, `list_rubrics`, `list_outcome_groups`, `get_outcome_results`, `list_custom_gradebook_columns`, `get_late_policy` | none |
| Course settings | `list_course_tabs`, `get_course_settings`, `list_course_features`, `list_external_tools`, `list_content_migrations`, `list_collaborations` | none |
| Analytics | `get_course_activity`, `get_assignment_analytics` | none |
| Communication and calendar | `list_conversations`, `list_calendar_events`, `list_planner_items` | none |
| Institution | `list_terms`, `list_account_outcome_groups` | none |

`create_module` and `create_quiz` change a live course. Confirm the course id, the names, the questions
and the publication flag before calling them. Both default to drafts that students cannot see.

### Creating a quiz

`create_quiz` creates a quiz, its questions and, optionally, its place in a module. It sends each
question to Canvas one by one. Here is an example of the arguments:

```json
{
  "course_id": 271855,
  "title": "Quiz 01 - Introduction to LangChain",
  "questions": [
    {
      "type": "multiple_choice",
      "name": "Purpose",
      "text": "What is the main goal of LangChain?",
      "points": 5,
      "answers": [
        {"text": "Train a model from scratch", "correct": false},
        {"text": "Build applications with LLMs", "correct": true}
      ]
    },
    {"type": "true_false", "text": "A Runnable can be piped with |.", "points": 4, "is_true": true},
    {"type": "essay", "text": "Explain why separating prompts and models helps maintenance.", "points": 6}
  ],
  "options": {
    "graded": true,
    "published": false,
    "module_id": 1393722,
    "due_at": "2026-12-07T23:59:00-03:00",
    "lock_at": "2026-12-08T23:59:00-03:00"
  }
}
```

- Options are optional. The quiz is a graded draft unless `published` is `true`.
- Multiple choice questions need at least two answers, and exactly one must be `correct`.
- Essay questions are graded by hand in Canvas.
- Dates use ISO 8601 with a time zone offset.
- If a question fails after the quiz was created, the result includes the quiz id so you can review the draft.

Some list tools return a lot of data. `list_account_outcome_groups` can return more than a thousand
items for a large institution, and `list_course_files` and `get_course_activity` can return hundreds.
Ask for a specific course or account when you can.

## Configuration

Both variables are required. The server has no default Canvas instance.

| Variable | Required | Description |
| --- | --- | --- |
| `CANVAS_BASE_URL` | yes | Base URL of your Canvas instance, for example `https://school.instructure.com`. |
| `CANVAS_API_KEY` | yes | Canvas API access token. It is sent as a bearer token and is never printed or returned. |

Copy `.env.example` to `.env` for local development. On Vercel, set the same variables in the
project settings. Never commit `.env`; it is listed in `.gitignore` and `.vercelignore`.

## Local development

Requirements: Python 3.13 and [uv](https://docs.astral.sh/uv/).

```bash
uv venv .venv
uv pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env   # then fill in CANVAS_BASE_URL and CANVAS_API_KEY
PYTHONPATH=src python -m uvicorn canvas_mcp.server:app --port 8000
```

## Tests and quality checks

```bash
python -m pytest
python -m pylint src api tests
python -m bandit -r src api -ll -s B104
python -m pip_audit -r requirements.txt
```

The unit tests use `httpx.MockTransport`, so they run without network access. The coverage gate
requires at least 80%.

## Continuous integration

The workflow in `.github/workflows/ci.yml` runs on every push and pull request. It checks:

1. **Project structure:** required files, ignored secrets, Vercel configuration, pinned
   dependencies and a test file for every tool module.
2. **Lint:** pylint on `src`, `api` and `tests`.
3. **Unit tests:** pytest with a coverage gate of 80%.
4. **Security:** bandit, pip-audit and gitleaks on the full git history.

Bandit skips rule B104 on purpose. The server binds to `0.0.0.0` because the FastMCP host check
rejects the public Vercel host otherwise. On Vercel, the platform controls the network, so the
bind address is not exposed.

## Deployment on Vercel

`vercel.json` runs `api/index.py` as a function with a 60-second limit, includes `src/**` in the
bundle and rewrites every request to that function. The server runs with `stateless_http=True`,
so it keeps no session between calls.

Set `CANVAS_BASE_URL` and `CANVAS_API_KEY` in the Vercel project settings before the first deploy.

## Security notes

- The API key only lives in the environment. It is not logged, not returned by tools and not
  included in error messages.
- Failed calls return the Canvas error message without the request headers.
- Write tools are named and documented as write operations.
