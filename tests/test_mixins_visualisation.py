from automata_extensions.fa import ExtendedDFA, ExtendedNFA, ExtendedGNFA


def test_dot_exports_dfa_states_and_transitions():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    dot = dfa.dot()

    assert dot.startswith("digraph automaton")
    assert "label=q0" in dot
    assert "label=q1" in dot
    assert "label=a" in dot
    assert "shape=doublecircle" in dot


def test_dot_exports_nfa_epsilon_transition():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q1"}}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
    )

    assert 'label="ε"' in nfa.dot()


def test_dot_exports_gnfa():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": {"q1"}}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
    )
    gnfa = ExtendedGNFA.from_nfa(nfa)

    assert gnfa.dot().startswith("digraph automaton")
    assert "label=" in gnfa.dot()


def test_svg_returns_svg_document():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )

    svg = dfa.svg()

    assert isinstance(svg, str)
    assert "<svg" in svg
    assert "q0" in svg


def test_pdf_returns_pdf_document():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )

    pdf = dfa.pdf()

    assert isinstance(pdf, bytes)
    assert pdf.startswith(b"%PDF-")


def test_tikz_exports_dfa_states_and_edges():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    tikz = dfa.tikz()

    assert r"\begin{tikzpicture}" in tikz
    assert "q0" in tikz
    assert "q1" in tikz
    assert "initial" in tikz
    assert "accepting" in tikz
    assert r"\path[->]" in tikz


def test_tikz_exports_nfa_epsilon_transition():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"": {"q1"}}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
    )

    assert r"\(\varepsilon\)" in nfa.tikz()


def test_tikz_exports_gnfa():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": {"q1"}}, "q1": {}},
        initial_state="q0",
        final_states={"q1"},
    )
    gnfa = ExtendedGNFA.from_nfa(nfa)

    assert r"\begin{tikzpicture}" in gnfa.tikz()
