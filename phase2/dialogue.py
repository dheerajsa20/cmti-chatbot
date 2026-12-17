"""Dialogue (Part 4): memory, follow-up questions and "Why?".

For every message:
  1. If the bot asked a follow-up question last turn, try to read the answer to it.
  2. Otherwise recognise the intent (intents.py) and pull out details (course, qualification, ...).
  3. Remember details the user gave (qualification, experience, interest, last course mentioned).
  4. If the intent needs a detail the bot does not know yet, ask for it and wait (a follow-up question).
  5. Ask the inference engine (engine.py) to prove the intent's goal(s) from the facts and rules,
     and turn the results into a sentence. Keep the proofs so "Why?" can show them.

The bot never answers from anywhere else: if the engine proves nothing, it says so.
"""

import engine
import explain
from intents import classify, extract_entities
from kb import FACTS, RULES, name

# --------------------------------------------------------------------------- follow-up questions
QUESTIONS = {
    'course': 'Which course do you mean: Advanced Construction Management (CACM) or Interior Design & Management (IDM)?',
    'qualification': 'What is your highest qualification: diploma, graduate (B.E./B.Tech/degree) or postgraduate?',
    'experience': 'How many years of work experience do you have? (Say 0 if you are a fresher.)',
    'interest': ('What interests you most: site execution, estimation (BOQ/BBS), quality and safety, '
                 'interior design or modular interiors?'),
    'topic': 'Which detail do you need: fees, batch start dates, class timings or seat availability?',
    'staff_experience': 'How many years of experience do the staff you want to train have?',
    'staff_qualification': 'Are these freshers diploma holders or graduates?',
}

# Which entity from extract_entities() fills each slot.
SLOT_SOURCE = {'staff_experience': 'experience', 'staff_qualification': 'qualification'}

# Slots stored as facts for the engine: slot -> (predicate, subject)
USER_FACTS = {
    'qualification': ('qualification', 'user'),
    'experience': ('experience', 'user'),
    'interest': ('interest', 'user'),
    'staff_experience': ('staff_experience', 'staff'),
    'staff_qualification': ('staff_qualification', 'staff'),
}

CONTACT = ('Phone ' + ' / '.join(f[2] for f in FACTS if f[0] == 'phone' and f[1] == 'cmti')
           + ', WhatsApp ' + next(f[2] for f in FACTS if f[0] == 'whatsapp')
           + ', email ' + next(f[2] for f in FACTS if f[0] == 'email'))

SCOPE = ('I can help with CMTI\'s certified courses (CACM and IDM), corporate and workmen training, '
         'college MoUs, e-learning, webinars and contact details.')
WHY_HINT = '\n(Ask "why?" to see how I worked this out.)'


def _vals(results, var):
    """Readable values of one variable across all solutions, without repeats, in order."""
    out = []
    for theta, _ in results:
        v = explain._apply(var, theta)
        if v not in out:
            out.append(v)
    return out


def _names(values):
    return ', '.join(name(v) for v in values)


# --------------------------------------------------------------------------- intents -> goals
# needs: slots that must be known first (list, or a function of the session's known details).
# goals: function(details) -> list of goal tuples.  say: function(details, results) -> answer text,
# where results is a list (one per goal) of [(theta, proof), ...] from backward_chain().
def _course_goals(*preds):
    return lambda d: [(p, d['course'], '?v') for p in preds]


