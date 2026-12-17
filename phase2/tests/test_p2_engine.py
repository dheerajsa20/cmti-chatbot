"""Inference engine and rules. Run from the repo root: python -m pytest phase2/tests -q"""
import dialogue
from engine import backward_chain, forward_chain, unify
from kb import FACTS, RULES

USER = [('qualification', 'user', 'diploma'), ('experience', 'user', 1)]


def test_unify_examples():
    assert unify(('eligible', '?x', 'cacm'), ('eligible', 'user', 'cacm'), {}) == {'?x': 'user'}
    assert unify(('mode', '?c', 'online'), ('mode', 'idm', 'online'), {'?c': 'idm'}) == {'?c': 'idm'}
    assert unify(('mode', '?c', 'online'), ('mode', 'idm', 'online'), {'?c': 'cacm'}) is None
    assert unify(('course', '?c'), ('course', 'cacm', 'x'), {}) is None
    assert unify('?a', 'cacm', {'?a': '?b', '?b': 'cacm'}) == {'?a': '?b', '?b': 'cacm'}
    assert unify(('x',), ('x',), None) is None


def test_at_least_15_rules():
    assert len(RULES) >= 15


def test_backward_yes_with_proof():
    results = backward_chain(('eligible', 'user', 'cacm'), FACTS + USER, RULES)
    assert results
    proof = results[0][1]
    assert proof['via'] == 'R3' and [c['via'] for c in proof['children']] == ['R1', 'R2']


def test_backward_no_when_too_experienced():
    facts = FACTS + [('qualification', 'user', 'graduate'), ('experience', 'user', 5)]
    assert backward_chain(('eligible', 'user', 'idm'), facts, RULES) == []


def test_backward_variable_gives_every_answer():
    results = backward_chain(('eligible', 'user', '?c'), FACTS + USER, RULES)
    assert sorted({t['?c'] for t, _ in results}) == ['cacm', 'idm']


def test_corporate_programmes_by_experience():
    def prog(*facts):
        return {t['?p'] for t, _ in backward_chain(('recommended_programme', 'staff', '?p'), FACTS + list(facts), RULES)}
    assert prog(('staff_experience', 'staff', 0), ('staff_qualification', 'staff', 'diploma')) == {'det'}
    assert prog(('staff_experience', 'staff', 0), ('staff_qualification', 'staff', 'postgraduate')) == {'get'}
    assert prog(('staff_experience', 'staff', 8)) == {'middle_management_workshop'}
    assert prog(('staff_experience', 'staff', 15)) == {'senior_manager_workshop'}
    assert prog(('staff_experience', 'staff', 2)) == set()


def test_forward_chain_levels():
    facts = FACTS + USER + [('interest', 'user', 'site_execution')]
    known, trace = forward_chain(facts, RULES)
    assert ('suitable_course', 'user', 'cacm') in known
    level = {s['fact']: s['level'] for s in trace}
    assert level[('qualification_ok', 'user', 'cacm')] == 1
    assert level[('eligible', 'user', 'cacm')] == 2
    assert level[('suitable_course', 'user', 'cacm')] == 3


def test_forward_and_backward_agree():
    facts = FACTS + USER
    known, _ = forward_chain(facts, RULES)
    for c in ('cacm', 'idm'):
        assert (('eligible', 'user', c) in known) == bool(backward_chain(('eligible', 'user', c), facts, RULES))


def test_full_conversation_with_why():
    s = dialogue.Session()
    dialogue.reply(s, 'Am I eligible for the CACM course?')
    dialogue.reply(s, 'diploma')
    assert dialogue.reply(s, '1').startswith('Yes.')
    assert 'by R3' in dialogue.reply(s, 'why?')
    assert dialogue.reply(s, 'I have 5 years experience, can I join IDM?').startswith('No.')
    assert 'NO   experience_ok(user, idm)' in dialogue.reply(s, 'why')
