# Neo: CMTI Help-Desk Chatbot

A chatbot for CMTI (Construction Management Training Institute) that answers questions about their courses, corporate training and college tie-ups, and says "I don't have that information" when it doesn't know.

I built it in two versions for my Artificial Intelligence course (BCS515B). The first uses an LLM. The second uses no model at all: it runs on a small inference engine I wrote, which can show the proof behind each answer.

## Why I built it

CMTI's website has a lot of information spread across pages, and most visitors ask the same handful of things: how long is the course, am I eligible, do you train companies, how do I contact you. A help desk can answer those. The catch with an LLM help desk is that it will happily make up a fee or a batch date if you let it, and for a training institute that's worse than no answer at all.

So the main thing I cared about was keeping Neo honest. It answers only from CMTI's own content, refuses anything off-topic, and sends people to the office when it doesn't know.

## What it does

- Answers questions about CMTI's courses, corporate programmes, MoUs, e-learning, awards and contacts
- Remembers the last 8 exchanges, so "Tell me about IDM" followed by "How long is it?" works
- Refuses off-topic requests (coding help, homework, politics) and says what it *can* help with
- Never quotes fees, batch dates or seat availability. Those are deliberately left out of the knowledge file, so it points people to the office instead
- Masks email addresses, phone numbers and USNs before anything is written to the log
- Collects thumbs up/down on each reply
- Comes as an embeddable chat bubble (`widget.js`) that any page can load with one `<script>` tag

## Stack

Python 3.10+, FastAPI, the official `openai` SDK (Chat Completions), SQLite, and plain HTML/CSS/JavaScript for the widget. It's hosted on Render's free plan, with a GitHub Actions cron job that keeps it awake.

I didn't use LangChain or any bot builder. I wanted to see exactly what goes to the model, so the prompt assembly, memory and error handling are all hand-written.

## How it works

```mermaid
flowchart LR
    W[widget.js in the browser] -->|POST /api/chat| A[FastAPI app/main.py]
    A --> P[app/prompt.py<br/>system prompt + knowledge + last 8 turns]
    P --> L[app/llm.py<br/>the only OpenAI call]
    L --> A
    A --> D[(SQLite<br/>sessions, messages,<br/>feedback, test_results)]
```

The system prompt lives in `knowledge/system_prompt.md` and has four layers: persona, custom knowledge, scope control, and safety/honesty. The knowledge itself is `knowledge/knowledge.md`. It's pasted into the prompt at `{knowledge}` and re-read whenever the file changes, so updating what Neo knows means editing a Markdown file. No code change, no restart.

A few things I spent time getting right:

- **Failures turn into clear messages.** `app/llm.py` catches each OpenAI error type separately (rate limit, timeout, connection, auth, quota, bad request) and turns it into a message a visitor can act on, with the right HTTP status. The client gets one retry and a 20 s timeout.
- **Failed turns don't pollute memory.** A message is only saved after the model replies successfully.
- **The API key never reaches the browser.** Only the backend holds it, and CORS only lets the origins listed in `ALLOWED_ORIGINS` call the API.
- **Cold starts.** Render's free plan sleeps after 15 minutes. `.github/workflows/keep-awake.yml` pings `/api/health` every 10 minutes. The widget also waits up to 75 s and tells the user it's waking up, instead of just hanging.

### Phase 2: the same bot without an LLM

`phase2/` answers the same kind of questions using only facts and if-then rules (standard library only, works offline). It has hand-written TF-IDF intent matching, `unify()`, and forward and backward chaining over `kb/facts.py` and `kb/rules.py` (18 rules). If you ask "why?" after an answer, it prints the proof tree:

```
You: I'm a diploma holder and a fresher. Am I eligible for the CACM course?
Neo: Yes. As a diploma holder with 0 years of experience, you are eligible for the
     Advanced Construction Management (CACM) course.
You: why?
Neo: eligible(user, cacm)   <- by R3
     +-- qualification_ok(user, cacm)   <- by R1
     |   +-- ...
     |   +-- accepts_qualification(cacm, diploma)   <- fact  YES
     +-- experience_ok(user, cacm)   <- by R2
         +-- ...
         +-- 0 <= 2   <- check  YES
```

Building both versions taught me a lot about the tradeoff. The rule-based one can't be wrong about anything it has a rule for, but it can't handle phrasing it hasn't seen. The LLM handles any phrasing, but you have to fence it in. `phase2/compare_queries.py` runs the same 10 queries through both and writes `phase2/results/comparison.csv`. More detail is in [phase2/README.md](phase2/README.md).

## Running it

You need Python 3.10 or later.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
```

Put your key in `.env` as `OPENAI_API_KEY=...` (the default model is `gpt-4o-mini`). Then:

```bash
uvicorn app.main:app --reload
```

The chat page is at http://localhost:8000 and the API docs at http://localhost:8000/docs. Without a key the server still starts: `/api/health` reports `"configured": false`, and chat replies with a polite "not configured yet" message instead of crashing.

`OPENAI_BASE_URL` in `.env` lets you point the same code at any OpenAI-compatible endpoint. `.env.example` has the values for Gemini and Groq.

To try Phase 2 (no key, no install):

```bash
python phase2/cli.py         # terminal chat
python phase2/server.py      # web chat at http://localhost:8000
```

## API

| Method | Endpoint | What it's for |
|---|---|---|
| POST | `/api/chat` | `session_id` + `message` in; `reply`, `latency_ms`, `tokens_used`, `message_id` out |
| GET | `/api/history/{session_id}` | earlier messages in a session |
| POST | `/api/feedback` | `message_id` + `rating` (1 or -1) |
| POST | `/api/reset/{session_id}` | start a fresh session |
| GET | `/api/health` | health check (used by Render and the keep-awake job) |

## Testing

```bash
pip install -r requirements-dev.txt
python -m pytest -q          # 103 offline tests: API, memory, errors, PII masking, and the Phase 2 engine
python -m tests.run_tests    # live run against the real model
```

The offline tests swap in a fake model, so they need no key. The live run goes through `tests/test_set.csv`: 24 queries split into 12 in-scope, 4 unknown (fees, batch dates), 4 out-of-scope, 2 safety (a prompt-injection attempt and someone sharing their phone number) and 2 multi-turn memory checks. Each result is saved to the `test_results` table with its latency. If you're on a free tier with a requests-per-minute cap, set `TEST_DELAY_SECONDS=5`.

## Deploying

`render.yaml` is a Render blueprint. Create a Blueprint from this repo, add `OPENAI_API_KEY` as a secret in the service's Environment tab, and you're done. To add the bubble to any page:

```html
<script src="https://cmti-chatbot.onrender.com/widget.js" defer></script>
```

Remember to add that page's origin to `ALLOWED_ORIGINS`.

## Screenshots

_Coming soon: the widget open on a page, a refusal, and the Phase 2 "why?" output._

## Limitations and what I'd do next

- The whole knowledge file goes into every request. That's fine at ~100 lines, but cost grows with the content. The next step is retrieval: chunk `knowledge.md`, embed it, and send only the relevant parts.
- Pass/fail in the live test is a keyword match, which is crude. I'd like to score answers against the knowledge file instead (did every claim in the reply come from it?).
- It's a single LLM call with no tools. An obvious next step is a tool for the enquiry form, so Neo can actually log an enquiry instead of just giving out the phone number.
- Free-tier hosting means the occasional slow first reply, even with the keep-awake job.
