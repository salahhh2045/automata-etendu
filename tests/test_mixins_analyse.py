import pytest
from automata_extensions.fa import ExtendedDFA, ExtendedNFA


def make_dfa(states, transitions, final_states=()):
    """Build a partial ExtendedDFA over {a, b}."""
    full = {q: dict(transitions.get(q, {})) for q in states}
    return ExtendedDFA(
        states=set(states),
        input_symbols={"a", "b"},
        transitions=full,
        initial_state="q0",
        final_states=set(final_states),
        allow_partial=True,
    )


def test_accessible_states_nominal():
    dfa = make_dfa(
        {"q0", "q1", "q2"},
        {"q0": {"a": "q1"}, "q1": {"b": "q2"}, "q2": {"a": "q2"}},
        {"q2"},
    )
    assert dfa.accessible_states() == {"q0", "q1", "q2"}


def test_accessible_states_ignores_unreachable_state():
    dfa = make_dfa(
        {"q0", "q1", "q3"},
        {"q0": {"a": "q1"}, "q1": {"a": "q1"}, "q3": {"a": "q0"}},
        {"q1"},
    )
    assert dfa.accessible_states() == {"q0", "q1"}


def test_accessible_states_single_state():
    dfa = make_dfa({"q0"}, {"q0": {"a": "q0"}}, {"q0"})
    assert dfa.accessible_states() == {"q0"}


def test_accessible_states_returns_frozenset():
    dfa = make_dfa({"q0"}, {"q0": {"a": "q0"}})
    assert isinstance(dfa.accessible_states(), frozenset)


def test_accessible_states_nfa_with_epsilon():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}},
            "q3": {"a": {"q3"}},
        },
        initial_state="q0",
        final_states={"q2"},
    )
    assert nfa.accessible_states() == {"q0", "q1", "q2"}


def test_coaccessible_states_nominal():
    dfa = make_dfa(
        {"q0", "q1", "q2"},
        {"q0": {"a": "q1"}, "q1": {"b": "q2"}, "q2": {"a": "q2"}},
        {"q2"},
    )
    assert dfa.coaccessible_states() == {"q0", "q1", "q2"}


def test_coaccessible_states_includes_unreachable_state():
    dfa = make_dfa(
        {"q0", "q1", "q3"},
        {"q0": {"a": "q1"}, "q1": {"a": "q1"}, "q3": {"a": "q0"}},
        {"q1"},
    )
    assert dfa.coaccessible_states() == {"q0", "q1", "q3"}
    assert dfa.useful_states() == {"q0", "q1"}
    assert not dfa.is_trim()


def test_coaccessible_states_excludes_sink():
    dfa = make_dfa(
        {"q0", "q1", "q2"},
        {
            "q0": {"a": "q1", "b": "q2"},
            "q2": {"a": "q2", "b": "q2"},
        },
        {"q1"},
    )
    assert dfa.accessible_states() == {"q0", "q1", "q2"}
    assert dfa.coaccessible_states() == {"q0", "q1"}
    assert not dfa.is_trim()


def test_no_final_state_gives_empty_useful_states():
    dfa = make_dfa({"q0"}, {"q0": {"a": "q0"}})
    assert dfa.coaccessible_states() == frozenset()
    assert dfa.useful_states() == frozenset()
    assert not dfa.is_trim()


def test_is_trim_true():
    dfa = make_dfa(
        {"q0", "q1", "q2"},
        {"q0": {"a": "q1"}, "q1": {"b": "q2"}, "q2": {"a": "q2"}},
        {"q2"},
    )
    assert dfa.is_trim()


def test_useful_states_nfa_with_epsilon():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}},
            "q3": {"a": {"q3"}},
        },
        initial_state="q0",
        final_states={"q2"},
    )
    assert nfa.coaccessible_states() == {"q0", "q1", "q2"}
    assert nfa.useful_states() == {"q0", "q1", "q2"}
    assert not nfa.is_trim()


def test_trim_removes_unreachable_and_sink():
    dfa = make_dfa(
        {"q0", "q1", "q2", "q3"},
        {
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q1"},
            "q2": {"a": "q2", "b": "q2"},
            "q3": {"a": "q0"},
        },
        {"q1"},
    )
    trimmed = dfa.trim()
    assert trimmed.states == {"q0", "q1"}
    assert trimmed.final_states == {"q1"}
    assert trimmed.is_trim()


