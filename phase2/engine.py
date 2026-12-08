"""Inference engine: WRITE THESE THREE FUNCTIONS YOURSELVES.

The assignment does not allow AI tools to write unify(), forward_chain() or backward_chain(), and you
may be asked to trace backward_chain() at the viva. If the faculty's starter code has its own engine
file, write your functions there and keep the signatures below (or change dialogue.py to match).

This file only fixes the inputs and outputs that the rest of the bot (dialogue.py, explain.py) expects.

Terms
  - A variable is a string that starts with '?', e.g. '?x'.
  - A substitution (theta) is a dict from variable to value, e.g. {'?x': 'user', '?c': 'cacm'}.
  - A fact is a tuple of constants; a rule is kb.Rule(name, head, body, text).
  - Builtins ('ge', 'gt', 'le', 'lt', 'eq', 'neq') are checked, not looked up (see kb/rules.py).
"""


def unify(x, y, theta):
    """Return a substitution that makes x and y equal, extending theta, or None if impossible.

    x and y may be constants, variables or tuples (facts / goals). theta is a dict, or None for failure.

    Examples
        unify(('eligible', '?x', 'cacm'), ('eligible', 'user', 'cacm'), {})  -> {'?x': 'user'}
        unify(('mode', '?c', 'online'), ('mode', 'idm', 'online'), {'?c': 'idm'})  -> {'?c': 'idm'}
        unify(('mode', '?c', 'online'), ('mode', 'idm', 'online'), {'?c': 'cacm'}) -> None
        unify(('course', '?c'), ('course', 'cacm', 'x'), {})  -> None   (different lengths)
    """
    raise NotImplementedError('unify() is yours to write')


def forward_chain(facts, rules):
    """Apply rules to the facts until no new fact can be added.

    Returns (all_facts, trace):
        all_facts  set of every fact known at the end (the given ones plus everything derived)
        trace      list of steps, one per newly derived fact, in the order derived:
                   {'level': int, 'rule': rule.name, 'theta': dict, 'fact': tuple}
                   level 1 = rules that fired using only the given facts, level 2 = needed a level-1 fact, ...

    Example (with a rule R1: ('accepts_qualification', '?c', '?q') AND ('qualification', 'user', '?q')
             => ('qualification_ok', 'user', '?c'))
        forward_chain({('accepts_qualification', 'cacm', 'diploma'), ('qualification', 'user', 'diploma')}, [R1])
        -> ({...both facts..., ('qualification_ok', 'user', 'cacm')},
            [{'level': 1, 'rule': 'R1', 'theta': {'?c': 'cacm', '?q': 'diploma'},
              'fact': ('qualification_ok', 'user', 'cacm')}])
    """
    raise NotImplementedError('forward_chain() is yours to write')


def backward_chain(goal, facts, rules):
    """Prove goal from facts and rules, starting from the goal and working back to the facts.

    goal may contain variables, e.g. ('eligible', 'user', '?c'), and may itself be a builtin such as
    ('le', 1, 2) (explain.py asks for single rule conditions when it explains a NO answer).
    Returns a list with one entry per way of proving it (empty list = NOT proved):
        [(theta, proof), ...]
    theta  the substitution, with a value for every variable in the goal, e.g. {'?c': 'cacm'}
    proof  a proof-tree node (dict), which explain.py prints when the user asks "Why?":
           {'goal': tuple with variables replaced,
            'via': 'fact' | 'builtin' | rule.name,
            'theta': dict used at this step (show it as {x/user} in your trees),
            'children': [proof nodes for each body condition, in order]}   ([] for a fact or builtin)

    Example
        backward_chain(('mode', 'cacm', '?m'), FACTS, RULES)
        -> [({'?m': 'offline'}, {'goal': ('mode', 'cacm', 'offline'), 'via': 'fact', 'theta': {...}, 'children': []}),
            ({'?m': 'online'},  {...}),
            ({'?m': 'hybrid'},  {...})]

    Remember to rename a rule's variables apart each time you use it, and to stop on loops.
    """
    raise NotImplementedError('backward_chain() is yours to write')
