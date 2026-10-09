from automata_extensions.fa import ExtendedDFA, ExtendedNFA


def test_dfa_to_regular_grammar_and_back():
    automate = ExtendedDFA(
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

    grammar = automate.to_regular_grammar()
    result = grammar.to_nfa()

    assert result.accepts_input("ab")
    assert not result.accepts_input("")
    assert not result.accepts_input("a")
    assert not result.accepts_input("abb")


def test_epsilon_nfa_to_regular_grammar_and_back():
    automate = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q1"}}, "q1": {"a": {"q1"}}},
        initial_state="q0",
        final_states={"q1"},
    )

    result = automate.to_grammar().to_nfa()

    assert result.accepts_input("")
    assert result.accepts_input("a")
    assert result.accepts_input("aaa")
    assert not result.accepts_input("b")

def test_regular_grammar_builds_derivation_tree():
    automate = ExtendedDFA(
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
    grammar = automate.to_regular_grammar()
    tree = grammar.derivation_tree("ab")

    assert tree is not None
    assert tree.yield_word() == "ab"
    assert grammar.parse("ab")
    assert not grammar.parse("a")


def test_regular_grammar_derives_empty_word():
    automate = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q1"}}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
    )
    grammar = automate.to_regular_grammar()
    tree = grammar.derivation_tree("")

    assert tree is not None
    assert tree.yield_word() == ""
    assert grammar.parse("")
