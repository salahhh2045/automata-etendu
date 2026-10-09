from automata_extensions.regex import (
    EMPTY,
    EPSILON,
    Symbol,
    concat,
    star,
    union,
)


def test_brzozowski_derivatives_and_nullable():
    expression = concat(Symbol("a"), star(Symbol("b")))

    assert not expression.nullable()
    assert expression.derivative("a").simplify() == star(Symbol("b"))
    assert expression.derivative("b").simplify() == EMPTY
    assert EPSILON.nullable()
    assert star(Symbol("a")).nullable()


def test_regex_ast_simplifies_union_and_concatenation():
    assert union(EMPTY, Symbol("a")) == Symbol("a")
    assert concat(EPSILON, Symbol("a")) == Symbol("a")
    assert star(EMPTY) == EPSILON


def test_symbol_requires_non_empty_string():
    import pytest

    with pytest.raises(ValueError, match="non-empty"):
        Symbol("")

    assert Symbol("token").value == "token"
    assert Symbol("token").to_nfa().accepts_input(("token",))


def test_derivative_dfa_recognizes_regex_language():
    expression = concat(Symbol("a"), star(Symbol("b")))
    automate = expression.to_dfa({"a", "b"})

    assert automate.accepts_input("a")
    assert automate.accepts_input("ab")
    assert automate.accepts_input("abbb")
    assert not automate.accepts_input("")
    assert not automate.accepts_input("b")
    assert not automate.accepts_input("aba")


def test_thompson_nfa_matches_derivative_dfa_for_all_regex_nodes():
    expressions = [
        EMPTY,
        EPSILON,
        Symbol("a"),
        union(Symbol("a"), Symbol("b")),
        concat(Symbol("a"), union(Symbol("b"), EPSILON)),
        star(union(Symbol("a"), concat(Symbol("b"), Symbol("a")))),
    ]
    words = ["", "a", "b", "aa", "ab", "ba", "aba", "baba", "bb"]

    for expression in expressions:
        nfa = expression.to_nfa()
        nfa = type(nfa)(
            states=nfa.states,
            input_symbols={"a", "b"},
            transitions=nfa.transitions,
            initial_state=nfa.initial_state,
            final_states=nfa.final_states,
        )
        dfa = expression.to_dfa({"a", "b"})
        assert nfa.determinize().language_equals(dfa)
        assert all(
            nfa.accepts_input(word) == dfa.accepts_input(word)
            for word in words
        )


def test_thompson_nfa_does_not_mutate_expression():
    expression = concat(Symbol("a"), star(Symbol("b")))
    before = expression

    first = expression.to_nfa()
    second = expression.to_nfa()

    assert expression is before
    assert first.states == second.states
    assert first.initial_state == second.initial_state
    assert first.final_states == second.final_states
    assert first.accepts_input("abbb")
