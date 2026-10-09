from automata_extensions.fa import ExtendedDFA, SyntacticMonoid


def test_syntactic_monoid_contains_identity_and_letter_transformations():
    automate = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q1"}},
        initial_state="q0",
        final_states={"q1"},
    )

    monoid = automate.syntactic_monoid()
    letter = monoid.word_transformation("a")

    assert isinstance(monoid, SyntacticMonoid)
    assert len(monoid) == 2
    assert monoid.identity in monoid
    assert letter in monoid
    assert monoid.multiply(monoid.identity, letter) == letter
    assert monoid.multiply(letter, letter) == letter
    assert monoid.word_transformation("aa") == letter
