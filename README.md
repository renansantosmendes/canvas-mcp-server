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

Every caller can use its own Canvas instance and key. Send them as HTTP headers with each request
to `/mcp`:

| Header | Required | Description |
| --- | --- | --- |
| `X-Canvas-Base-URL` | with the key | Canvas instance, for example `https://school.instructure.com`. Must use HTTPS and an allowed host. |
| `X-Canvas-API-Key` | with the URL | Canvas API access token. It is used only for that request and is never logged or returned. |

Send both headers or neither. Without them, the server uses its own settings from the environment.
A request with only one header, a blank key, or a host that is not allowed gets an HTTP 400 response
before any tool runs.

Example configuration for an MCP client that supports headers:

```json
{
  "mcpServers": {
    "canvas": {
      "url": "https://your-deployment.vercel.app/mcp",
      "headers": {
        "X-Canvas-Base-URL": "https://pucminas.instructure.com",
        "X-Canvas-API-Key": "<your Canvas API key>"
      }
    }
  }
}
```

Server settings, used when a request sends no Canvas headers:

| Variable | Required | Description |
| --- | --- | --- |
| `CANVAS_BASE_URL` | only without headers | Default Canvas instance. |
| `CANVAS_API_KEY` | only without headers | Default Canvas API key. |
| `CANVAS_ALLOWED_HOSTS` | no | Host suffixes that a caller's Canvas URL may end with, separated by commas. Default: `instructure.com`, which covers every `*.instructure.com` instance. |
| `LOG_LEVEL` | no | Log level: `DEBUG`, `INFO`, `WARNING` or `ERROR`. Default: `INFO`. |

Canvas instances on other domains must be added to `CANVAS_ALLOWED_HOSTS`, for example
`CANVAS_ALLOWED_HOSTS=instructure.com,school.edu.br`.

Copy `.env.example` to `.env` for local development. On Vercel, set the server settings in the project
settings if you want a default instance. Never commit `.env`; it is listed in `.gitignore` and
`.vercelignore`.

### Security rules for caller credentials

- The base URL must use HTTPS, name a host (not an IP address), and end with an allowed suffix.
  This stops the server from sending a key to an arbitrary address.
- The key is kept in memory for the length of the request and in a small cache of clients. It is
  never written to a log, never included in an error message, and hidden from `repr`.
- Each caller's key is used only for that caller's requests. Requests without headers never see
  another request's credentials.

## Logging

The server writes logs to standard output, which Vercel collects in its runtime logs. Set `LOG_LEVEL`
to choose how much is written.

| Level | What is logged |
| --- | --- |
| `INFO` | Each HTTP request (method, path, status, duration), each Canvas call (method, path without query
  string, status, duration), each tool call (name, duration), and each quiz or module created. |
| `WARNING` | Refused requests, failed Canvas calls and failed tools, with the error message. |
| `ERROR` | Canvas servers that could not be reached. |
| `DEBUG` | Where the credentials came from, the number of items each tool returned, and Canvas error details. |

Logs never contain the Canvas API key or the request headers. Query strings are left out of Canvas
paths, so search terms and other parameters are not written. The HTTP client library logs only
warnings and errors, so its own request logs are kept quiet.

## Local development

Requirements: Python 3.13 and [uv](https://docs.astral.sh/uv/).

```bash
uv venv .venv
uv pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env   # then fill in CANVAS_BASE_URL and CANVAS_API_KEY
PYTHONPATH=src python -m uvicorn canvas_mcp.server:app --port 8000
```

## Chat with the server from the terminal

`scripts/chat_canvas_agent.py` starts a deep agent that uses this server's tools, so you can talk to
your Canvas in plain language. It connects to the MCP server over HTTP, sends your Canvas instance and
key as headers, and keeps the conversation for the session.

The chat has its own environment, because `langchain-mcp-adapters` needs `mcp<2`, and the server uses
`mcp` 2.x:

```bash
uv venv .venv-chat
uv pip install -p .venv-chat -r scripts/requirements-chat.txt
.venv-chat/Scripts/python scripts/chat_canvas_agent.py    # Windows
# .venv-chat/bin/python scripts/chat_canvas_agent.py      # macOS and Linux
```

The script reads these variables from the environment or from a `.env` file, and never prints them:

| Variable | Required | Description |
| --- | --- | --- |
| `CANVAS_BASE_URL` | yes | Your Canvas instance. |
| `CANVAS_API_KEY` | yes | Your Canvas API key. |
| `OPENAI_API_KEY` | yes | Key for the model, `gpt-4o-mini`. |
| `CANVAS_MCP_URL` | no | MCP server to use. Default: the production deployment. |

Type `exit` to leave. Quiz and module creation still ask for confirmation in the conversation, and both
create drafts unless you ask to publish.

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

The server needs no Canvas settings to deploy. Callers send their own instance and key in the headers. To
set a default instance for requests without headers, add `CANVAS_BASE_URL` and `CANVAS_API_KEY` in the Vercel
project settings, and `CANVAS_ALLOWED_HOSTS` if your Canvas is on another domain.

## Security notes

- The API key only lives in the environment. It is not logged, not returned by tools and not
  included in error messages.
- Failed calls return the Canvas error message without the request headers.
- Write tools are named and documented as write operations.
