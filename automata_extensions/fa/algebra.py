from collections import deque
from types import MappingProxyType


class SyntacticMonoid:
    """Transition monoid of the minimal DFA of a regular language."""

    __slots__ = (
        "automaton",
        "states",
        "identity",
        "generators",
        "elements",
    )

    def __init__(self, automaton):
        from automata.fa.dfa import DFA
        from automata.fa.gnfa import GNFA
        from automata.fa.nfa import NFA

        if isinstance(automaton, GNFA):
            raise TypeError("SyntacticMonoid requires a DFA or NFA")
        if not isinstance(automaton, (DFA, NFA)):
            raise TypeError("SyntacticMonoid requires a DFA or NFA")

        dfa = automaton.determinize().complete().minimize()
        ordered_states = tuple(
            sorted(dfa.states, key=lambda state: (str(state), repr(state)))
        )
        state_index = {
            state: index for index, state in enumerate(ordered_states)
        }

        identity = tuple(range(len(ordered_states)))
        generators = {}
        for symbol in sorted(dfa.input_symbols):
            generators[symbol] = tuple(
                state_index[dfa.transitions[state][symbol]]
                for state in ordered_states
            )

        elements = {identity}
        queue = deque([identity])
        while queue:
            current = queue.popleft()
            for generator in generators.values():
                product = self._compose(current, generator)
                if product not in elements:
                    elements.add(product)
                    queue.append(product)

        self.automaton = dfa
        self.states = ordered_states
        self.identity = identity
        self.generators = MappingProxyType(generators)
        self.elements = frozenset(elements)

    @staticmethod
    def _compose(first, second):
        """Transformation for reading first's word, then second's word."""
        return tuple(second[state] for state in first)

    def multiply(self, first, second):
        """Multiply two elements using concatenation order of their words."""
        if first not in self.elements or second not in self.elements:
            raise ValueError("both transformations must belong to this monoid")
        return self._compose(first, second)

    def word_transformation(self, word):
        """Return the monoid element induced by word."""
        result = self.identity
        for symbol in word:
            if symbol not in self.generators:
                raise ValueError(f"symbol {symbol!r} is not in the alphabet")
            result = self._compose(result, self.generators[symbol])
        return result

    def __contains__(self, transformation):
        return transformation in self.elements

    def __len__(self):
        return len(self.elements)


TransitionMonoid = SyntacticMonoid

__all__ = ["SyntacticMonoid", "TransitionMonoid"]