INTENT_GOALS = {
    'about_cmti': dict(
        goals=lambda d: [('founded_in', 'cmti', '?v'), ('founder', 'cmti', '?v'), ('course', '?v'),
                         ('trainers_count', 'cmti', '?v'), ('partner_colleges_count', 'cmti', '?v'),
                         ('engineers_placed_count', 'cmti', '?v')],
        say=lambda d, r: (f"CMTI (Construction Management Training Institute) is a construction edtech institute founded in "
                          f"{_names(_vals(r[0], '?v'))} by {_names(_vals(r[1], '?v'))}. It runs certified courses "
                          f"({_names(_vals(r[2], '?v'))}), corporate and workmen training, college MoUs and e-learning, with "
                          f"{_names(_vals(r[3], '?v'))}+ practitioner trainers, {_names(_vals(r[4], '?v'))}+ partner colleges "
                          f"and {_names(_vals(r[5], '?v'))}+ engineers placed.")),
    'founder': dict(
        goals=lambda d: [('founder', 'cmti', '?v'), ('founded_in', 'cmti', '?v'), ('ceo', 'cmti', '?v')],
        say=lambda d, r: (f"CMTI was founded in {_names(_vals(r[1], '?v'))} by {_names(_vals(r[0], '?v'))}, "
                          f"who is also its CEO.")),
    'leadership': dict(
        goals=lambda d: [('ceo', 'cmti', '?v'), ('co_founder', 'cmti', '?v'),
                         ('corporate_training_partner', 'cmti', '?v'), ('quality_leader', 'cmti', '?v')],
        say=lambda d, r: (f"- Founder & CEO: {_names(_vals(r[0], '?v'))}\n"
                          f"- Co-founder & Head of Operations: {_names(_vals(r[1], '?v'))}\n"
                          f"- Partner for Corporate Training: {_names(_vals(r[2], '?v'))}\n"
                          f"- Collaboration Partner & Quality Leader: {_names(_vals(r[3], '?v'))}")),
    'mentor': dict(
        goals=lambda d: [('mentor', 'cmti', '?v')],
        say=lambda d, r: f"CMTI's mentor is {_names(_vals(r[0], '?v'))}."),
    'course_list': dict(
        goals=lambda d: [('course', '?v'), ('finishing_school_programme', '?v')],
        say=lambda d, r: (f"CMTI's certified courses are {_names(_vals(r[0], '?v'))}. The Finishing School also offers "
                          f"{_names(_vals(r[1], '?v'))}.")),
    'course_details': dict(
        needs=['course'],
        goals=_course_goals('duration_months', 'mode', 'course_area', 'teaches_software', 'includes'),
        say=lambda d, r: (f"The {name(d['course'])} course lasts {_names(_vals(r[0], '?v'))} months and runs "
                          f"{_names(_vals(r[1], '?v'))}. It covers {_names(_vals(r[2], '?v'))}, teaches "
                          f"{_names(_vals(r[3], '?v'))}, and includes {_names(_vals(r[4], '?v'))}.")),
    'course_duration': dict(
        needs=['course'], goals=_course_goals('duration_months'),
        say=lambda d, r: f"The {name(d['course'])} course lasts {_names(_vals(r[0], '?v'))} months."),
    'course_modes': dict(
        needs=['course'], goals=_course_goals('mode'),
        say=lambda d, r: f"The {name(d['course'])} course is offered {_names(_vals(r[0], '?v'))}."),
    'course_software': dict(
        needs=['course'], goals=_course_goals('teaches_software'),
        say=lambda d, r: f"The {name(d['course'])} course teaches {_names(_vals(r[0], '?v'))}."),
    'idm_alumni': dict(
        goals=lambda d: [('alumni_hired_by', 'idm', '?v')],
        say=lambda d, r: (f"Interior Design & Management (IDMTI) alumni have worked with {_names(_vals(r[0], '?v'))}, "
                          f"among 200+ interior firms.")),
    'corporate_topics': dict(
        goals=lambda d: [('training_topic', '?v')],
        say=lambda d, r: 'CMTI trains company teams in:\n' + '\n'.join(f'- {name(v)}' for v in _vals(r[0], '?v'))),
    'corporate_services': dict(
        goals=lambda d: [('corporate_service', '?v')],
        say=lambda d, r: f"For companies, CMTI offers {_names(_vals(r[0], '?v'))}."),
    'workmen_training': dict(
        goals=lambda d: [('workmen_trade', '?v'), ('certification_available', '?v')],
        say=lambda d, r: (f"Yes. CMTI trains site workmen in {_names(_vals(r[0], '?v'))}. Certification is available "
                          f"for {_names(_vals(r[1], '?v'))}.")),
    'clients': dict(
        goals=lambda d: [('client', '?v')],
        say=lambda d, r: f"CMTI's clients include {_names(_vals(r[0], '?v'))}."),
    'mou_benefits': dict(
        goals=lambda d: [('mou_benefit_student', '?v'), ('mou_benefit_college', '?v')],
        say=lambda d, r: (f"With an MoU, students get {_names(_vals(r[0], '?v'))}. The college gets "
                          f"{_names(_vals(r[1], '?v'))}.")),
    'partner_colleges': dict(
        goals=lambda d: [('partner_colleges_count', 'cmti', '?v'), ('partner_college', '?v')],
        say=lambda d, r: (f"CMTI partners with {_names(_vals(r[0], '?v'))}+ engineering colleges, including "
                          f"{_names(_vals(r[1], '?v'))}.")),
    'elearning': dict(
        goals=lambda d: [('course_count', 'civil_engg_connect', '?v'), ('url', 'civil_engg_connect', '?v'),
                         ('url', 'android_app', '?v')],
        say=lambda d, r: (f"CMTI Civil Engg Connect has {_names(_vals(r[0], '?v'))}+ self-paced courses with mock tests "
                          f"and e-certificates: {_names(_vals(r[1], '?v'))} (Android app: {_names(_vals(r[2], '?v'))}).")),
    'webinar': dict(
        goals=lambda d: [('webinar_day', 'webinar', '?v'), ('webinar_time', 'webinar', '?v'), ('free', 'webinar')],
        say=lambda d, r: (f"CMTI holds {'free ' if r[2] else ''}webinars every {_names(_vals(r[0], '?v'))} at "
                          f"{_names(_vals(r[1], '?v'))}, with a certificate of participation.")),
    'awards': dict(
        goals=lambda d: [('award', 'cmti', '?v', '?y'), ('certificate', 'cmti', '?v')],
        say=lambda d, r: f"CMTI received the {_names(_vals(r[0], '?v'))} and an {_names(_vals(r[1], '?v'))}."),
    'associations': dict(
        goals=lambda d: [('member_of', 'cmti', '?v')],
        say=lambda d, r: f"CMTI is a member of {_names(_vals(r[0], '?v'))}."),
    'contact': dict(
        goals=lambda d: [('phone', 'cmti', '?v'), ('whatsapp', 'cmti', '?v'), ('email', 'cmti', '?v')],
        say=lambda d, r: (f"You can reach CMTI on {' / '.join(_vals(r[0], '?v'))} (WhatsApp {_names(_vals(r[1], '?v'))}) "
                          f"or at {_names(_vals(r[2], '?v'))}. Replies usually come within one working day.")),
    'address': dict(
        goals=lambda d: [('address', 'cmti', '?v')],
        say=lambda d, r: f"CMTI's office: {_names(_vals(r[0], '?v'))}."),

    # ----- intents answered by YOUR RULES (heads described in kb/rules.py)
    'eligibility': dict(
        needs=['qualification', 'experience'], rule_based=True,
        goals=lambda d: [('eligible', 'user', d.get('course', '?c'))],
        say=None),                      # handled in _say_eligibility
    'recommend_course': dict(
        needs=['interest'], rule_based=True,
        goals=lambda d: [('recommended_course', 'user', '?c')],
        say=lambda d, r: (f"Based on your interest in {name(d['interest'])}, I recommend {_names(_vals(r[0], '?c'))}."
                          if r[0] else
                          f"None of CMTI's courses matches an interest in {name(d['interest'])} by my rules.")),
    'corporate_programme': dict(
        needs=lambda d: ['staff_experience'] + (['staff_qualification'] if d.get('staff_experience', 1) == 0 else []),
        rule_based=True,
        goals=lambda d: [('recommended_programme', 'staff', '?p')],
        say=lambda d, r: (f"For staff with {d['staff_experience']} years of experience, CMTI recommends the "
                          f"{_names(_vals(r[0], '?p'))}." if r[0] else
                          f"My rules don't give a programme for staff with {d['staff_experience']} years of experience.")),
    'unpublished_info': dict(
        needs=['topic'], rule_based=True,
        goals=lambda d: [('refer_to_office', d['topic'])],
        say=lambda d, r: (f"CMTI does not publish {name(d['topic'])}, so I can't tell you that. Please contact the "
                          f"CMTI office: {CONTACT}." if r[0] else None)),
}


