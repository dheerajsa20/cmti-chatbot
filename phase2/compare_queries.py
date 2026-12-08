"""Runs the 10 comparison queries (queries.csv) on the Phase 2 bot, and optionally on the Phase 1 bot,
and saves both answers and response times for the report's tables.

    python phase2/compare_queries.py            Phase 2 only (offline)
    python phase2/compare_queries.py --phase1   also Phase 1 (needs the Phase 1 setup and API key in .env)

A query with | is several turns in one conversation: "Am I eligible?|diploma|1" sends the question,
then answers the bot's follow-up questions with "diploma" and "1". The last reply is recorded.

Output: phase2/results/comparison.csv with empty "phase1_correct", "phase2_correct" and "better"
columns. Fill those in yourselves by comparing each answer with correct_answer.
"""
import csv
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dialogue  # noqa: E402

QUERIES = HERE / 'queries.csv'
OUT = HERE / 'results' / 'comparison.csv'


def ask_phase2(turns):
    session = dialogue.Session()
    start = time.perf_counter()
    answers = [dialogue.reply(session, t) for t in turns]
    return answers[-1], (time.perf_counter() - start) / len(turns)


def make_phase1():
    sys.path.insert(0, str(HERE.parent))
    from app.llm import complete
    from app.prompt import build_messages

    def ask_phase1(turns):
        history, reply, total_ms = [], '', 0
        for t in turns:
            reply, latency_ms, _ = complete(build_messages(history, t))
            total_ms += latency_ms
            history += [{'role': 'user', 'content': t}, {'role': 'bot', 'content': reply}]
        return reply, total_ms / 1000 / len(turns)
    return ask_phase1


def main():
    with_phase1 = '--phase1' in sys.argv
    ask_phase1 = make_phase1() if with_phase1 else None
    rows = list(csv.DictReader(QUERIES.open(encoding='utf-8')))
    out = []
    for row in rows:
        turns = row['query'].split('|')
        a2, t2 = ask_phase2(turns)
        a1, t1 = ask_phase1(turns) if ask_phase1 else ('', '')
        out.append({**row, 'phase1_answer': a1, 'phase1_seconds': f'{t1:.3f}' if a1 else '',
                    'phase2_answer': a2, 'phase2_seconds': f'{t2:.4f}',
                    'phase1_correct': '', 'phase2_correct': '', 'better': ''})
        print(f"{row['no']:>2}. {row['query']}")
        if a1:
            print(f'    Phase 1 ({t1:.2f} s): ' + a1.replace('\n', ' ')[:300])
        print(f'    Phase 2 ({t2 * 1000:.1f} ms): ' + a2.replace('\n', ' ')[:300] + '\n')
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)
    times2 = [float(r['phase2_seconds']) for r in out]
    print(f'Phase 2 average response time: {sum(times2) / len(times2):.4f} s')
    if with_phase1:
        times1 = [float(r['phase1_seconds']) for r in out if r['phase1_seconds']]
        print(f'Phase 1 average response time: {sum(times1) / len(times1):.2f} s')
    print(f'Saved {OUT.relative_to(HERE.parent)}')


if __name__ == '__main__':
    main()
