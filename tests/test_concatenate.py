from automata_extensions.fa import ExtendedDFA, ExtendedNFA


def test_concatenate_dfas():
    left = ExtendedDFA(
        states={"l0", "l1"},
        input_symbols={"a"},
        transitions={"l0": {"a": "l1"}, "l1": {}},
        initial_state="l0",
        final_states={"l1"},
        allow_partial=True,
    )
    right = ExtendedDFA(
        states={"r0", "r1"},
        input_symbols={"b"},
        transitions={"r0": {"b": "r1"}, "r1": {}},
        initial_state="r0",
        final_states={"r1"},
        allow_partial=True,
    )

    result = left.concatenate(right)

    assert isinstance(result, ExtendedNFA)
    assert result.accepts_input("ab")
    assert not result.accepts_input("")
    assert not result.accepts_input("a")
    assert not result.accepts_input("b")
    assert not result.accepts_input("aba")


def test_concatenate_handles_epsilon_transitions():
    left = ExtendedNFA(
        states={"l0", "l1"},
        input_symbols={"a"},
        transitions={"l0": {"": {"l1"}}, "l1": {}},
        initial_state="l0",
        final_states={"l1"},
    )
    right = ExtendedNFA(
        states={"r0"},
        input_symbols={"b"},
        transitions={"r0": {"b": {"r0"}}},
        initial_state="r0",
        final_states={"r0"},
    )

    result = left.concatenate(right)

    assert result.accepts_input("")
    assert result.accepts_input("b")
    assert result.accepts_input("bbb")
    assert not result.accepts_input("a")

def test_kleene_star_accepts_repetitions_and_empty_word():
    automate = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    result = automate.kleene_star()

    assert result.accepts_input("")
    assert result.accepts_input("a")
    assert result.accepts_input("aa")
    assert result.accepts_input("aaa")
    assert len(automate.states) == 2


def test_kleene_star_of_empty_language_accepts_only_empty_word():
    automate = ExtendedNFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": {"q0"}}},
        initial_state="q0",
        final_states=set(),
    )

    result = automate.star()

    assert result.accepts_input("")
    assert not result.accepts_input("a")
