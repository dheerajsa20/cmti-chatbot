"""Explanations (Part 4): turn the engine's proofs into text for "Why?".

  proof_tree(node)          backward-chaining proof as an indented tree, with substitutions {x/user}
  forward_trace(trace)      forward-chaining steps, level by level
  why_not(goal, ...)        for a NO answer: which rule could have concluded the goal and the first
                            condition that could not be proved
  rules_used(node, rules)   the plain-English text of every rule in a proof

These only read what engine.py returns; they do no reasoning of their own except why_not(), which
calls your unify() and backward_chain() on each condition of a rule to find where the proof stops.
"""

BUILTINS = {'ge': '>=', 'gt': '>', 'le': '<=', 'lt': '<', 'eq': '==', 'neq': '!='}


def term(t):
    """('eligible', 'user', 'cacm') -> 'eligible(user, cacm)';  ('ge', '?y', 3) -> 'y >= 3'."""
    if not isinstance(t, tuple):
        return _arg(t)
    if t[0] in BUILTINS and len(t) == 3:
        return f'{_arg(t[1])} {BUILTINS[t[0]]} {_arg(t[2])}'
    return f"{t[0]}({', '.join(_arg(a) for a in t[1:])})"


def _arg(a):
    if isinstance(a, str) and a.startswith('?'):
        return a[1:]
    if isinstance(a, str) and (' ' in a or not a):
        return f'"{a}"'
    return str(a)


def subst_text(theta, only=None):
    """{'?x': 'user', '?c': 'cacm'} -> '{x/user, c/cacm}'. only: limit to these variables."""
    items = [(k, v) for k, v in (theta or {}).items() if only is None or k in only]
    if not items:
        return ''
    return '{' + ', '.join(f'{_arg(k)}/{_arg(v)}' for k, v in items) + '}'


def proof_tree(node, prefix='', last=True, top=True):
    """Draw a proof node from backward_chain() like the assignment's backward-chaining tree."""
    via = node.get('via', '?')
    if via == 'fact':
        how = 'fact  YES'
    elif via == 'builtin':
        how = 'check  YES'
    else:
        how = f'by {via}  {subst_text(node.get("theta"))}'.rstrip()
    line = f"{term(node['goal'])}   <- {how}"
    lines = [line if top else f"{prefix}{'+-- '}{line}"]
    children = node.get('children') or []
    child_prefix = '' if top else prefix + ('    ' if last else '|   ')
    for i, child in enumerate(children):
        lines.extend(proof_tree(child, child_prefix, i == len(children) - 1, top=False))
    return lines if not top else '\n'.join(lines)


def rules_used(node, rules):
    """Plain-English text of the rules in a proof, in the order they were used, without repeats."""
    by_name = {r.name: r for r in rules}
    seen, out = set(), []

    def walk(n):
        via = n.get('via')
        if via in by_name and via not in seen:
            seen.add(via)
            r = by_name[via]
            out.append(f'{r.name}: {r.text or term(r.head) + " IF " + " AND ".join(term(b) for b in r.body)}')
        for c in n.get('children') or []:
            walk(c)

    walk(node)
    return out


def forward_trace(trace, shown_facts=()):
    """Forward-chaining steps grouped by level, like the assignment's forward-chaining tree."""
    lines = []
    if shown_facts:
        lines.append('Step 0 (facts): ' + ', '.join(term(f) for f in shown_facts))
    level = None
    for step in trace:
        if step.get('level') != level:
            level = step.get('level')
            lines.append(f'Step {level}:')
        lines.append(f"  {step['rule']} fires {subst_text(step.get('theta'))} -> {term(step['fact'])}")
    if not trace:
        lines.append('No rule could fire, so nothing new was concluded.')
    return '\n'.join(lines)


# --------------------------------------------------------------------------- why not?
def _apply(t, theta):
    """Replace variables in t using theta (following chains such as ?a -> ?b -> 'x')."""
    if isinstance(t, tuple):
        return tuple(_apply(a, theta) for a in t)
    seen = set()
    while isinstance(t, str) and t.startswith('?') and t in theta and t not in seen:
        seen.add(t)
        t = theta[t]
    return t


def _rename(t, suffix):
    if isinstance(t, tuple):
        return tuple(_rename(a, suffix) for a in t)
    if isinstance(t, list):
        return [_rename(a, suffix) for a in t]
    return t + suffix if isinstance(t, str) and t.startswith('?') else t


def why_not(goal, facts, rules, engine):
    """Explain a failed proof: for each rule that could conclude goal, the first condition that fails.

    Returns a list of text lines. Uses engine.unify() and engine.backward_chain().
    """
    lines = []
    candidates = []
    for r in rules:
        head = _rename(r.head, '_w')
        theta = engine.unify(head, goal, {})
        if theta is not None:
            candidates.append((r, theta, _rename(r.body, '_w')))
    if not candidates:
        return [f'No rule in the knowledge base can conclude {term(goal)}, and it is not a fact.']

    for r, theta, body in candidates:
        lines.append(f'{r.name} would prove it: {r.text or term(r.head)}')
        reached, failed = _deepest(body, theta, facts, rules, engine)
        for cond in reached:
            lines.append(f'  YES  {term(cond)}')
        if failed is not None:
            lines.append(f'  NO   {term(failed)}   <- cannot be proved, so {r.name} does not apply')
    return lines


def _deepest(body, theta, facts, rules, engine, done=()):
    """Depth-first over the solutions of each condition; return the longest run of proved
    conditions and the condition where it stopped (None if all were proved)."""
    if not body:
        return list(done), None
    cond = _apply(body[0], theta)
    results = engine.backward_chain(cond, facts, rules)
    if not results:
        return list(done), cond
    best = None
    for sol_theta, _proof in results:
        merged = {**theta, **sol_theta}
        reached, failed = _deepest(body[1:], merged, facts, rules, engine, tuple(done) + (_apply(cond, merged),))
        if failed is None:
            return reached, None
        if best is None or len(reached) > len(best[0]):
            best = (reached, failed)
    return best