def test_trim_does_not_modify_original():
    dfa = make_dfa(
        {"q0", "q1", "q3"},
        {"q0": {"a": "q1"}, "q1": {"a": "q1"}, "q3": {"a": "q0"}},
        {"q1"},
    )
    dfa.trim()
    assert dfa.states == {"q0", "q1", "q3"}


def test_trim_is_idempotent():
    dfa = make_dfa(
        {"q0", "q1", "q3"},
        {"q0": {"a": "q1"}, "q1": {"a": "q1"}, "q3": {"a": "q0"}},
        {"q1"},
    )
    once = dfa.trim()
    twice = once.trim()
    assert once.states == twice.states
    assert twice.is_trim()


def test_trim_empty_language_keeps_initial_state():
    dfa = make_dfa({"q0", "q1"}, {"q0": {"a": "q1"}, "q1": {"a": "q1"}})
    trimmed = dfa.trim()
    assert trimmed.states == {"q0"}
    assert trimmed.final_states == frozenset()
    assert not trimmed.accepts_input("a")


def test_trim_returns_same_type():
    dfa = make_dfa({"q0"}, {"q0": {"a": "q0"}}, {"q0"})
    assert type(dfa.trim()) is ExtendedDFA


def test_trim_preserves_language():
    dfa = make_dfa(
        {"q0", "q1", "q2", "q3"},
        {
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q1"},
            "q2": {"a": "q2", "b": "q2"},
            "q3": {"a": "q0"},
        },
        {"q1"},
    )
    trimmed = dfa.trim()
    for word in ["", "a", "aa", "b", "ab", "ba", "aaa"]:
        assert trimmed.accepts_input(word) == dfa.accepts_input(word)


def test_trim_nfa_with_epsilon():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2", "q3", "q4"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2", "q4"}},
            "q3": {"a": {"q3"}},
        },
        initial_state="q0",
        final_states={"q2"},
    )
    trimmed = nfa.trim()
    assert type(trimmed) is ExtendedNFA
    assert trimmed.states == {"q0", "q1", "q2"}
    assert trimmed.accepts_input("a")
    assert not trimmed.accepts_input("")


def test_induced_subautomaton_requires_initial_state():
    dfa = make_dfa({"q0", "q1"}, {"q0": {"a": "q1"}, "q1": {"a": "q1"}}, {"q1"})
    with pytest.raises(ValueError):
        dfa.induced_subautomaton({"q1"})


def test_induced_subautomaton_rejects_unknown_states():
    dfa = make_dfa({"q0"}, {"q0": {"a": "q0"}}, {"q0"})
    with pytest.raises(ValueError):
        dfa.induced_subautomaton({"q0", "zz"})



def test_is_empty_true_without_accessible_final():
    dfa = make_dfa({"q0", "q1"}, {"q0": {"a": "q0"}, "q1": {"a": "q1"}}, {"q1"})
    assert dfa.is_empty()
    assert dfa.is_finite()


def test_is_empty_false():
    dfa = make_dfa({"q0", "q1"}, {"q0": {"a": "q1"}}, {"q1"})
    assert not dfa.is_empty()


def test_is_finite_true():
    dfa = make_dfa({"q0", "q1"}, {"q0": {"a": "q1"}}, {"q1"})
    assert dfa.is_finite()


def test_is_finite_false_with_useful_cycle():
    dfa = make_dfa({"q0", "q1"}, {"q0": {"a": "q1"}, "q1": {"a": "q1"}}, {"q1"})
    assert not dfa.is_finite()


def test_is_finite_true_with_useless_cycle():
    dfa = make_dfa(
        {"q0", "q1", "q2"},
        {"q0": {"a": "q1", "b": "q2"}, "q2": {"a": "q2", "b": "q2"}},
        {"q1"},
    )
    assert dfa.is_finite()


def test_is_finite_nfa_epsilon_loop_only():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q0"}, "a": {"q1"}}},
        initial_state="q0",
        final_states={"q1"},
    )
    assert nfa.is_finite()
    assert not nfa.is_empty()


