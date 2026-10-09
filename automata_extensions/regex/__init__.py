from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import AbstractSet, FrozenSet, Tuple


class Regex:
    """Base class for immutable regular-expression nodes.

    The supported operators are union, concatenation, and Kleene star.
    """

    def nullable(self) -> bool:
        """Return whether this expression accepts the empty word.

        Complexity
        ----------
        O(|R|) for a recursively evaluated expression.
        """
        raise NotImplementedError

    def derivative(self, symbol: str) -> Regex:
        """Return the Brzozowski derivative with respect to ``symbol``.

        Complexity
        ----------
        O(|R|) AST visits, excluding simplification and output-size growth.
        """
        raise NotImplementedError

    def simplify(self) -> Regex:
        """Return a simplified expression equivalent to this expression.

        Complexity
        ----------
        O(|R|) expected time with hash-based union deduplication.
        """
        return self

    def to_dfa(self, input_symbols: AbstractSet[str]) -> "ExtendedDFA":
        """Build an equivalent DFA by exploring reachable derivatives.

        Complexity
        ----------
        O(2^|R| * |Sigma|) in the worst case, where |R| is the number of
        distinct simplified derivatives.
        """
        from automata_extensions.fa import ExtendedDFA

        alphabet = tuple(sorted(input_symbols, key=str))
        start = self.simplify()
        states = {start}
        transitions = {}
        queue = deque([start])

        while queue:
            expression = queue.popleft()
            row = {}
            for symbol in alphabet:
                target = expression.derivative(symbol).simplify()
                row[symbol] = target
                if target not in states:
                    states.add(target)
                    queue.append(target)
            transitions[expression] = row

        return ExtendedDFA(
            states=states,
            input_symbols=set(alphabet),
            transitions=transitions,
            initial_state=start,
            final_states={state for state in states if state.nullable()},
        )

    def to_nfa(self) -> "ExtendedNFA":
        """Convert this expression to an equivalent epsilon-NFA.

        Uses Thompson's construction. The returned automaton is a fresh
        ``ExtendedNFA`` and this expression is left unchanged.

        Complexity
        ----------
        O(|R|) states and transitions, where |R| is the AST size.
        """
        from itertools import count

        from automata_extensions.fa import ExtendedNFA

        state_ids = count()
        states = set()
        transitions = {}

        def new_state():
            state = next(state_ids)
            states.add(state)
            transitions[state] = {}
            return state

        def add_edge(source, symbol, target):
            transitions[source].setdefault(symbol, set()).add(target)

        def build(expression):
            if isinstance(expression, EmptySet):
                return new_state(), new_state()

            if isinstance(expression, Epsilon):
                start, end = new_state(), new_state()
                add_edge(start, "", end)
                return start, end

            if isinstance(expression, Symbol):
                start, end = new_state(), new_state()
                add_edge(start, expression.value, end)
                return start, end

            if isinstance(expression, UnionExpr):
                start, end = new_state(), new_state()
                for term in sorted(expression.terms, key=repr):
                    term_start, term_end = build(term)
                    add_edge(start, "", term_start)
                    add_edge(term_end, "", end)
                return start, end

            if isinstance(expression, ConcatExpr):
                fragments = [build(part) for part in expression.parts]
                for (_, left_end), (right_start, _) in zip(
                    fragments, fragments[1:]
                ):
                    add_edge(left_end, "", right_start)
                return fragments[0][0], fragments[-1][1]

            if isinstance(expression, StarExpr):
                start, end = new_state(), new_state()
                inner_start, inner_end = build(expression.expression)
                add_edge(start, "", end)
                add_edge(start, "", inner_start)
                add_edge(inner_end, "", inner_start)
                add_edge(inner_end, "", end)
                return start, end

            raise TypeError(
                f"unsupported regular-expression node: {type(expression)!r}"
            )

        expression = self.simplify()
        start, end = build(expression)
        alphabet = set()
        pending = [expression]
        while pending:
            node = pending.pop()
            if isinstance(node, Symbol):
                alphabet.add(node.value)
            elif isinstance(node, UnionExpr):
                pending.extend(node.terms)
            elif isinstance(node, ConcatExpr):
                pending.extend(node.parts)
            elif isinstance(node, StarExpr):
                pending.append(node.expression)

        return ExtendedNFA(
            states=states,
            input_symbols=alphabet,
            transitions=transitions,
            initial_state=start,
            final_states={end},
        )


@dataclass(frozen=True)
class EmptySet(Regex):
    """The empty language, which accepts no words."""

    def nullable(self) -> bool:
        """The empty language does not accept epsilon.

        Complexity
        ----------
        O(1).
        """
        return False

    def derivative(self, symbol: str) -> Regex:
        """The derivative of the empty language is itself.

        Complexity
        ----------
        O(1).
        """
        return self


@dataclass(frozen=True)
class Epsilon(Regex):
    """The language containing only the empty word."""

    def nullable(self) -> bool:
        """Epsilon accepts the empty word.

        Complexity
        ----------
        O(1).
        """
        return True

    def derivative(self, symbol: str) -> Regex:
        """Epsilon has an empty derivative for every symbol.

        Complexity
        ----------
        O(1).
        """
        return EMPTY


