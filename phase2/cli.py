"""Chat with the Phase 2 bot in the terminal (offline, no API):  python phase2/cli.py

Commands: "why?" explains the last answer, "reset" forgets your details, "quit" exits.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dialogue  # noqa: E402


def main():
    session = dialogue.Session()
    print("Neo (offline, rule-based). Ask about CMTI courses, training, MoUs, e-learning or contacts.")
    print('Type "why?" after an answer to see the proof, "reset" to start over, "quit" to exit.\n')
    while True:
        try:
            text = input('You: ').strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if text.lower() in ('quit', 'exit'):
            break
        if text:
            answer = dialogue.reply(session, text)
            # ``` marks a proof tree for the web page; the terminal shows it as it is.
            print('Neo:', '\n'.join(line for line in answer.split('\n') if line.strip() != '```'), '\n')


if __name__ == '__main__':
    main()
