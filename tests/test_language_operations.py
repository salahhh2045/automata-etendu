from automata_extensions.fa import ExtendedDFA


def make_automata():
    all_a = ExtendedDFA(
        states={"q"},
        input_symbols={"a"},
        transitions={"q": {"a": "q"}},
        initial_state="q",
        final_states={"q"},
    )
    only_empty = ExtendedDFA(
        states={"r0", "r1"},
        input_symbols={"a"},
        transitions={"r0": {"a": "r1"}, "r1": {"a": "r1"}},
        initial_state="r0",
        final_states={"r0"},
    )
    return all_a, only_empty


def test_union():
    all_a, only_empty = make_automata()
    result = all_a.union(only_empty)

    assert result.accepts_input("")
    assert result.accepts_input("a")
    assert result.accepts_input("aaaa")


def test_intersection():
    all_a, only_empty = make_automata()
    result = all_a.intersection(only_empty)

    assert result.accepts_input("")
    assert not result.accepts_input("a")


def test_difference():
    all_a, only_empty = make_automata()
    result = all_a.difference(only_empty)

    assert not result.accepts_input("")
    assert result.accepts_input("a")
    assert result.accepts_input("aaa")

def make_exact_ab_dfa():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "dead"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "dead"},
            "q1": {"a": "dead", "b": "q2"},
            "q2": {"a": "dead", "b": "dead"},
            "dead": {"a": "dead", "b": "dead"},
        },
        initial_state="q0",
        final_states={"q2"},
    )


def test_left_quotient():
    result = make_exact_ab_dfa().left_quotient("a")

    assert result.accepts_input("b")
    assert not result.accepts_input("")
    assert not result.accepts_input("a")
    assert not result.accepts_input("bb")


def test_right_quotient():
    result = make_exact_ab_dfa().right_quotient("b")

    assert result.accepts_input("a")
    assert not result.accepts_input("")
    assert not result.accepts_input("b")
    assert not result.accepts_input("aa")


def test_left_quotient_by_empty_word_preserves_language():
    automate = make_exact_ab_dfa()
    result = automate.left_quotient("")

    assert result.accepts_input("ab")
    assert not result.accepts_input("a")

def test_brzozowski_minimize_dfa():
    automate = make_exact_ab_dfa()
    result = automate.brzozowski_minimize()

    assert result.is_minimal()
    assert result.language_equals(automate)
    assert result.accepts_input("ab")
    assert not result.accepts_input("a")


def test_brzozowski_minimize_nfa():
    from automata_extensions.fa import ExtendedNFA

    automate = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": {"q0", "q1"}, "b": {"q0"}},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
    )
    result = automate.brzozowski_minimize()

    assert result.is_minimal()
    assert result.language_equals(automate.determinize())
    assert result.accepts_input("a")
    assert result.accepts_input("ba")
    assert not result.accepts_input("ab")

def test_language_disjoint():
    all_a, only_empty = make_automata()
    empty = ExtendedDFA(
        states={"dead"},
        input_symbols={"a"},
        transitions={"dead": {"a": "dead"}},
        initial_state="dead",
        final_states=set(),
    )

    assert not all_a.language_disjoint(only_empty)
    assert all_a.language_disjoint(empty)

def test_to_regex_preserves_dfa_language():
    from itertools import product

    from automata.fa.nfa import NFA

    automate = make_exact_ab_dfa()
    regex = automate.to_regex()
    regex_automate = NFA.from_regex(regex, input_symbols={"a", "b"})

    for length in range(5):
        for symbols in product("ab", repeat=length):
            word = "".join(symbols)
            assert regex_automate.accepts_input(word) == automate.accepts_input(word)

def test_to_regex_preserves_nfa_language():
    from itertools import product

    from automata.fa.nfa import NFA
    from automata_extensions.fa import ExtendedNFA

    automate = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": {"q0", "q1"}, "b": {"q0"}},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
    )
    regex = automate.to_regex()
    regex_automate = NFA.from_regex(regex, input_symbols={"a", "b"})

    for length in range(5):
        for symbols in product("ab", repeat=length):
            word = "".join(symbols)
            assert regex_automate.accepts_input(word) == automate.accepts_input(word)


def test_to_regex_returns_none_for_empty_language():
    automate = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )

    assert automate.to_regex() is None

def test_to_regex_by_arden_preserves_dfa_language():
    automate = make_exact_ab_dfa()
    expression = automate.to_regex_by_arden()
    result = expression.to_dfa({"a", "b"})

    assert result.language_equals(automate)


def test_to_regex_by_arden_handles_empty_language():
    automate = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )

    expression = automate.to_regex_by_arden()

    assert not expression.to_dfa({"a"}).accepts_input("a")
    assert not expression.to_dfa({"a"}).accepts_input("")


def test_residual_automaton_preserves_language_and_is_minimal():
    automate = make_exact_ab_dfa()
    result = automate.residual_automaton()

    # The empty residual after an impossible prefix is explicit.
    assert result.is_complete()
    assert result.is_minimal()
    assert result.language_equals(automate)
    assert result.accepts_input("ab")
    assert not result.accepts_input("a")

def test_is_morphism_to_with_renamed_states():
    source = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q1"}},
        initial_state="q0",
        final_states={"q1"},
    )
    target = ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"a"},
        transitions={"p0": {"a": "p1"}, "p1": {"a": "p1"}},
        initial_state="p0",
        final_states={"p1"},
    )

    assert source.is_morphism_to(target, {"q0": "p0", "q1": "p1"})


def test_is_morphism_to_allows_state_fusion():
    source = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}, "q1": {"a": "q1"}},
        initial_state="q0",
        final_states={"q0", "q1"},
    )
    target = ExtendedDFA(
        states={"p"},
        input_symbols={"a"},
        transitions={"p": {"a": "p"}},
        initial_state="p",
        final_states={"p"},
    )

    assert source.is_morphism_to(target, {"q0": "p", "q1": "p"})
