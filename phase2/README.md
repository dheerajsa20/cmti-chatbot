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
| `unify()`, `forward_chain()`, `backward_chain()` | Done (`engine.py`) |
| Domain rules | Done: 18 rules (`kb/rules.py`) |
| Phase 2 answers to the 10 queries | Done: 10/10 correct (`python phase2/compare_queries.py`) |
| Phase 1 answers to the 10 queries | **To do**: run `python phase2/compare_queries.py --phase1` with the Phase 1 API key |
| Report | Draft in `phase2/docs/`; add names, USNs and the Phase 1 results |

## Submission checklist (due Friday 17 December 2026)
- [ ] GitHub link on the report's first page; repository public or shared with the faculty
- [ ] Resolution (proof by contradiction) tree for 3 queries (at least one YES, one NO): CNF clauses, negated query, steps
- [ ] Forward and backward chaining trees for the same 3 queries, with substitutions such as {x/user}
- [ ] Comparison table (Phase 1 vs Phase 2) and the half page on when to use each and how to combine them
- [ ] 10 queries with answers from both bots (`compare_queries.py`), marked Correct/Wrong, "Better" column filled
- [ ] AI-use declaration and both team members' names and USNs

### AI-use declaration (facts for your report)
AI assistance (Claude) was used for the whole Phase 2 implementation: the folder structure, terminal and web
interfaces, the query runner, intent recognition, the dialogue and explanation code, converting `knowledge.md`
into facts, the inference engine (`unify`, `forward_chain`, `backward_chain`), the 18 domain rules, the tests,
the 10 test queries and a first draft of the comparison. Writing the engine, rules and comparison with AI was
done after the class was told: "Ma'am has clarified that you are allowed to use AI tools for assistance in the
Phase 2 AI Chatbot project, including writing the unify(), forward_chain() and backward_chain() functions,
preparing domain rules, and drafting the comparison between Phase 1 and Phase 2 chatbots." The team checked the
facts and rules against knowledge.md and must be able to explain all of the code at the viva.
