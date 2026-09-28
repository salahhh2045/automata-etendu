"""Conversions (regex, grammaire, NFA, DFA, ...).."""


class ConversionMixin:
    """Conversions (regex, grammaire, NFA, DFA, ...)."""

    __slots__ = ()

    def determinize(self):
        """
        Return an equivalent complete DFA (subset construction).

        Only the reachable subsets are built, after epsilon-closure.
        The empty subset acts as the sink state. A DFA is returned
        unchanged (automata are immutable).

        Complexity
        ----------
        O(2^|Q| * |Sigma|) in the worst case.
        """
        from collections import deque

        from automata.fa.dfa import DFA
        from automata.fa.gnfa import GNFA

        from ..dfa import ExtendedDFA

        if isinstance(self, DFA):
            return self
        if isinstance(self, GNFA):
            raise NotImplementedError("determinize is not defined for GNFA")
        symbols = sorted(self.input_symbols)
        finals_nfa = set(self.final_states)
        start = frozenset(self.epsilon_closure(frozenset({self.initial_state})))
        states = {start}
        transitions = {}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            row = {}
            for a in symbols:
                moved = set()
                for q in current:
                    moved |= set(self.transitions.get(q, {}).get(a, ()))
                target = frozenset(self.epsilon_closure(frozenset(moved)))
                row[a] = target
                if target not in states:
                    states.add(target)
                    queue.append(target)
            transitions[current] = row
        return ExtendedDFA(
            states=states,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=start,
            final_states={s for s in states if s & finals_nfa},
        )

    def reverse(self):
        """
        Return an NFA recognizing the mirror language.

        All transitions are reversed. A fresh initial state is linked by
        epsilon-transitions to the old final states, and the old initial
        state becomes the only final state. The result is always an NFA.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        from automata.fa.dfa import DFA
        from automata.fa.gnfa import GNFA

        from ..nfa import ExtendedNFA

        if isinstance(self, GNFA):
            raise NotImplementedError("reverse is not defined for GNFA")
        is_dfa = isinstance(self, DFA)
        rev = {q: {} for q in self.states}
        for q in self.states:
            for symbol, target in self.transitions.get(q, {}).items():
                for t in ({target} if is_dfa else target):
                    rev[t].setdefault(symbol, set()).add(q)
        start = self._fresh_state("init")
        rev[start] = {"": set(self.final_states)} if self.final_states else {}
        return ExtendedNFA(
            states=set(self.states) | {start},
            input_symbols=set(self.input_symbols),
            transitions=rev,
            initial_state=start,
            final_states={self.initial_state},
        )

    def remove_epsilon_transitions(self):
        """
        Return an equivalent NFA without epsilon-transitions.

        For each state q and symbol a, the new targets are the
        epsilon-closures of the a-successors of the states in the
        epsilon-closure of q. A state becomes final if its
        epsilon-closure contains a final state. A DFA is returned
        unchanged.

        Complexity
        ----------
        O(|Q|^2 * |Sigma| * |Q|) in this pedagogical version.
        """
        from automata.fa.dfa import DFA
        from automata.fa.gnfa import GNFA

        from ..nfa import ExtendedNFA

        if isinstance(self, DFA):
            return self
        if isinstance(self, GNFA):
            raise NotImplementedError(
                "remove_epsilon_transitions is not defined for GNFA"
            )
        closure = {
            q: frozenset(self.epsilon_closure(frozenset({q})))
            for q in self.states
        }
        transitions = {}
        for q in self.states:
            row = {}
            for a in self.input_symbols:
                targets = set()
                for p in closure[q]:
                    for t in self.transitions.get(p, {}).get(a, ()):
                        targets |= closure[t]
                if targets:
                    row[a] = targets
            transitions[q] = row
        finals = {q for q in self.states if closure[q] & set(self.final_states)}
        return ExtendedNFA(
            states=set(self.states),
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=finals,
        )
