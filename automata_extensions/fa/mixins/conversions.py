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

    def concatenate(self, other):
        """Return an NFA recognizing the concatenation of two languages.

        Complexity
        ----------
        O(|Q1| + |Q2| + |E1| + |E2|)
        """
        from automata.fa.dfa import DFA
        from automata.fa.gnfa import GNFA
        from automata.fa.nfa import NFA

        from ..nfa import ExtendedNFA

        if isinstance(self, GNFA) or isinstance(other, GNFA):
            raise TypeError("concatenate is not defined for GNFA")
        if not isinstance(self, (DFA, NFA)) or not isinstance(
            other, (DFA, NFA)
        ):
            raise TypeError("concatenate requires a DFA or NFA")

        left_map = {state: ("left", state) for state in self.states}
        right_map = {state: ("right", state) for state in other.states}
        transitions = {
            mapped_state: {}
            for mapped_state in (*left_map.values(), *right_map.values())
        }

        def copy_transitions(automaton, state_map):
            is_dfa = isinstance(automaton, DFA)
            for source, row in automaton.transitions.items():
                for symbol, targets in row.items():
                    if is_dfa:
                        targets = (targets,)
                    transitions[state_map[source]].setdefault(
                        symbol, set()
                    ).update(state_map[target] for target in targets)

        copy_transitions(self, left_map)
        copy_transitions(other, right_map)

        for final_state in self.final_states:
            transitions[left_map[final_state]].setdefault("", set()).add(
                right_map[other.initial_state]
            )

        return ExtendedNFA(
            states=set(left_map.values()) | set(right_map.values()),
            input_symbols=set(self.input_symbols) | set(other.input_symbols),
            transitions=transitions,
            initial_state=left_map[self.initial_state],
            final_states={right_map[state] for state in other.final_states},
        )

    def kleene_star(self):
        """Return an NFA recognizing the Kleene star of this language.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        from automata.fa.dfa import DFA
        from automata.fa.gnfa import GNFA
        from automata.fa.nfa import NFA

        from ..nfa import ExtendedNFA

        if isinstance(self, GNFA):
            raise TypeError("kleene_star is not defined for GNFA")
        if not isinstance(self, (DFA, NFA)):
            raise TypeError("kleene_star requires a DFA or NFA")

        state_map = {state: ("state", state) for state in self.states}
        new_initial = ("kleene_star_initial",)
        transitions = {mapped: {} for mapped in state_map.values()}

        is_dfa = isinstance(self, DFA)
        for source, row in self.transitions.items():
            for symbol, targets in row.items():
                if is_dfa:
                    targets = (targets,)
                transitions[state_map[source]].setdefault(
                    symbol, set()
                ).update(state_map[target] for target in targets)

        transitions[new_initial] = {"": {state_map[self.initial_state]}}
        for final_state in self.final_states:
            transitions[state_map[final_state]].setdefault("", set()).add(
                state_map[self.initial_state]
            )

        return ExtendedNFA(
            states=set(state_map.values()) | {new_initial},
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=new_initial,
            final_states={new_initial}
            | {state_map[state] for state in self.final_states},
        )

    def star(self):
        """Alias for kleene_star().

        Complexity
        ----------
        O(|Q| + |E|).
        """
        return self.kleene_star()

    def left_quotient(self, word):
        """Return the automaton for {x | word + x is in the language}.

        Complexity
        ----------
        O(|word| * (|Q| + |E|))
        """
        from automata.fa.dfa import DFA
        from automata.fa.gnfa import GNFA
        from automata.fa.nfa import NFA

        from ..nfa import ExtendedNFA

        if isinstance(self, GNFA):
            raise TypeError("left_quotient is not defined for GNFA")
        if not isinstance(self, (DFA, NFA)):
            raise TypeError("left_quotient requires a DFA or NFA")

        current = set(self.epsilon_closure({self.initial_state}))
        for symbol in word:
            if symbol not in self.input_symbols:
                raise ValueError(f"symbol {symbol!r} is not in the alphabet")
            moved = set()
            for state in current:
                targets = self.transitions.get(state, {}).get(symbol, ())
                if isinstance(self, DFA):
                    if targets is not None:
                        moved.add(targets)
                else:
                    moved.update(targets)
            current = set(self.epsilon_closure(moved))

        state_map = {state: ("quotient", state) for state in self.states}
        new_initial = ("left_quotient_initial",)
        transitions = {mapped: {} for mapped in state_map.values()}

        for source, row in self.transitions.items():
            for symbol, targets in row.items():
                if isinstance(self, DFA):
                    targets = (targets,)
                transitions[state_map[source]][symbol] = {
                    state_map[target] for target in targets
                }

        if current:
            transitions[new_initial] = {
                "": {state_map[state] for state in current}
            }
        else:
            transitions[new_initial] = {}

        return ExtendedNFA(
            states=set(state_map.values()) | {new_initial},
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=new_initial,
            final_states={state_map[state] for state in self.final_states},
        )

    def right_quotient(self, word):
        """Return the automaton for {x | x + word is in the language}.

        Complexity
        ----------
        O(|word| * (|Q| + |E|))
        """
        symbols = tuple(word)
        return self.reverse().left_quotient(
            tuple(reversed(symbols))
        ).reverse()

    def brzozowski_minimize(self):
        """Return a minimal DFA using Brzozowski's algorithm.

        Complexity
        ----------
        Dominated by two subset constructions and DFA minimization.
        """
        from automata.fa.dfa import DFA
        from automata.fa.gnfa import GNFA
        from automata.fa.nfa import NFA

        if isinstance(self, GNFA):
            raise TypeError("brzozowski_minimize is not defined for GNFA")
        if not isinstance(self, (DFA, NFA)):
            raise TypeError("brzozowski_minimize requires a DFA or NFA")

        return (
            self.reverse()
            .determinize()
            .reverse()
            .determinize()
            .minimize()
        )

    def to_regex(self):
        """Return a regular expression equivalent to this automaton.

        Returns
        -------
        str or None
            Regex string, or None for the empty language.

        Complexity
        ----------
        O(|Q|^3) state-elimination operations.
        """
        from automata.fa.dfa import DFA
        from automata.fa.gnfa import GNFA
        from automata.fa.nfa import NFA

        from ..gnfa import ExtendedGNFA
        from ..nfa import ExtendedNFA

        if isinstance(self, GNFA):
            gnfa = self
        elif isinstance(self, DFA):
            nfa = ExtendedNFA(
                states=set(self.states),
                input_symbols=set(self.input_symbols),
                transitions={
                    state: {
                        symbol: {target}
                        for symbol, target in row.items()
                    }
                    for state, row in self.transitions.items()
                },
                initial_state=self.initial_state,
                final_states=set(self.final_states),
            )
            gnfa = ExtendedGNFA.from_nfa(nfa)
        elif isinstance(self, NFA):
            gnfa = ExtendedGNFA.from_nfa(self)
        else:
            raise TypeError("to_regex requires a DFA, NFA, or GNFA")

        while True:
            inner_states = sorted(
                (
                    state for state in gnfa.states
                    if state not in {gnfa.initial_state, gnfa.final_state}
                ),
                key=str,
            )
            if not inner_states:
                break
            gnfa = gnfa.eliminate_state(inner_states[0])

        return gnfa.transitions.get(gnfa.initial_state, {}).get(
            gnfa.final_state
        )

    def to_regex_by_arden(self):
        """Solve the automaton equations with Arden's lemma.

        Returns
        -------
        Regex
            Immutable regular-expression AST.

        Complexity
        ----------
        O(|Q|^3) equation substitutions, excluding regex growth.
        """
        from automata.fa.dfa import DFA
        from automata.fa.gnfa import GNFA
        from automata.fa.nfa import NFA

        from automata_extensions.regex import EMPTY, EPSILON, Symbol, concat, star, union

        if isinstance(self, GNFA):
            raise TypeError("to_regex_by_arden is not defined for GNFA")
        if not isinstance(self, (DFA, NFA)):
            raise TypeError("to_regex_by_arden requires a DFA or NFA")

        automate = self.determinize()
        states = sorted(automate.states, key=str)
        coefficients = {
            source: {target: EMPTY for target in states}
            for source in states
        }
        constants = {
            state: EPSILON if state in automate.final_states else EMPTY
            for state in states
        }

        for source, row in automate.transitions.items():
            for symbol, target in row.items():
                coefficients[source][target] = union(
                    coefficients[source][target],
                    Symbol(symbol),
                )

        initial = automate.initial_state
        active_states = list(states)

        for eliminated in states:
            if eliminated == initial:
                continue

            loop_star = star(coefficients[eliminated][eliminated])
            eliminated_constant = constants[eliminated]

            for source in active_states:
                if source == eliminated:
                    continue

                incoming = coefficients[source][eliminated]
                if incoming == EMPTY:
                    continue

                constants[source] = union(
                    constants[source],
                    concat(incoming, loop_star, eliminated_constant),
                )

                for target in active_states:
                    if target == eliminated:
                        continue
                    coefficients[source][target] = union(
                        coefficients[source][target],
                        concat(
                            incoming,
                            loop_star,
                            coefficients[eliminated][target],
                        ),
                    )

            active_states.remove(eliminated)

        return concat(
            star(coefficients[initial][initial]),
            constants[initial],
        )

    def to_regex_arden(self):
        """Alias for to_regex_by_arden().

        Complexity
        ----------
        O(|Q|^3) equation substitutions, excluding regex growth.
        """
        return self.to_regex_by_arden()

    def residual_automaton(self):
        """Return a minimal DFA representing the language residuals.

        Each state of the minimal DFA corresponds to a distinct left
        quotient of the language.

        Complexity
        ----------
        Dominated by determinization and DFA minimization.
        """
        from automata.fa.dfa import DFA
        from automata.fa.gnfa import GNFA
        from automata.fa.nfa import NFA

        if isinstance(self, GNFA):
            raise TypeError("residual_automaton is not defined for GNFA")
        if not isinstance(self, (DFA, NFA)):
            raise TypeError("residual_automaton requires a DFA or NFA")

        return self.determinize().trim().minimize()
