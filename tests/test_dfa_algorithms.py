from automata_extensions.fa import ExtendedDFA


def test_extended_dfa_is_built():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"b": "q2"},
            "q2": {"a": "q2"},
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )
    assert dfa.accepts_input("ab")
