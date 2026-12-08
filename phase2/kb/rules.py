"""CMTI if-then rules (first-order, with variables). WRITE THESE YOURSELVES: the assignment does not
allow AI tools to write your domain rules. Aim for at least 15.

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
    # Your rules go here.
]