# --------------------------------------------------------------------------- session
class Session:
    def __init__(self):
        self.details = {}         # slot -> value the user told us (qualification, experience, course, ...)
        self.pending = None       # {'intent': ..., 'slot': ...} while waiting for a follow-up answer
        self.explanation = None   # what "Why?" should show for the last answer
        self.history = []         # [(role, text)]

    def facts(self):
        """Knowledge base facts plus what the user told us, as facts about 'user' / 'staff'."""
        extra = [(pred, subj, self.details[slot]) for slot, (pred, subj) in USER_FACTS.items() if slot in self.details]
        return list(FACTS) + extra, extra


def reply(session, text):
    text = (text or '').strip()
    session.history.append(('user', text))
    answer = _reply(session, text) if text else 'Please type a question about CMTI.'
    session.history.append(('bot', answer))
    return answer


def _store(session, entities, intent):
    """Remember details. For a corporate question, experience/qualification describe the staff."""
    for key, value in entities.items():
        if intent == 'corporate_programme' and key in ('experience', 'qualification'):
            session.details['staff_' + key] = value
        else:
            session.details[key] = value


def _reply(session, text):
    # 1. A follow-up answer?
    if session.pending:
        slot = session.pending['slot']
        entities = extract_entities(text, expecting=SLOT_SOURCE.get(slot, slot))
        value = entities.get(SLOT_SOURCE.get(slot, slot))
        if value is not None:
            intent = session.pending['intent']
            session.pending = None
            _store(session, entities, intent)
            return _answer(session, intent)
        intent, confidence = classify(text)
        if intent in ('reset', 'goodbye') or (intent not in ('out_of_scope', 'why') and confidence >= 0.45):
            session.pending = None          # the user moved on to a new question
        else:
            return "Sorry, I didn't catch that. " + QUESTIONS[slot]

    # 2-3. Intent and details
    intent, _confidence = classify(text)
    entities = extract_entities(text)
    _store(session, entities, intent)

    # 4-5.
    return _answer(session, intent)


