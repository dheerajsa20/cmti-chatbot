"""Inference engine (Part 3): unify(), forward_chain() and backward_chain().

Written with AI assistance, as allowed by the course faculty's later announcement (see the AI-use
declaration in phase2/README.md). Each function is commented step by step so it can be traced at the viva.

Terms
  - A variable is a string that starts with '?', e.g. '?x'.
  - A substitution (theta) is a dict from variable to value, e.g. {'?x': 'user', '?c': 'cacm'}.
  - A fact is a tuple of constants; a rule is kb.Rule(name, head, body, text).
  - Builtins ('ge', 'gt', 'le', 'lt', 'eq', 'neq') are computed, not looked up as facts.
"""

import itertools
import operator

BUILTINS = {'ge': operator.ge, 'gt': operator.gt, 'le': operator.le,
            'lt': operator.lt, 'eq': operator.eq, 'neq': operator.ne}
MAX_DEPTH = 30                      # stops runaway proofs if rules ever call each other in a loop
_fresh = itertools.count(1)         # numbers for renaming rule variables apart: ?c -> ?c#7


# --------------------------------------------------------------------------- helpers
def is_var(t):
    """A variable is text that starts with '?'."""
    return isinstance(t, str) and t.startswith('?')


def walk(t, theta):
    """Follow a variable's bindings to its value: with {?a: ?b, ?b: cacm}, ?a -> cacm."""
    while is_var(t) and t in theta:
        t = theta[t]
    return t


def substitute(t, theta):
    """Replace every bound variable in t: ('mode', '?c') with {?c: idm} -> ('mode', 'idm')."""
    if isinstance(t, tuple):
        return tuple(substitute(a, theta) for a in t)
    return walk(t, theta)


def variables(t):
    """All variables in a term, in order, without repeats."""
    if isinstance(t, tuple):
        out = []
        for a in t:
            for v in variables(a):
                if v not in out:
                    out.append(v)
        return out
    return [t] if is_var(t) else []


def rename(rule):
    """A copy of the rule's head and body with fresh variable names (standardising apart),
    so two uses of the same rule in one proof cannot clash. Returns (head, body, mapping)."""
    n = next(_fresh)
    mapping = {v: f'{v}#{n}' for v in variables((rule.head,) + tuple(rule.body))}
    head = substitute(rule.head, mapping)
    body = [substitute(b, mapping) for b in rule.body]
    return head, body, mapping


def check_builtin(goal, theta):
    """Compute a comparison such as ('le', '?y', 2). Fails if a side is still an unbound variable."""
    a, b = walk(goal[1], theta), walk(goal[2], theta)
    if is_var(a) or is_var(b):
        return False
    try:
        return BUILTINS[goal[0]](a, b)
    except TypeError:               # e.g. comparing a number with text
        return False


def is_builtin(goal):
    return isinstance(goal, tuple) and len(goal) == 3 and goal[0] in BUILTINS


# --------------------------------------------------------------------------- unify
def unify(x, y, theta):
    """Return a substitution that makes x and y equal, extending theta, or None if impossible.

        unify(('eligible', '?x', 'cacm'), ('eligible', 'user', 'cacm'), {})         -> {'?x': 'user'}
        unify(('mode', '?c', 'online'), ('mode', 'idm', 'online'), {'?c': 'cacm'})  -> None
    """
    # 0. A failure earlier on stays a failure.
    if theta is None:
        return None
    # 1. Use the value of any variable that is already bound (following chains).
    x, y = walk(x, theta), walk(y, theta)
    # 2. Already identical: nothing new to bind.
    if x == y:
        return theta
    # 3. An unbound variable matches anything: bind it (in a COPY, so backtracking keeps the old theta).
    if is_var(x):
        return {**theta, x: y}
    if is_var(y):
        return {**theta, y: x}
    # 4. Two tuples of the same length: unify them position by position, passing theta along.
    if isinstance(x, tuple) and isinstance(y, tuple) and len(x) == len(y):
        for a, b in zip(x, y):
            theta = unify(a, b, theta)
            if theta is None:
                return None
        return theta
    # 5. Two different constants, or different shapes: they cannot be made equal.
    return None


