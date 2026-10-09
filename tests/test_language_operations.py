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
