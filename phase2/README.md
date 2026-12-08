# Phase 2: Neo without an AI API (rule-based, offline)

The Phase 1 CMTI help-desk chatbot (repo root) gets its answers from an LLM API. This Phase 2 version answers
only from **facts and if-then rules**, using its own inference engine. It works with the internet switched off,
never invents an answer, and explains every answer when the user asks **"why?"**.

No AI API, no AI model and no chatbot framework is used. Everything is plain Python 3.10+ (standard library only).

## Run it
From the repository root:

```bash
python phase2/cli.py                  # chat in the terminal
python phase2/server.py               # web chat at http://localhost:8000 (offline, no install needed)
python phase2/compare_queries.py      # the 10 comparison queries -> phase2/results/comparison.csv
python -m pytest phase2/tests -q      # tests (pip install pytest)
```

`python phase2/compare_queries.py --phase1` also asks the Phase 1 bot the same queries, for the comparison table.
This needs the Phase 1 setup from the main README (`pip install -r requirements.txt` and the API key in `.env`).

## How it works (the four parts)

```
user text ─▶ intents.py ─▶ dialogue.py ──── goal, e.g. eligible(user, cacm) ───▶ engine.py
             intent +       memory, follow-up                                    backward_chain / forward_chain
             details        questions                                            over kb/facts.py + kb/rules.py
                               ◀──────────── substitutions + proof tree ───────────────┘
                               └─▶ explain.py prints the proof when the user asks "why?"
```

| Part | File | What it does |
|---|---|---|
| 1. Intent recognition | `intents.py` | Hand-written TF-IDF + cosine similarity against example questions per intent; regular expressions for clear cases ("why?", greetings, eligibility) and for details (course, qualification, years of experience, interest, topic). Below a similarity of 0.30 the question counts as out of scope. |
| 2. Knowledge base | `kb/facts.py`, `kb/rules.py` | Facts converted from `knowledge/knowledge.md` as tuples, e.g. `('duration_months', 'cacm', 3)`. Rules with variables, e.g. `Rule('R1', head=..., body=[...])`. |
| 3. Inference engine | `engine.py` | `unify()`, `forward_chain()`, `backward_chain()`. |
| 4. Dialogue and explanation | `dialogue.py`, `explain.py` | Remembers the user's details and the last course mentioned, asks for missing details, and answers "why?" with the proof tree (or, for a NO, the condition that failed). |

### What the dialogue adds as facts
When the user gives details, they become facts about the constant `user` (or `staff` for a company's question):
`qualification(user, diploma)`, `experience(user, 1)`, `interest(user, modular)`, `staff_experience(staff, 8)`.

### Intents
| Kind | Intents |
|---|---|
| Answered from facts | about_cmti, founder, leadership, mentor, course_list, course_details, course_duration, course_modes, course_software, idm_alumni, corporate_topics, corporate_services, workmen_training, clients, mou_benefits, partner_colleges, elearning, webinar, awards, associations, contact, address |
| Answered by rules (backward chaining) | eligibility (asks qualification, experience), recommend_course (asks interest), corporate_programme (asks staff experience, and qualification for freshers), unpublished_info (fees, batch dates, timings, seats) |
| Answered by forward chaining | my_options ("what are my options?"): everything the rules conclude about the user |
| Conversation | greeting, thanks, goodbye, why, reset |
| Honest fallbacks | not_in_kb (salary, hostel, job guarantee: says it doesn't know and gives the contact), out_of_scope (declines) |

## Status

| Item | Status |
|---|---|
| Folder structure, terminal and web chat, query runner | Done |
| Intent recognition (55 test wordings pass) | Done |
| Facts from `knowledge.md` | Done. **Check every fact against knowledge.md.** |
| Dialogue: memory, follow-up questions, "why?" | Done (tested without an engine) |
| `unify()`, `forward_chain()`, `backward_chain()` | **To do: team's own work** (`engine.py` has the required inputs and outputs) |
| At least 15 domain rules | **To do: team's own work** (`kb/rules.py` lists the goal heads the dialogue asks for) |
| 10-query table, proof trees, comparison, report | **To do** |

Until the engine and rules are written the bot says so honestly ("My inference engine is not finished yet" /
"I don't have a rule that answers this yet") instead of answering.

If the faculty's starter code has its own engine file or layout, write your functions there and point
`dialogue.py` at it (`import engine` near the top), keeping the inputs and outputs described in `engine.py`.

## Submission checklist (due Friday 17 December 2026)
- [ ] GitHub link on the report's first page; repository public or shared with the faculty
- [ ] Resolution (proof by contradiction) tree for 3 queries (at least one YES, one NO): CNF clauses, negated query, steps
- [ ] Forward and backward chaining trees for the same 3 queries, with substitutions such as {x/user}
- [ ] Comparison table (Phase 1 vs Phase 2) and the half page on when to use each and how to combine them
- [ ] 10 queries with answers from both bots (`compare_queries.py`), marked Correct/Wrong, "Better" column filled
- [ ] AI-use declaration and both team members' names and USNs

### AI-use declaration (facts for your report)
AI assistance (Claude) was used for: the folder structure, terminal and web interfaces, the query runner,
intent recognition, the dialogue and explanation code, converting `knowledge.md` into facts (checked by the team),
the tests and suggesting the 10 test queries. The inference engine (`unify`, `forward_chain`, `backward_chain`),
the domain rules and the comparison are the team's own work.