def test_scc_partition():
    dfa = make_dfa(
        {"q0", "q1", "q2"},
        {"q0": {"a": "q1"}, "q1": {"a": "q0", "b": "q2"}},
        {"q2"},
    )
    assert dfa.strongly_connected_components() == {
        frozenset({"q0", "q1"}),
        frozenset({"q2"}),
    }


def test_has_cycle_true_and_false():
    cyc = make_dfa({"q0", "q1"}, {"q0": {"a": "q1"}, "q1": {"a": "q0"}}, {"q1"})
    acyc = make_dfa({"q0", "q1"}, {"q0": {"a": "q1"}}, {"q1"})
    assert cyc.has_cycle()
    assert not acyc.has_cycle()


def test_has_cycle_self_loop():
    dfa = make_dfa({"q0"}, {"q0": {"a": "q0"}}, {"q0"})
    assert dfa.has_cycle()


def test_has_cycle_from_state():
    dfa = make_dfa(
        {"q0", "q1", "q2"},
        {"q0": {"a": "q1"}, "q2": {"a": "q2"}},
        {"q1"},
    )
    assert dfa.has_cycle()
    assert not dfa.has_cycle_from("q0")
    assert dfa.has_cycle_from("q2")


def _diamond():
    return make_dfa(
        {"q0", "q1", "q2", "q3"},
        {"q0": {"a": "q1", "b": "q2"}, "q1": {"a": "q3"}, "q2": {"a": "q3"}},
        {"q3"},
    )


def test_bfs_order():
    assert _diamond().bfs() == ["q0", "q1", "q2", "q3"]


def test_dfs_orders_agree():
    d = _diamond()
    assert d.dfs() == ["q0", "q1", "q3", "q2"]
    assert d.dfs_recursive() == d.dfs()


def test_reachable_from():
    assert _diamond().reachable_from("q1") == {"q1", "q3"}


def test_predecessors():
    assert _diamond().predecessors("q3") == {"q1", "q2"}
    assert _diamond().predecessors("q0") == frozenset()


def test_is_accessible_and_coaccessible():
    dfa = make_dfa(
        {"q0", "q1", "q3"},
        {"q0": {"a": "q1"}, "q1": {"a": "q1"}, "q3": {"a": "q0"}},
        {"q1"},
    )
    assert dfa.is_accessible("q1")
    assert not dfa.is_accessible("q3")
    assert dfa.is_coaccessible("q3")




def test_is_complete_and_complete():
    dfa = make_dfa({"q0", "q1"}, {"q0": {"a": "q1"}}, {"q1"})
    assert not dfa.is_complete()
    c = dfa.complete()
    assert c.is_complete()
    assert len(c.states) == 3
    assert len(dfa.states) == 2
    for w in ["", "a", "b", "aa", "ab"]:
        assert c.accepts_input(w) == dfa.accepts_input(w)


def test_complete_already_complete():
    dfa = make_dfa({"q0"}, {"q0": {"a": "q0", "b": "q0"}}, {"q0"})
    assert dfa.complete().states == dfa.states


def test_complement():
    dfa = make_dfa({"q0", "q1"}, {"q0": {"a": "q1"}}, {"q1"})
    comp = dfa.complement()
    for w in ["", "a", "aa", "b", "ab"]:
        assert comp.accepts_input(w) != dfa.accepts_input(w)


def test_trace_dfa():
    dfa = make_dfa(
        {"q0", "q1", "q2"},
        {"q0": {"a": "q1"}, "q1": {"b": "q2"}, "q2": {"a": "q2"}},
        {"q2"},
    )
    assert dfa.trace("ab") == ["q0", "q1", "q2"]
    assert dfa.trace("b") == ["q0", None]


def _eps_nfa():
    return ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q1"}}, "q1": {"a": {"q2"}}},
        initial_state="q0",
        final_states={"q2"},
    )


def test_trace_nfa_epsilon():
    assert _eps_nfa().trace("a") == [
        frozenset({"q0", "q1"}),
        frozenset({"q2"}),
    ]


def test_epsilon_closure():
    assert _eps_nfa().epsilon_closure({"q0"}) == {"q0", "q1"}


