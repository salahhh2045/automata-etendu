from automata_extensions.fa import ExtendedDFA


def make_dfa(states, transitions, initial_state, final_states):
    return ExtendedDFA(
        states=set(states),
        input_symbols={"a", "b"},
        transitions=transitions,
        initial_state=initial_state,
        final_states=set(final_states),
    )


def test_isomorphism_checks_accessible_and_inaccessible_states():
    left = make_dfa(
        {"start", "accept", "u", "v"},
        {
            "start": {"a": "accept", "b": "start"},
            "accept": {"a": "accept", "b": "start"},
            "u": {"a": "v", "b": "u"},
            "v": {"a": "u", "b": "v"},
        },
        "start",
        {"accept", "v"},
    )
    renamed = make_dfa(
        {"root", "yes", "x", "y"},
        {
            "root": {"a": "yes", "b": "root"},
            "yes": {"a": "yes", "b": "root"},
            "x": {"a": "y", "b": "x"},
            "y": {"a": "x", "b": "y"},
        },
        "root",
        {"yes", "y"},
    )

    assert left.is_isomorphic(renamed)


def test_isomorphism_rejects_different_inaccessible_components():
    left = make_dfa(
        {"q0", "q1", "dead"},
        {
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q1", "b": "q0"},
            "dead": {"a": "dead", "b": "dead"},
        },
        "q0",
        {"q1"},
    )
    different_size = make_dfa(
        {"p0", "p1"},
        {
            "p0": {"a": "p1", "b": "p0"},
            "p1": {"a": "p1", "b": "p0"},
        },
        "p0",
        {"p1"},
    )
    different_component = make_dfa(
        {"p0", "p1", "sink"},
        {
            "p0": {"a": "p1", "b": "p0"},
            "p1": {"a": "p1", "b": "p0"},
            "sink": {"a": "sink", "b": "sink"},
        },
        "p0",
        {"p1", "sink"},
    )

    assert not left.is_isomorphic(different_size)
    assert not left.is_isomorphic(different_component)
