"""CMTI if-then rules (first-order, with variables): 18 rules.

Written with AI assistance, as allowed by the course faculty's later announcement (see the AI-use
declaration in phase2/README.md). Every rule is based on a statement in knowledge/knowledge.md.

Format (same as the assignment's example):

    Rule(name='R1',
         head=('eligible', '?x'),
         body=[('cie', '?x', '?c'), ('ge', '?c', 20)],
         text='A student with CIE marks of 20 or more is eligible for SEE.')

  - Variables start with '?'. Constants are the same lower-case strings used in facts.py.
  - body is a list of conditions that must ALL hold (AND).
  - text is a plain-English version; the bot prints it when the user asks "Why?".
  - Comparison builtins your engine should evaluate instead of looking up as facts:
        ('ge', a, b)  a >= b      ('gt', a, b)  a > b      ('eq', a, b)   a == b
        ('le', a, b)  a <= b      ('lt', a, b)  a < b      ('neq', a, b)  a != b

Facts about the person chatting are added by the dialogue at run time, with the constant 'user':
    ('qualification', 'user', 'diploma' | 'graduate' | 'postgraduate')
    ('experience', 'user', <int years>)
    ('interest', 'user', <an area used in facts.py course_area, e.g. 'interior_design'>)
and, when a company asks about training its staff:
    ('staff_experience', 'staff', <int years>)
    ('staff_qualification', 'staff', 'diploma' | 'graduate' | 'postgraduate')   (asked only for freshers)

The dialogue asks the engine for these goals, so some of your rules need these heads
(rename them in dialogue.py INTENT_GOALS if you choose other names):
    ('eligible', 'user', '?course')                 course eligibility
    ('recommended_course', 'user', '?course')        which course suits the user's interest
    ('recommended_programme', 'staff', '?programme') corporate staff programme by experience
    ('refer_to_office', '?topic')                    information CMTI does not publish
                                                     (topic is 'fees', 'batch_dates', 'class_timings' or 'seat_availability')
The dialogue only asks a goal once at least one of your rules has that head predicate; until then
it says it has no rule for the question, instead of answering NO.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Rule:
    name: str
    head: tuple
    body: list = field(default_factory=list)
    text: str = ''


RULES = [
    # ------------------------------------------------------------ course eligibility (knowledge.md: "Eligibility:
    # diploma holders, graduates and postgraduates, including freshers and young professionals with 1-2 years")
    Rule('R1', ('qualification_ok', '?p', '?c'),
         [('course', '?c'), ('qualification', '?p', '?q'), ('accepts_qualification', '?c', '?q')],
         'A person whose qualification is accepted by course c meets its qualification requirement.'),
    Rule('R2', ('experience_ok', '?p', '?c'),
         [('course', '?c'), ('experience', '?p', '?y'), ('max_experience_years', '?c', '?m'), ('le', '?y', '?m')],
         'A person whose years of experience are within course c\'s limit meets its experience requirement.'),
    Rule('R3', ('eligible', '?p', '?c'),
         [('qualification_ok', '?p', '?c'), ('experience_ok', '?p', '?c')],
         'A person who meets both the qualification and the experience requirement of course c is eligible for it.'),

    # ------------------------------------------------------------ course recommendation by interest
    Rule('R4', ('matches_interest', '?p', '?c'),
         [('interest', '?p', '?a'), ('course_area', '?c', '?a')],
         'A course that covers the area a person is interested in matches their interest.'),
    Rule('R5', ('recommended_course', '?p', '?c'),
         [('course', '?c'), ('matches_interest', '?p', '?c')],
         'A certified course that matches a person\'s interest is recommended to them.'),
    Rule('R6', ('suitable_course', '?p', '?c'),
         [('recommended_course', '?p', '?c'), ('eligible', '?p', '?c')],
         'A recommended course the person is also eligible for is a suitable course for them.'),
    Rule('R7', ('can_study_online', '?p', '?c'),
         [('eligible', '?p', '?c'), ('mode', '?c', 'online')],
         'A person eligible for a course that runs online can study it online.'),
    Rule('R8', ('will_learn', '?p', '?s'),
         [('suitable_course', '?p', '?c'), ('teaches_software', '?c', '?s')],
         'A person on a suitable course learns the software that course teaches.'),

    # ------------------------------------------------------------ corporate staff programmes by career stage
    # (knowledge.md: freshers -> DET/GET; middle management 3 to 15 years -> two-day workshop; 15+ years -> senior workshops)
    Rule('R9', ('fresher', '?s'),
         [('staff_experience', '?s', '?y'), ('lt', '?y', 1)],
         'Staff with less than one year of experience are freshers.'),
    Rule('R10', ('recommended_programme', '?s', '?p'),
         [('fresher', '?s'), ('staff_qualification', '?s', '?q'), ('programme_for_qualification', '?p', '?q')],
         'Fresher staff get the trainee programme for their qualification (DET for diploma, GET for graduates).'),
    Rule('R11', ('recommended_programme', '?s', '?p'),
         [('fresher', '?s'), ('staff_qualification', '?s', 'postgraduate'),
          ('programme_for_qualification', '?p', 'graduate')],
         'Fresher postgraduates hold a degree, so they also get the Graduate Engineer Trainee programme.'),
    Rule('R12', ('in_experience_band', '?s', '?p'),
         [('staff_experience', '?s', '?y'), ('min_experience_years', '?p', '?lo'), ('ge', '?y', '?lo'),
          ('max_experience_years', '?p', '?hi'), ('lt', '?y', '?hi')],
         'Staff whose experience is at least programme p\'s minimum and below its maximum fall in its band.'),
    Rule('R13', ('recommended_programme', '?s', '?p'),
         [('staff_programme', '?p'), ('in_experience_band', '?s', '?p')],
         'Staff are recommended the staff programme whose experience band they fall in.'),
    Rule('R14', ('recommended_programme', '?s', 'senior_manager_workshop'),
         [('staff_experience', '?s', '?y'), ('min_experience_years', 'senior_manager_workshop', '?lo'), ('ge', '?y', '?lo')],
         'Staff with 15 or more years of experience (construction and project managers) get the senior workshops.'),

    # ------------------------------------------------------------ honesty: unpublished information
    Rule('R15', ('refer_to_office', '?t'),
         [('not_published', '?t')],
         'Information CMTI does not publish (fees, batch dates, timings, seats) must be asked from the CMTI office.'),

    # ------------------------------------------------------------ other domain rules
    Rule('R16', ('certified_trade', '?t'),
         [('workmen_trade', '?t'), ('certification_available', '?t')],
         'A workmen trade with certification available is a certified trade.'),
    Rule('R17', ('flexible_course', '?c'),
         [('course', '?c'), ('mode', '?c', 'online'), ('mode', '?c', 'offline'), ('mode', '?c', 'hybrid')],
         'A course offered offline, online and hybrid is flexible.'),
    Rule('R18', ('free_learning_with_certificate', '?x'),
         [('free', '?x'), ('gives_certificate', '?x', '?cert')],
         'A free activity that gives a certificate is free learning with a certificate.'),
]