def test_is_deterministic():
    assert make_dfa({"q0"}, {"q0": {"a": "q0"}}).is_deterministic()
    assert not _eps_nfa().is_deterministic()




def _product_operands():
    even_a = make_dfa(
        {"q0", "q1"},
        {"q0": {"a": "q1", "b": "q0"}, "q1": {"a": "q0", "b": "q1"}},
        {"q0"},
    )
    has_b = make_dfa(
        {"q0", "q1"},
        {"q0": {"a": "q0", "b": "q1"}, "q1": {"a": "q1", "b": "q1"}},
        {"q1"},
    )
    return even_a, has_b


_WORDS = ["", "a", "b", "aa", "ab", "ba", "bb", "aab", "abab", "aaa"]


def test_product_intersection():
    d1, d2 = _product_operands()
    p = d1.product(d2, "and")
    assert len(p.states) <= 4
    for w in _WORDS:
        assert p.accepts_input(w) == (d1.accepts_input(w) and d2.accepts_input(w))


def test_product_union_and_diff():
    d1, d2 = _product_operands()
    u = d1.product(d2, "or")
    d = d1.product(d2, "diff")
    for w in _WORDS:
        assert u.accepts_input(w) == (d1.accepts_input(w) or d2.accepts_input(w))
        assert d.accepts_input(w) == (
            d1.accepts_input(w) and not d2.accepts_input(w)
        )