def _answer(session, intent):
    d = session.details
    if intent == 'greeting':
        return "Hello! I'm Neo, CMTI's help-desk assistant. " + SCOPE + ' How can I help you?'
    if intent == 'thanks':
        return "You're welcome! Anything else about CMTI?"
    if intent == 'goodbye':
        return 'Goodbye! For anything else, contact CMTI: ' + CONTACT + '.'
    if intent == 'reset':
        session.__init__()
        return "I've forgotten your details. What would you like to know?"
    if intent == 'why':
        return _why(session)
    if intent == 'out_of_scope':
        return "Sorry, that's outside what I can help with. " + SCOPE
    if intent == 'not_in_kb':
        return "I don't have that information, and I won't guess. Please contact the CMTI office: " + CONTACT + '.'
    if intent == 'my_options':
        return _my_options(session)

    spec = INTENT_GOALS[intent]
    needs = spec.get('needs', [])
    needs = needs(d) if callable(needs) else needs
    for slot in needs:
        if slot not in d:
            session.pending = {'intent': intent, 'slot': slot}
            return QUESTIONS[slot]

    goals = spec['goals'](d)
    if spec.get('rule_based') and not any(r.head[0] == goals[0][0] for r in RULES):
        return (f"I don't have a rule that answers this yet ({explain.term(goals[0])}), so I can't say. "
                f"Please contact the CMTI office: {CONTACT}.")

    facts, _ = session.facts()
    try:
        results = [engine.backward_chain(g, facts, RULES) for g in goals]
    except NotImplementedError as e:
        return f'My inference engine is not finished yet: {e}.'

    session.explanation = {'kind': 'backward', 'goals': goals, 'results': results, 'facts': facts}
    if intent == 'eligibility':
        return _say_eligibility(session, goals[0], results[0])
    if not spec.get('rule_based') and not all(results):
        return "I don't have that information, and I won't guess. Please contact the CMTI office: " + CONTACT + '.'
    text = spec['say'](d, results)
    if text is None:
        return "I don't have that information, and I won't guess. Please contact the CMTI office: " + CONTACT + '.'
    return text + (WHY_HINT if spec.get('rule_based') else '')