# --------------------------------------------------------------------------- backward chaining
def backward_chain(goal, facts, rules):
    """Prove goal from facts and rules, working back from the goal to the facts.

    Returns [(theta, proof), ...], one entry per way of proving it ([] = NOT proved).
      theta  values for the goal's own variables, e.g. {'?c': 'cacm'}
      proof  {'goal': ..., 'via': 'fact' | 'builtin' | rule name, 'theta': {...}, 'children': [...]}
    """
    index = _index(facts)
    results = []
    for theta, proof in _prove(goal, {}, index, rules, depth=0, stack=()):
        results.append(({v: substitute(v, theta) for v in variables(goal)}, proof))
    return results


def _prove(goal, theta, index, rules, depth, stack):
    """Yield (theta, proof_node) for every way of proving ONE goal. Yielding one answer at a time
    is what gives backtracking: the caller asks for the next answer only if the first one led nowhere."""
    g = substitute(goal, theta)

    # (a) A builtin is computed.
    if is_builtin(g):
        if check_builtin(g, theta):
            yield theta, {'goal': g, 'via': 'builtin', 'theta': {}, 'children': []}
        return

    # Loop guard: give up on very deep proofs, or on a goal we are already in the middle of proving.
    if depth > MAX_DEPTH or g in stack:
        return
    stack = stack + (g,)

    # (b) Try every fact with the same predicate name.
    for fact in index.get(g[0], ()):
        t = unify(g, fact, theta)
        if t is not None:
            yield t, {'goal': fact, 'via': 'fact', 'theta': {}, 'children': []}

    # (c) Try every rule whose head could match: rename it, unify the head, then prove the body.
    for rule in rules:
        if rule.head[0] != g[0] or len(rule.head) != len(g):
            continue
        head, body, mapping = rename(rule)
        t = unify(head, g, theta)
        if t is None:
            continue
        for t2, children in _prove_all(body, t, index, rules, depth + 1, stack):
            shown = {v: substitute(fresh, t2) for v, fresh in mapping.items()}   # {x/user} with the rule's own names
            yield t2, {'goal': substitute(g, t2), 'via': rule.name, 'theta': shown, 'children': children}


def _prove_all(goals, theta, index, rules, depth, stack):
    """Yield (theta, [proof nodes]) for every way of proving ALL goals, left to right.
    If a later goal fails, the loop goes back for the next answer of an earlier goal (backtracking)."""
    if not goals:
        yield theta, []
        return
    for t1, first in _prove(goals[0], theta, index, rules, depth, stack):
        for t2, rest in _prove_all(goals[1:], t1, index, rules, depth, stack):
            yield t2, [first] + rest


def _index(facts):
    """Group facts by predicate name so a goal is only compared with facts that could match."""
    index = {}
    for f in facts:
        index.setdefault(f[0], []).append(f)
    return index


# --------------------------------------------------------------------------- forward chaining
def forward_chain(facts, rules):
    """Apply rules to the facts, level by level, until nothing new can be added.

    Returns (all_facts, trace); each trace step is {'level', 'rule', 'theta', 'fact'}.
    Level 1 = rules that fire on the given facts only, level 2 = needed a level-1 fact, and so on.
    """
    known = list(dict.fromkeys(facts))      # keeps order, drops duplicates
    seen = set(known)
    trace, level = [], 0
    while True:
        level += 1
        index = _index(known)
        new = []
        for rule in rules:
            for theta in _match(rule.body, {}, index):
                fact = substitute(rule.head, theta)
                if variables(fact) or fact in seen:
                    continue                # not fully known, or not new
                seen.add(fact)
                new.append(fact)
                trace.append({'level': level, 'rule': rule.name,
                              'theta': {v: substitute(v, theta) for v in variables((rule.head,) + tuple(rule.body))},
                              'fact': fact})
        if not new:                         # fixed point: no rule can add anything
            return set(known), trace
        known.extend(new)                   # new facts are used from the NEXT level on


def _match(conditions, theta, index):
    """Yield every theta that makes all conditions true using only known facts and builtins."""
    if not conditions:
        yield theta
        return
    first = conditions[0]
    if is_builtin(first):
        if check_builtin(first, theta):
            yield from _match(conditions[1:], theta, index)
        return
    for fact in index.get(first[0], ()):
        t = unify(first, fact, theta)
        if t is not None:
            yield from _match(conditions[1:], t, index)
