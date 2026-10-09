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


def test_derivative_dfa_recognizes_regex_language():
    expression = concat(Symbol("a"), star(Symbol("b")))
    automate = expression.to_dfa({"a", "b"})

    assert automate.accepts_input("a")
    assert automate.accepts_input("ab")
    assert automate.accepts_input("abbb")
    assert not automate.accepts_input("")
    assert not automate.accepts_input("b")
    assert not automate.accepts_input("aba")