@dataclass(frozen=True)
class Symbol(Regex):
    """A regular-expression node that accepts one alphabet symbol."""

    value: str

    def __post_init__(self) -> None:
        """Reject values that cannot represent an input symbol."""
        if not isinstance(self.value, str) or not self.value:
            raise ValueError("a regex symbol must be a non-empty string")

    def nullable(self) -> bool:
        """A symbol does not accept the empty word.

        Complexity
        ----------
        O(1).
        """
        return False

    def derivative(self, symbol: str) -> Regex:
        """Return epsilon for a matching symbol, otherwise the empty set.

        Complexity
        ----------
        O(1).
        """
        return EPSILON if self.value == symbol else EMPTY


@dataclass(frozen=True)
class UnionExpr(Regex):
    """The union of a finite set of regular expressions."""

    terms: FrozenSet[Regex]

    def nullable(self) -> bool:
        """Return whether at least one term accepts epsilon.

        Complexity
        ----------
        O(number of union terms × cost of nullable on a term).
        """
        return any(term.nullable() for term in self.terms)

    def derivative(self, symbol: str) -> Regex:
        """Return the union of the derivatives of all terms.

        Complexity
        ----------
        Linear in the number of terms, excluding output-size growth.
        """
        return union(*(term.derivative(symbol) for term in self.terms))

    def simplify(self) -> Regex:
        """Simplify every term and flatten nested unions.

        Complexity
        ----------
        O(|R|) expected time with hash-based deduplication.
        """
        return union(*(term.simplify() for term in self.terms))


@dataclass(frozen=True)
class ConcatExpr(Regex):
    """The concatenation of an ordered tuple of expressions."""

    parts: Tuple[Regex, ...]

    def nullable(self) -> bool:
        """Return whether every part accepts epsilon.

        Complexity
        ----------
        O(number of concatenated parts × cost of nullable on a part).
        """
        return all(part.nullable() for part in self.parts)

    def derivative(self, symbol: str) -> Regex:
        """Compute the concatenation derivative using nullable prefixes.

        Complexity
        ----------
        O(|R|) AST visits, excluding simplification and output-size growth.
        """
        terms = []
        prefix_nullable = True

        for index, part in enumerate(self.parts):
            if not prefix_nullable:
                break
            terms.append(
                concat(
                    part.derivative(symbol),
                    *self.parts[index + 1:],
                )
            )
            prefix_nullable = prefix_nullable and part.nullable()

        return union(*terms)

    def simplify(self) -> Regex:
        """Simplify every part and flatten nested concatenations.

        Complexity
        ----------
        O(|R|) expected time.
        """
        return concat(*(part.simplify() for part in self.parts))


@dataclass(frozen=True)
class StarExpr(Regex):
    """The Kleene closure of a regular expression."""

    expression: Regex

    def nullable(self) -> bool:
        """A Kleene star always accepts epsilon.

        Complexity
        ----------
        O(1).
        """
        return True

    def derivative(self, symbol: str) -> Regex:
        """Return the derivative of the body followed by the same star.

        Complexity
        ----------
        O(|R|) AST visits, excluding simplification and output-size growth.
        """
        return concat(self.expression.derivative(symbol), self)

    def simplify(self) -> Regex:
        """Simplify the body and remove redundant nested stars.

        Complexity
        ----------
        O(|R|) expected time.
        """
        return star(self.expression.simplify())


EMPTY = EmptySet()
EPSILON = Epsilon()


def union(*expressions: Regex) -> Regex:
    """Construct a flattened union, removing duplicate and empty terms.

    Complexity
    ----------
    O(total input AST size) expected time with hash-based deduplication.
    """
    terms = set()
    for expression in expressions:
        if not isinstance(expression, Regex):
            raise TypeError("union expects Regex expressions")
        expression = expression.simplify()
        if isinstance(expression, EmptySet):
            continue
        if isinstance(expression, UnionExpr):
            terms.update(expression.terms)
        else:
            terms.add(expression)

    if not terms:
        return EMPTY
    if len(terms) == 1:
        return next(iter(terms))
    return UnionExpr(frozenset(terms))


def concat(*expressions: Regex) -> Regex:
    """Construct a flattened concatenation, applying epsilon/empty rules.

    Complexity
    ----------
    O(total input AST size).
    """
    parts = []
    for expression in expressions:
        if not isinstance(expression, Regex):
            raise TypeError("concat expects Regex expressions")
        expression = expression.simplify()
        if isinstance(expression, EmptySet):
            return EMPTY
        if isinstance(expression, Epsilon):
            continue
        if isinstance(expression, ConcatExpr):
            parts.extend(expression.parts)
        else:
            parts.append(expression)

    if not parts:
        return EPSILON
    if len(parts) == 1:
        return parts[0]
    return ConcatExpr(tuple(parts))


def star(expression: Regex) -> Regex:
    """Construct a simplified Kleene-star expression.

    Complexity
    ----------
    O(1), excluding simplification of the input expression.
    """
    if not isinstance(expression, Regex):
        raise TypeError("star expects a Regex expression")
    expression = expression.simplify()
    if isinstance(expression, (EmptySet, Epsilon)):
        return EPSILON
    if isinstance(expression, StarExpr):
        return expression
    return StarExpr(expression)


__all__ = [
    "Regex",
    "EmptySet",
    "Epsilon",
    "Symbol",
    "UnionExpr",
    "ConcatExpr",
    "StarExpr",
    "EMPTY",
    "EPSILON",
    "union",
    "concat",
    "star",
]
