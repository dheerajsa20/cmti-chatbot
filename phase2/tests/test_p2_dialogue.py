"""Dialogue: follow-up questions, memory and honest fallbacks. These tests need no inference engine,
so they pass before engine.py is written. Run from the repo root: python -m pytest phase2/tests -q"""
import dialogue
from dialogue import QUESTIONS, Session, reply


def test_asks_for_missing_details_one_at_a_time():
    s = Session()
    assert reply(s, 'Am I eligible for the CACM course?') == QUESTIONS['qualification']
    assert reply(s, 'B.Tech') == QUESTIONS['experience']
    reply(s, '1')
    assert s.details == {'course': 'cacm', 'qualification': 'graduate', 'experience': 1}
    assert s.pending is None


def test_details_given_up_front_are_not_asked_again():
    s = Session()
    out = reply(s, "I'm a diploma holder and a fresher, am I eligible for IDM?")
    assert out not in QUESTIONS.values()
    assert s.details['qualification'] == 'diploma' and s.details['experience'] == 0


def test_course_question_without_course_asks_which():
    s = Session()
    assert reply(s, 'How long is the course?') == QUESTIONS['course']
    assert s.pending == {'intent': 'course_duration', 'slot': 'course'}


def test_follow_up_remembers_last_course():
    s = Session()
    reply(s, 'Tell me about the IDM course.')
    reply(s, 'How long is it?')
    assert s.pending is None and s.details['course'] == 'idm'


def test_unclear_answer_repeats_the_question():
    s = Session()
    reply(s, 'Which course should I take?')
    assert reply(s, 'hmm not sure') == "Sorry, I didn't catch that. " + QUESTIONS['interest']


def test_new_question_abandons_the_follow_up():
    s = Session()
    reply(s, 'Am I eligible for the CACM course?')
    out = reply(s, 'What is the CMTI office address?')
    assert s.pending is None and out != QUESTIONS['qualification']


def test_staff_experience_is_kept_apart_from_the_users():
    s = Session()
    assert reply(s, 'Which programme suits my staff?') == QUESTIONS['staff_experience']
    assert reply(s, '0') == QUESTIONS['staff_qualification']
    reply(s, 'graduates')
    assert s.details == {'staff_experience': 0, 'staff_qualification': 'graduate'}


def test_user_facts_are_added_for_the_engine():
    s = Session()
    s.details.update(qualification='diploma', experience=2, course='cacm')
    _, extra = s.facts()
    assert extra == [('qualification', 'user', 'diploma'), ('experience', 'user', 2)]


def test_out_of_scope_and_unknown_never_guess():
    s = Session()
    assert 'outside what I can help with' in reply(s, 'What is the capital of France?')
    assert "I don't have that information" in reply(s, 'Is there a hostel for students?')


def test_rule_question_without_a_matching_rule_says_so(monkeypatch):
    monkeypatch.setattr(dialogue, 'RULES', [])
    s = Session()
    out = reply(s, "I'm a graduate with 1 year experience. Am I eligible for CACM?")
    assert "I don't have a rule" in out


def test_why_before_any_answer():
    assert 'Ask me a question first' in reply(Session(), 'why?')


def test_reset_forgets_details():
    s = Session()
    reply(s, 'I am a diploma holder, am I eligible for IDM?')
    reply(s, 'reset')
    assert s.details == {} and s.pending is None