def test_product_different_alphabets():
    import pytest

    d1, _ = _product_operands()
    d3 = ExtendedDFA(
        states={"q0"},
        input_symbols={"c"},
        transitions={"q0": {"c": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )
    with pytest.raises(ValueError):
        d1.product(d3)


def test_language_subset():
    d1, d2 = _product_operands()
    inter = d1.product(d2, "and")
    assert inter.language_subset(d1)
    assert inter.language_subset(d2)
    assert not d1.language_subset(inter)
    assert not d1.language_subset(d2)


def test_language_equals():
    d1, d2 = _product_operands()
    assert d1.language_equals(d1)
    assert d1.language_equals(d1.complement().complement())
    assert not d1.language_equals(d2)


def test_language_subset_different_alphabets():
    import pytest

    d1, _ = _product_operands()
    d3 = ExtendedDFA(
        states={"q0"},
        input_symbols={"c"},
        transitions={"q0": {"c": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )
    with pytest.raises(ValueError):
        d1.language_subset(d3)


def _renamed_even_a(final="s"):
    return ExtendedDFA(
        states={"s", "t"},
        input_symbols={"a", "b"},
        transitions={
            "s": {"a": "t", "b": "s"},
            "t": {"a": "s", "b": "t"},
        },
        initial_state="s",
        final_states={final},
    )


def test_is_isomorphic_renamed():
    d1, _ = _product_operands()
    assert d1.is_isomorphic(_renamed_even_a())
    assert d1.is_isomorphic(d1)


def test_is_not_isomorphic():
    d1, d2 = _product_operands()
    assert not d1.is_isomorphic(d2)
    assert not d1.is_isomorphic(_renamed_even_a(final="t"))


def test_is_isomorphic_different_alphabets():
    import pytest

    d1, _ = _product_operands()
    d3 = ExtendedDFA(
        states={"q0"},
        input_symbols={"c"},
        transitions={"q0": {"c": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )
    with pytest.raises(ValueError):
        d1.is_isomorphic(d3)


def _redundant_ends_in_a(extra=False):
    """Words ending in 'a', with 4 states (minimal DFA has 2)."""
    states = {"q0", "q1", "q2", "q3"}
    transitions = {
        "q0": {"a": "q1", "b": "q2"},
        "q1": {"a": "q3", "b": "q0"},
        "q2": {"a": "q1", "b": "q0"},
        "q3": {"a": "q1", "b": "q2"},
    }
    if extra:  # inaccessible state
        states = states | {"q4"}
        transitions["q4"] = {"a": "q4", "b": "q4"}
    return ExtendedDFA(
        states=states,
        input_symbols={"a", "b"},
        transitions=transitions,
        initial_state="q0",
        final_states={"q1", "q3"},
    )


def _minimal_ends_in_a():
    return ExtendedDFA(
        states={"n", "f"},
        input_symbols={"a", "b"},
        transitions={"n": {"a": "f", "b": "n"}, "f": {"a": "f", "b": "n"}},
        initial_state="n",
        final_states={"f"},
    )


def test_distinguishable_pairs():
    pairs = _redundant_ends_in_a().distinguishable_pairs()
    assert frozenset({"q0", "q1"}) in pairs
    assert frozenset({"q2", "q3"}) in pairs
    assert frozenset({"q0", "q2"}) not in pairs
    assert frozenset({"q1", "q3"}) not in pairs


def test_myhill_nerode_classes():
    classes = _redundant_ends_in_a().myhill_nerode_classes()
    assert classes == frozenset(
        {frozenset({"q0", "q2"}), frozenset({"q1", "q3"})}
    )


def test_is_minimal():
    assert not _redundant_ends_in_a().is_minimal()
    assert _minimal_ends_in_a().is_minimal()


def test_minimize():
    dfa = _redundant_ends_in_a()
    small = dfa.minimize()
    assert len(small.states) == 2
    assert small.is_minimal()
    assert small.is_isomorphic(_minimal_ends_in_a())
    assert len(dfa.states) == 4  # original untouched


def test_minimize_drops_inaccessible_states():
    dfa = _redundant_ends_in_a(extra=True)
    assert not dfa.is_minimal()
    small = dfa.minimize()
    assert len(small.states) == 2
    assert small.is_isomorphic(_minimal_ends_in_a())


def test_minimize_single_state_and_empty_language():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )
    assert dfa.is_minimal()
    assert len(dfa.minimize().states) == 1
    assert dfa.myhill_nerode_classes() == frozenset({frozenset({"q0"})})


def test_minimize_partial_dfa():
    dfa = ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"a"},
        transitions={"p0": {"a": "p1"}, "p1": {}},
        initial_state="p0",
        final_states={"p1"},
        allow_partial=True,
    )
    assert dfa.is_minimal()
    assert len(dfa.minimize().states) == 2


def test_minimize_idempotent():
    once = _redundant_ends_in_a().minimize()
    twice = once.minimize()
    assert once.is_isomorphic(twice)


def _cut_dfa():
    """s2 is non-final: words passing through it must be removed."""
    return ExtendedDFA(
        states={"s0", "s1", "s2", "s3"},
        input_symbols={"a", "b"},
        transitions={
            "s0": {"a": "s1", "b": "s0"},
            "s1": {"a": "s2", "b": "s0"},
            "s2": {"a": "s3", "b": "s3"},
            "s3": {"a": "s3", "b": "s3"},
        },
        initial_state="s0",
        final_states={"s0", "s1", "s3"},
    )


def test_is_prefix_closed():
    assert not _cut_dfa().is_prefix_closed()
    assert not _minimal_ends_in_a().is_prefix_closed()
    all_final = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )
    assert all_final.is_prefix_closed()


def test_is_prefix_closed_empty_language():
    empty = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )
    assert empty.is_prefix_closed()


def test_prefix_closed_sublanguage():
    sub = _cut_dfa().prefix_closed_sublanguage()
    assert sub.is_prefix_closed()
    assert "s3" not in sub.states
    assert sub.accepts_input("abab")
    assert not sub.accepts_input("aa")
    assert not sub.accepts_input("aab")


def test_prefix_closed_sublanguage_initial_not_final():
    sub = _minimal_ends_in_a().prefix_closed_sublanguage()
    assert sub.is_empty()


def _nfa_ends_in_ab():
    from automata_extensions.fa import ExtendedNFA

    return ExtendedNFA(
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


def test_determinize():
    nfa = _nfa_ends_in_ab()
    dfa = nfa.determinize()
    assert isinstance(dfa, ExtendedDFA)
    assert dfa.is_deterministic() and dfa.is_complete()
    for w in ["", "a", "ab", "aab", "abb", "bab", "abab", "ba"]:
        assert nfa.accepts_input(w) == dfa.accepts_input(w)
    assert len(dfa.minimize().states) == 3


def test_determinize_epsilon():
    from automata_extensions.fa import ExtendedNFA

    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q1"}}, "q1": {"a": {"q2"}}, "q2": {}},
        initial_state="q0",
        final_states={"q2"},
    )
    dfa = nfa.determinize()
    assert dfa.accepts_input("a")
    assert not dfa.accepts_input("")
    assert not dfa.accepts_input("aa")


def test_determinize_dfa_returns_self():
    d = _minimal_ends_in_a()
    assert d.determinize() is d


def test_reverse_dfa():
    d = _minimal_ends_in_a()  # words ending in 'a'
    rev = d.reverse()  # words starting with 'a'
    assert rev.accepts_input("a")
    assert rev.accepts_input("ab")
    assert not rev.accepts_input("ba")
    assert not rev.accepts_input("")
    assert len(d.states) == 2  # original untouched


def test_reverse_twice():
    d = _minimal_ends_in_a()
    back = d.reverse().reverse().determinize().minimize()
    assert back.is_isomorphic(d.minimize())


def test_reverse_empty_language():
    empty = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )
    assert empty.reverse().is_empty()


