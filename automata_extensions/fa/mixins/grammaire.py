"""Conversions between finite automata and regular grammars."""

from ..grammar import RegularGrammar


class GrammaireMixin:
    """Regular-grammar conversions for finite automata."""

    __slots__ = ()

    def to_regular_grammar(self):
        """Convert a DFA or NFA to an equivalent right-linear grammar.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        from automata.fa.dfa import DFA
        from automata.fa.gnfa import GNFA
        from automata.fa.nfa import NFA

        if isinstance(self, GNFA):
            raise TypeError("to_regular_grammar is not defined for GNFA")
        if not isinstance(self, (DFA, NFA)):
            raise TypeError("requires a DFA or NFA")

        automate = (
            self.remove_epsilon_transitions()
            if isinstance(self, NFA)
            else self
        )
        ordered_states = sorted(
            automate.states, key=lambda state: (str(state), repr(state))
        )
        names = {
            state: f"N{index}"
            for index, state in enumerate(ordered_states)
        }
        productions = {name: set() for name in names.values()}

        for state in ordered_states:
            source = names[state]
            if state in automate.final_states:
                productions[source].add(())

            for symbol, targets in automate.transitions.get(state, {}).items():
                if isinstance(automate, DFA):
                    targets = (targets,)
                for target in targets:
                    productions[source].add((symbol, names[target]))

        return RegularGrammar(
            nonterminals=frozenset(names.values()),
            terminals=frozenset(automate.input_symbols),
            productions=productions,
            start_symbol=names[automate.initial_state],
        )

    def to_grammar(self):
        """Alias for to_regular_grammar().

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return self.to_regular_grammar()