def _say_eligibility(session, goal, results):
    d = session.details
    who = 'diploma holder' if d['qualification'] == 'diploma' else d['qualification']
    years = 'year' if d['experience'] == 1 else 'years'
    about = f"a {who} with {d['experience']} {years} of experience"
    course = goal[2]
    if not course.startswith('?'):
        if results:
            return f"Yes. As {about}, you are eligible for the {name(course)} course." + WHY_HINT
        return f"No. As {about}, my rules do not make you eligible for the {name(course)} course." + WHY_HINT
    courses = _vals(results, course)
    if courses:
        return f"As {about}, you are eligible for: {_names(courses)}." + WHY_HINT
    return f"As {about}, my rules do not make you eligible for any CMTI certified course." + WHY_HINT


def _my_options(session):
    for slot in ('qualification', 'experience'):
        if slot not in session.details:
            session.pending = {'intent': 'my_options', 'slot': slot}
            return QUESTIONS[slot]
    facts, extra = session.facts()
    try:
        all_facts, trace = engine.forward_chain(set(facts), RULES)
    except NotImplementedError as e:
        return f'My inference engine is not finished yet: {e}.'
    session.explanation = {'kind': 'forward', 'trace': trace, 'given': extra}
    about_user = [s['fact'] for s in trace if 'user' in s['fact'] or 'staff' in s['fact']]
    if not about_user:
        return 'From what you told me, my rules do not conclude anything new about you.' + WHY_HINT
    return ('Here is everything my rules conclude about you (forward chaining):\n'
            + '\n'.join(f'- {_describe(f)}' for f in about_user) + WHY_HINT)


DESCRIBE = {
    'eligible': lambda f: f'You are eligible for {name(f[2])}.',
    'qualification_ok': lambda f: f'Your qualification is accepted for {name(f[2])}.',
    'experience_ok': lambda f: f'Your experience is within the limit for {name(f[2])}.',
    'matches_interest': lambda f: f'{name(f[2])} covers your area of interest.',
    'recommended_course': lambda f: f'{name(f[2])} suits your interest.',
    'suitable_course': lambda f: f'{name(f[2])} suits your interest AND you are eligible: a good fit.',
    'can_study_online': lambda f: f'You can study {name(f[2])} online.',
    'will_learn': lambda f: f'On that course you would learn {name(f[2])}.',
    'recommended_programme': lambda f: f'Recommended staff programme: {name(f[2])}.',
    'fresher': lambda f: 'Your staff count as freshers.',
    'in_experience_band': lambda f: f'Your staff fall in the experience band of the {name(f[2])}.',
}


def _describe(fact):
    return DESCRIBE[fact[0]](fact) if fact[0] in DESCRIBE else explain.term(fact)


def _why(session):
    e = session.explanation
    if not e:
        return 'Ask me a question first, then ask "why?" and I will show the rules and facts I used.'
    if e['kind'] == 'forward':
        mine = [st for st in e['trace'] if 'user' in st['fact'] or 'staff' in st['fact']]
        others = len(e['trace']) - len(mine)
        return ('Forward chaining, starting from what you told me (steps about you):\n```\n'
                + explain.forward_trace(mine, e['given']) + '\n```'
                + (f'\n({others} other facts about CMTI were also derived, e.g. which information is unpublished.)'
                   if others else ''))
    parts = []
    for goal, results in zip(e['goals'], e['results']):
        if results:
            for _theta, proof in results[:3]:
                parts.append('```\n' + explain.proof_tree(proof) + '\n```')
                used = explain.rules_used(proof, RULES)
                if used:
                    parts.append('Rules used:\n' + '\n'.join(f'- {u}' for u in used))
            if len(results) > 3:
                parts.append(f'({len(results) - 3} more proofs of the same kind not shown.)')
        else:
            try:
                lines = explain.why_not(goal, e['facts'], RULES, engine)
            except NotImplementedError as err:
                lines = [f'My inference engine is not finished yet: {err}.']
            parts.append(f'I could not prove {explain.term(goal)}.\n```\n' + '\n'.join(lines) + '\n```')
    return '\n'.join(parts)
