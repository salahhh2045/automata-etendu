from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import FrozenSet, Tuple


class Regex:
    """Base class for immutable regular-expression nodes."""

    def nullable(self) -> bool:
        raise NotImplementedError

    def derivative(self, symbol: str) -> Regex:
        raise NotImplementedError

    def simplify(self) -> Regex:
        return self

    def to_dfa(self, input_symbols):
        """Build a DFA by exploring reachable Brzozowski derivatives."""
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


@dataclass(frozen=True)
class EmptySet(Regex):
    def nullable(self) -> bool:
        return False

    def derivative(self, symbol: str) -> Regex:
        return self


@dataclass(frozen=True)
class Epsilon(Regex):
    def nullable(self) -> bool:
        return True

    def derivative(self, symbol: str) -> Regex:
        return EMPTY


@dataclass(frozen=True)
class Symbol(Regex):
    value: str

    def nullable(self) -> bool:
        return False

    def derivative(self, symbol: str) -> Regex:
        return EPSILON if self.value == symbol else EMPTY


@dataclass(frozen=True)
class UnionExpr(Regex):
    terms: FrozenSet[Regex]

    def nullable(self) -> bool:
        return any(term.nullable() for term in self.terms)

    def derivative(self, symbol: str) -> Regex:
        return union(*(term.derivative(symbol) for term in self.terms))

    def simplify(self) -> Regex:
        return union(*(term.simplify() for term in self.terms))


@dataclass(frozen=True)
class ConcatExpr(Regex):
    parts: Tuple[Regex, ...]

    def nullable(self) -> bool:
        return all(part.nullable() for part in self.parts)

    def derivative(self, symbol: str) -> Regex:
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
        return concat(*(part.simplify() for part in self.parts))


@dataclass(frozen=True)
class StarExpr(Regex):
    expression: Regex

    def nullable(self) -> bool:
        return True

    def derivative(self, symbol: str) -> Regex:
        return concat(self.expression.derivative(symbol), self)

    def simplify(self) -> Regex:
        return star(self.expression.simplify())


EMPTY = EmptySet()
EPSILON = Epsilon()


def union(*expressions: Regex) -> Regex:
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