def _nfa_with_epsilon():
    from automata_extensions.fa import ExtendedNFA

    return ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}, "": {"q3"}},
            "q2": {"b": {"q1"}},
            "q3": {},
        },
        initial_state="q0",
        final_states={"q3"},
    )


def test_remove_epsilon_transitions():
    nfa = _nfa_with_epsilon()
    clean = nfa.remove_epsilon_transitions()
    assert all("" not in row for row in clean.transitions.values())
    words = ["", "a", "b", "ab", "aba", "abab", "ba", "aa"]
    for w in words:
        assert nfa.accepts_input(w) == clean.accepts_input(w)
    assert len(nfa.states) == 4  # original untouched


def test_remove_epsilon_initial_becomes_final():
    clean = _nfa_with_epsilon().remove_epsilon_transitions()
    assert "q0" in clean.final_states
    assert clean.accepts_input("")


def test_remove_epsilon_dfa_returns_self():
    d = _minimal_ends_in_a()
    assert d.remove_epsilon_transitions() is d


def test_is_universal():
    from automata_extensions.fa import ExtendedNFA

    everything = ExtendedDFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q0", "b": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )
    assert everything.is_universal()
    assert not _minimal_ends_in_a().is_universal()
    nfa_all = ExtendedNFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": {"q0"}, "b": {"q0"}}},
        initial_state="q0",
        final_states={"q0"},
    )
    assert nfa_all.is_universal()


def test_is_universal_empty_and_partial():
    empty = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )
    assert not empty.is_universal()
    partial = ExtendedDFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True,
    )
    assert not partial.is_universal()


def _nfa_with_epsilon():
    from automata_extensions.fa import ExtendedNFA

    return ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}, "": {"q3"}},
            "q2": {"b": {"q1"}},
            "q3": {},
        },
        initial_state="q0",
        final_states={"q3"},
    )


def test_remove_epsilon_transitions():
    nfa = _nfa_with_epsilon()
    clean = nfa.remove_epsilon_transitions()
    assert all("" not in row for row in clean.transitions.values())
    words = ["", "a", "b", "ab", "aba", "abab", "ba", "aa"]
    for w in words:
        assert nfa.accepts_input(w) == clean.accepts_input(w)
    assert len(nfa.states) == 4  # original untouched


def test_remove_epsilon_initial_becomes_final():
    clean = _nfa_with_epsilon().remove_epsilon_transitions()
    assert "q0" in clean.final_states
    assert clean.accepts_input("")


def test_remove_epsilon_dfa_returns_self():
    d = _minimal_ends_in_a()
    assert d.remove_epsilon_transitions() is d


def test_is_universal():
    from automata_extensions.fa import ExtendedNFA

    everything = ExtendedDFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q0", "b": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )
    assert everything.is_universal()
    assert not _minimal_ends_in_a().is_universal()
    nfa_all = ExtendedNFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": {"q0"}, "b": {"q0"}}},
        initial_state="q0",
        final_states={"q0"},
    )
    assert nfa_all.is_universal()


def test_is_universal_empty_and_partial():
    empty = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )
    assert not empty.is_universal()
    partial = ExtendedDFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True,
    )
    assert not partial.is_universal()
