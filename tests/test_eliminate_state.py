import itertools

import pytest
from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedNFA, ExtendedGNFA


def make_gnfa():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": {"q0", "q1"}, "b": {"q0"}},
            "q1": {"b": {"q2"}},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )
    return nfa, ExtendedGNFA.from_nfa(nfa)


def inner_states(g):
    return sorted(
        (s for s in g.states if s not in (g.initial_state, g.final_state)),
        key=str,
    )


def test_eliminate_state_removes_one_state_and_keeps_self_unchanged():
    _, g = make_gnfa()
    before = set(g.states)
    rip = inner_states(g)[0]
    g2 = g.eliminate_state(rip)
    assert rip not in g2.states
    assert len(g2.states) == len(before) - 1
    assert set(g.states) == before


def test_eliminate_all_states_preserves_language():
    nfa, g = make_gnfa()
    while inner_states(g):
        g = g.eliminate_state(inner_states(g)[0])
    label = g.transitions[g.initial_state][g.final_state]
    result = NFA.from_regex(label, input_symbols={"a", "b"})
    for n in range(6):
        for w in itertools.product("ab", repeat=n):
            word = "".join(w)
            assert result.accepts_input(word) == nfa.accepts_input(word)


def test_eliminate_initial_or_final_state_raises():
    _, g = make_gnfa()
    with pytest.raises(ValueError):
        g.eliminate_state(g.initial_state)
    with pytest.raises(ValueError):
        g.eliminate_state(g.final_state)


def test_eliminate_unknown_state_raises():
    _, g = make_gnfa()
    with pytest.raises(ValueError):
        g.eliminate_state("nope")
