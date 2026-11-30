"""Algorithmes d'analyse des automates finis (graphe sous-jacent)."""
from collections import deque
from typing import FrozenSet

from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA


class AnalyseMixin:
    """Algorithmes d'analyse (accessibilite, cycles, ...)."""

    __slots__ = ()

    def _successors(self, state) -> FrozenSet:
        """
        Return the states reachable from `state` in exactly one transition.

        This is the only place that knows how transitions are stored:
        DFA (symbol -> state), NFA (symbol -> set of states, epsilon
        included) and GNFA (state -> regex or None).

        Parameters
        ----------
        state
            A state of the automaton.

        Returns
        -------
        frozenset
            Direct successors of `state` (empty if it has no transition).

        Complexity
        ----------
        O(deg(state))
        """
        row = self.transitions.get(state, {})
        if isinstance(self, GNFA):
            return frozenset(t for t, regex in row.items() if regex is not None)
        if isinstance(self, NFA):
            return frozenset(t for targets in row.values() for t in targets)
        return frozenset(row.values())

    def accessible_states(self) -> FrozenSet:
        """
        Compute the set of accessible states.

        A state is accessible if it can be reached from the initial state
        by following transitions (epsilon transitions included). Breadth-first
        search from the initial state.

        Returns
        -------
        frozenset
            States reachable from the initial state (initial state included).

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory,
        Languages and Computation.
        """
        visited = {self.initial_state}
        queue = deque([self.initial_state])
        while queue:
            q = queue.popleft()
            for r in self._successors(q):
                if r not in visited:
                    visited.add(r)
                    queue.append(r)
        return frozenset(visited)

    def _accepting_states(self) -> FrozenSet:
        """
        Return the set of accepting states, whatever the automaton type.

        A GNFA has a single `final_state`; DFA and NFA have `final_states`.

        Returns
        -------
        frozenset
            Accepting states.

        Complexity
        ----------
        O(1)
        """
        if isinstance(self, GNFA):
            return frozenset({self.final_state})
        return frozenset(self.final_states)

    def coaccessible_states(self) -> FrozenSet:
        """
        Compute the set of coaccessible states.

        A state is coaccessible if an accepting state can be reached from
        it. Builds the reversed graph, then runs a breadth-first search
        from the accepting states.

        Returns
        -------
        frozenset
            States from which an accepting state is reachable (accepting
            states included).

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory,
        Languages and Computation.
        """
        predecessors = {q: set() for q in self.states}
        for q in self.states:
            for r in self._successors(q):
                predecessors[r].add(q)

        visited = set(self._accepting_states())
        queue = deque(visited)
        while queue:
            r = queue.popleft()
            for q in predecessors[r]:
                if q not in visited:
                    visited.add(q)
                    queue.append(q)
        return frozenset(visited)

    def useful_states(self) -> FrozenSet:
        """
        Compute the set of useful states.

        A state is useful if it is both accessible and coaccessible, i.e.
        it lies on some path from the initial state to an accepting state.

        Returns
        -------
        frozenset
            Intersection of accessible and coaccessible states.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return self.accessible_states() & self.coaccessible_states()

    def is_trim(self) -> bool:
        """
        Test whether the automaton is trim.

        An automaton is trim when all its states are useful.

        Returns
        -------
        bool
            True if every state is accessible and coaccessible.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return frozenset(self.states) == self.useful_states()

    def induced_subautomaton(self, states):
        """
        Extract the sub-automaton induced by a set of states.

        Keeps only the given states, the transitions between them, and the
        accepting states among them. The original automaton is not modified.

        Parameters
        ----------
        states
            Iterable of states to keep. Must contain the initial state and
            only states of the automaton.

        Returns
        -------
        Automaton of the same type as `self`
            The restricted automaton (a partial DFA if `self` is a DFA).

        Raises
        ------
        ValueError
            If `states` misses the initial state or has unknown states.
        NotImplementedError
            For a GNFA, whose transition function must stay complete.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        if isinstance(self, GNFA):
            raise NotImplementedError(
                "induced_subautomaton is not defined for a GNFA "
                "(its transition function must be complete)."
            )
        keep = frozenset(states)
        if self.initial_state not in keep:
            raise ValueError("the initial state must be kept")
        if not keep <= frozenset(self.states):
            raise ValueError("unknown states: %s" % sorted(keep - frozenset(self.states), key=str))

        finals = frozenset(self.final_states) & keep
        if isinstance(self, NFA):
            transitions = {}
            for q in keep:
                row = {}
                for symbol, targets in self.transitions.get(q, {}).items():
                    kept = frozenset(targets) & keep
                    if kept:
                        row[symbol] = kept
                transitions[q] = row
            return type(self)(
                states=keep,
                input_symbols=self.input_symbols,
                transitions=transitions,
                initial_state=self.initial_state,
                final_states=finals,
            )
        transitions = {
            q: {
                symbol: r
                for symbol, r in self.transitions.get(q, {}).items()
                if r in keep
            }
            for q in keep
        }
        return type(self)(
            states=keep,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=finals,
            allow_partial=True,
        )

    def trim(self):
        """
        Compute the trim (emonde) automaton.

        Removes every state that is not useful (not accessible or not
        coaccessible). The initial state is always kept, so an automaton
        with an empty language becomes a single non-accepting state.

        Returns
        -------
        Automaton of the same type as `self`
            A new automaton recognizing the same language.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory,
        Languages and Computation.
        """
        keep = self.useful_states() | {self.initial_state}
        return self.induced_subautomaton(keep)

    def _edges(self, state):
        """
        Yield (target, is_epsilon) for each transition leaving `state`.

        Complexity
        ----------
        O(deg(state))
        """
        row = self.transitions.get(state, {})
        if isinstance(self, GNFA):
            for t, regex in row.items():
                if regex is not None:
                    yield t, regex == ""
        elif isinstance(self, NFA):
            for symbol, targets in row.items():
                for t in targets:
                    yield t, symbol == ""
        else:
            for t in row.values():
                yield t, False

    def _reachable_within(self, start, allowed) -> FrozenSet:
        """
        States reachable from `start` using only states in `allowed`.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        visited = {start}
        queue = deque([start])
        while queue:
            q = queue.popleft()
            for r in self._successors(q):
                if r in allowed and r not in visited:
                    visited.add(r)
                    queue.append(r)
        return frozenset(visited)

    def is_empty(self) -> bool:
        """
        Decide whether the language is empty.

        The language is empty iff no accepting state is accessible.

        Returns
        -------
        bool
            True if the recognized language is empty.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return not (self.accessible_states() & self._accepting_states())

    def is_finite(self) -> bool:
        """
        Decide whether the language is finite.

        The language is infinite iff a useful state lies on a cycle of
        useful states that contains at least one non-epsilon transition.

        Returns
        -------
        bool
            True if the recognized language is finite (empty included).

        Complexity
        ----------
        For a DFA or NFA: O((1 + |E|) * (|Q| + |E|)).
        For a GNFA, state elimination can produce an exponential regex.
        """
        if isinstance(self, GNFA):
            from ..nfa import ExtendedNFA

            expression = self.to_regex()
            if expression in (None, ""):
                return True
            nfa = ExtendedNFA.from_regex(expression, input_symbols=self.input_symbols)
            return nfa.is_finite()
        useful = self.useful_states()
        for u in useful:
            for v, is_eps in self._edges(u):
                if v in useful and not is_eps:
                    if u in self._reachable_within(v, useful):
                        return False
        return True

    def strongly_connected_components(self) -> FrozenSet:
        """
        Compute the strongly connected components (Tarjan, iterative).

        Returns
        -------
        frozenset of frozenset
            The partition of the states into SCCs.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Tarjan, Depth-first search and linear graph algorithms, 1972.
        """
        index = {}
        low = {}
        on_stack = set()
        stack = []
        result = []
        counter = 0
        for root in self.states:
            if root in index:
                continue
            work = [(root, iter(self._successors(root)))]
            index[root] = low[root] = counter
            counter += 1
            stack.append(root)
            on_stack.add(root)
            while work:
                v, it = work[-1]
                advanced = False
                for w in it:
                    if w not in index:
                        index[w] = low[w] = counter
                        counter += 1
                        stack.append(w)
                        on_stack.add(w)
                        work.append((w, iter(self._successors(w))))
                        advanced = True
                        break
                    if w in on_stack:
                        low[v] = min(low[v], index[w])
                if advanced:
                    continue
                work.pop()
                if work:
                    parent = work[-1][0]
                    low[parent] = min(low[parent], low[v])
                if low[v] == index[v]:
                    component = set()
                    while True:
                        w = stack.pop()
                        on_stack.discard(w)
                        component.add(w)
                        if w == v:
                            break
                    result.append(frozenset(component))
        return frozenset(result)

    def has_cycle(self) -> bool:
        """
        Test whether the transition graph contains a cycle.

        A cycle is an SCC with two or more states, or a self-loop.

        Returns
        -------
        bool
            True if some cycle exists (epsilon transitions included).

        Complexity
        ----------
        O(|Q| + |E|)
        """
        for scc in self.strongly_connected_components():
            if len(scc) > 1:
                return True
            (q,) = scc
            if q in self._successors(q):
                return True
        return False

    def has_cycle_from(self, state) -> bool:
        """
        Test whether a cycle is reachable from `state`.

        Restricts the search to the subgraph reachable from `state`.

        Parameters
        ----------
        state
            Starting state.

        Returns
        -------
        bool
            True if a cycle exists among the states reachable from `state`.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        reach = self._reachable_within(state, frozenset(self.states))
        for scc in self.strongly_connected_components():
            if not scc <= reach:
                continue
            if len(scc) > 1:
                return True
            (q,) = scc
            if q in self._successors(q):
                return True
        return False

    def bfs(self, start=None):
        """
        Breadth-first traversal from `start` (default: initial state).

        Returns
        -------
        list
            States in BFS visiting order (ties broken by sorted order).

        Complexity
        ----------
        O(|Q| + |E|)
        """
        start = self.initial_state if start is None else start
        visited = {start}
        order = [start]
        queue = deque([start])
        while queue:
            q = queue.popleft()
            for r in sorted(self._successors(q), key=str):
                if r not in visited:
                    visited.add(r)
                    order.append(r)
                    queue.append(r)
        return order

    def dfs(self, start=None):
        """
        Iterative depth-first traversal from `start` (default: initial).

        Returns
        -------
        list
            States in DFS visiting order (ties broken by sorted order).

        Complexity
        ----------
        O(|Q| + |E|)
        """
        start = self.initial_state if start is None else start
        visited = set()
        order = []
        stack = [start]
        while stack:
            q = stack.pop()
            if q in visited:
                continue
            visited.add(q)
            order.append(q)
            for r in sorted(self._successors(q), key=str, reverse=True):
                if r not in visited:
                    stack.append(r)
        return order

    def dfs_recursive(self, start=None):
        """
        Recursive depth-first traversal from `start` (default: initial).

        Returns
        -------
        list
            States in DFS visiting order (same order as `dfs`).

        Complexity
        ----------
        O(|Q| + |E|)
        """
        start = self.initial_state if start is None else start
        visited = set()
        order = []

        def visit(q):
            visited.add(q)
            order.append(q)
            for r in sorted(self._successors(q), key=str):
                if r not in visited:
                    visit(r)

        visit(start)
        return order

    def reachable_from(self, state) -> FrozenSet:
        """
        States reachable from `state` (itself included).

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return frozenset(self.bfs(state))

    def predecessors(self, state) -> FrozenSet:
        """
        States having a transition to `state`.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return frozenset(q for q in self.states if state in self._successors(q))

    def is_accessible(self, state) -> bool:
        """
        Test whether `state` is accessible.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return state in self.accessible_states()

    def is_coaccessible(self, state) -> bool:
        """
        Test whether `state` is coaccessible.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return state in self.coaccessible_states()


    def _fresh_state(self, base="sink"):
        """
        Return a state name not used by the automaton.

        Complexity
        ----------
        O(|Q|)
        """
        name = base
        while name in self.states:
            name += "_"
        return name

    def is_deterministic(self) -> bool:
        """
        Test whether the automaton is deterministic.

        A DFA always is. An NFA is deterministic when it has no epsilon
        transition and at most one target per (state, symbol).

        Complexity
        ----------
        O(|E|)
        """
        if isinstance(self, GNFA):
            return False
        if not isinstance(self, NFA):
            return True
        for row in self.transitions.values():
            for symbol, targets in row.items():
                if symbol == "" and targets:
                    return False
                if len(targets) > 1:
                    return False
        return True

    def is_complete(self) -> bool:
        """
        Test whether every state has a transition for every symbol.

        Complexity
        ----------
        O(|Q| * |Sigma|)
        """
        if isinstance(self, GNFA):
            raise NotImplementedError("is_complete is not defined for a GNFA")
        for q in self.states:
            row = self.transitions.get(q, {})
            for a in self.input_symbols:
                if isinstance(self, NFA):
                    if not row.get(a):
                        return False
                elif a not in row:
                    return False
        return True

    def complete(self):
        """
        Complete the automaton with a sink state.

        Adds a fresh non-accepting sink state and every missing
        transition towards it. Returns `self` if already complete.

        Complexity
        ----------
        O(|Q| * |Sigma|)
        """
        if isinstance(self, GNFA):
            raise NotImplementedError("complete is not defined for a GNFA")
        if self.is_complete():
            return self
        sink = self._fresh_state()
        states = frozenset(self.states) | {sink}
        if isinstance(self, NFA):
            transitions = {}
            for q in states:
                row = dict(self.transitions.get(q, {}))
                for a in self.input_symbols:
                    if not row.get(a):
                        row[a] = frozenset({sink})
                transitions[q] = row
        else:
            transitions = {}
            for q in states:
                row = self.transitions.get(q, {})
                transitions[q] = {
                    a: row.get(a, sink) for a in self.input_symbols
                }
        return type(self)(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=self.final_states,
        )

    def complement(self):
        """
        Compute the complement automaton (DFA only).

        Completes the automaton, then swaps accepting and non-accepting
        states.

        Complexity
        ----------
        O(|Q| * |Sigma|)
        """
        if isinstance(self, GNFA) or self.is_deterministic() is False:
            raise NotImplementedError(
                "complement requires a deterministic automaton"
            )
        full = self.complete()
        return type(full)(
            states=full.states,
            input_symbols=full.input_symbols,
            transitions=full.transitions,
            initial_state=full.initial_state,
            final_states=frozenset(full.states) - frozenset(full.final_states),
        )

    def epsilon_closure(self, states) -> FrozenSet:
        """
        Epsilon-closure of a single state or an iterable of states.

        A registered hashable state is interpreted as one state. To
        explicitly pass a collection, wrap its members in a list or set.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        try:
            single = not isinstance(states, set) and states in self.states
        except TypeError:
            single = False
        closure = {states} if single else set(states)
        if not closure <= self.states:
            raise ValueError("epsilon_closure received an unknown state")
        stack = list(closure)
        if isinstance(self, NFA):
            while stack:
                q = stack.pop()
                for r in self.transitions.get(q, {}).get("", ()):
                    if r not in closure:
                        closure.add(r)
                        stack.append(r)
        return frozenset(closure)

    def trace(self, word):
        """
        Execution trace of `word`.

        DFA: list of visited states (ends with None if blocked).
        NFA: list of frozensets of active states after each symbol
        (epsilon-closed), starting with the initial closure.

        Complexity
        ----------
        O(|word| * (|Q| + |E|))
        """
        if isinstance(self, GNFA):
            raise NotImplementedError("trace is not defined for a GNFA")
        if isinstance(self, NFA):
            current = self.epsilon_closure({self.initial_state})
            steps = [current]
            for a in word:
                nxt = set()
                for q in current:
                    nxt |= set(self.transitions.get(q, {}).get(a, ()))
                current = self.epsilon_closure(nxt)
                steps.append(current)
            return steps
        q = self.initial_state
        steps = [q]
        for a in word:
            q = self.transitions.get(q, {}).get(a)
            steps.append(q)
            if q is None:
                break
        return steps

    def product(self, other, accept="and"):
        """
        Product automaton of two DFAs (lazy construction).

        Only the pairs of states reachable from the pair of initial
        states are built. Both automata are completed first, so the
        result is complete. The `accept` parameter chooses the final
        pairs (p, q):

        - "and":  p and q are final   (intersection)
        - "or":   p or q is final     (union)
        - "diff": p final, q not      (difference)
        - "xor":  exactly one is final

        Parameters
        ----------
        other
            A DFA over the same alphabet as `self`.
        accept : str
            One of "and", "or", "diff", "xor".

        Returns
        -------
        Automaton of the same type as `self`, whose states are pairs.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|)
        """
        from collections import deque

        if isinstance(self, (NFA, GNFA)) or isinstance(other, (NFA, GNFA)):
            raise NotImplementedError("product requires two DFAs")
        if set(self.input_symbols) != set(other.input_symbols):
            raise ValueError("product requires the same alphabet")
        rules = {
            "and": lambda p, q: p and q,
            "or": lambda p, q: p or q,
            "diff": lambda p, q: p and not q,
            "xor": lambda p, q: p != q,
        }
        if accept not in rules:
            raise ValueError("accept must be one of " + ", ".join(rules))
        a = self.complete()
        b = other.complete()
        start = (a.initial_state, b.initial_state)
        states = {start}
        queue = deque([start])
        transitions = {}
        while queue:
            p, q = queue.popleft()
            row = {}
            for s in self.input_symbols:
                nxt = (a.transitions[p][s], b.transitions[q][s])
                row[s] = nxt
                if nxt not in states:
                    states.add(nxt)
                    queue.append(nxt)
            transitions[(p, q)] = row
        finals = {
            (p, q)
            for (p, q) in states
            if rules[accept](p in a.final_states, q in b.final_states)
        }
        return type(self)(
            states=frozenset(states),
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=start,
            final_states=frozenset(finals),
        )

    def language_subset(self, other) -> bool:
        """
        Test whether L(self) is included in L(other).

        The difference product only contains reachable pairs, so the
        inclusion holds exactly when it has no final state.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|)
        """
        return not self.product(other, "diff").final_states

    def language_equals(self, other) -> bool:
        """
        Test whether L(self) = L(other) (double inclusion).

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|)
        """
        return self.language_subset(other) and other.language_subset(self)

    def is_isomorphic(self, other) -> bool:
        """
        Test whether two DFAs are isomorphic (equal up to renaming).

        The bijection preserves the initial state, final-state status,
        alphabet-labeled transitions, and inaccessible states. Candidate
        states are pruned by their local transition and in-degree profiles.

        Complexity
        ----------
        O(|Q|! * |Q| * |Sigma|) in the worst case; local signatures prune
        most candidate mappings in typical automata.
        """
        if isinstance(self, (NFA, GNFA)) or isinstance(other, (NFA, GNFA)):
            raise NotImplementedError("is_isomorphic requires two DFAs")
        if set(self.input_symbols) != set(other.input_symbols):
            raise ValueError("is_isomorphic requires the same alphabet")
        if len(self.states) != len(other.states):
            return False

        symbols = tuple(sorted(self.input_symbols, key=str))

        def signatures(automaton):
            incoming = {state: {symbol: 0 for symbol in symbols}
                        for state in automaton.states}
            for row in automaton.transitions.values():
                for symbol, target in row.items():
                    incoming[target][symbol] += 1
            return {
                state: (
                    state in automaton.final_states,
                    frozenset(automaton.transitions.get(state, {})),
                    tuple(incoming[state][symbol] for symbol in symbols),
                )
                for state in automaton.states
            }

        left_signatures = signatures(self)
        right_signatures = signatures(other)
        candidates = {
            state: tuple(
                target
                for target in other.states
                if left_signatures[state] == right_signatures[target]
            )
            for state in self.states
        }
        if any(not options for options in candidates.values()):
            return False

        def compatible(source, target, mapping, inverse):
            if left_signatures[source] != right_signatures[target]:
                return False

            source_row = self.transitions.get(source, {})
            target_row = other.transitions.get(target, {})
            for symbol, next_source in source_row.items():
                next_target = target_row[symbol]
                if (
                    next_source in mapping
                    and mapping[next_source] != next_target
                ):
                    return False
                if (
                    next_target in inverse
                    and inverse[next_target] != next_source
                ):
                    return False

            for mapped_source, mapped_target in mapping.items():
                mapped_source_row = self.transitions.get(mapped_source, {})
                mapped_target_row = other.transitions.get(mapped_target, {})
                for symbol in symbols:
                    if mapped_source_row.get(symbol) == source:
                        if mapped_target_row.get(symbol) != target:
                            return False
                    if source_row.get(symbol) == mapped_source:
                        if target_row.get(symbol) != mapped_target:
                            return False
            return True

        def search(mapping, inverse):
            if len(mapping) == len(self.states):
                return True

            remaining = [state for state in self.states if state not in mapping]
            source = min(
                remaining,
                key=lambda state: sum(
                    target not in inverse
                    and compatible(state, target, mapping, inverse)
                    for target in candidates[state]
                ),
            )
            for target in candidates[source]:
                if target in inverse or not compatible(
                    source, target, mapping, inverse
                ):
                    continue
                mapping[source] = target
                inverse[target] = source
                if search(mapping, inverse):
                    return True
                del mapping[source]
                del inverse[target]
            return False

        initial_mapping = {self.initial_state: other.initial_state}
        if not compatible(
            self.initial_state,
            other.initial_state,
            initial_mapping,
            {other.initial_state: self.initial_state},
        ):
            return False
        return search(
            initial_mapping,
            {other.initial_state: self.initial_state},
        )

    def _require_dfa(self, name):
        """Raise NotImplementedError if self is not a DFA."""
        if isinstance(self, (NFA, GNFA)):
            raise NotImplementedError(f"{name} requires a DFA")

    def _nerode_data(self):
        """
        Table-filling algorithm on the accessible states.

        If the DFA is partial, a virtual sink state None is added so that
        missing transitions are handled like transitions to a dead state.

        Returns
        -------
        tuple
            (universe, marked) where marked is the set of distinguishable
            pairs (as frozensets).

        Complexity
        ----------
        O(|Q|^2 * |Sigma| * |Q|^2) in this naive version.
        """
        self._require_dfa("Myhill-Nerode computation")
        symbols = sorted(self.input_symbols)
        reachable = set(self.accessible_states())
        partial = any(
            s not in self.transitions.get(q, {})
            for q in reachable
            for s in symbols
        )
        universe = list(reachable) + ([None] if partial else [])

        def delta(q, s):
            if q is None:
                return None
            return self.transitions.get(q, {}).get(s)

        def is_final(q):
            return q is not None and q in self.final_states

        marked = set()
        for i, p in enumerate(universe):
            for q in universe[i + 1:]:
                if is_final(p) != is_final(q):
                    marked.add(frozenset({p, q}))
        changed = True
        while changed:
            changed = False
            for i, p in enumerate(universe):
                for q in universe[i + 1:]:
                    pair = frozenset({p, q})
                    if pair in marked:
                        continue
                    for s in symbols:
                        a, b = delta(p, s), delta(q, s)
                        if a != b and frozenset({a, b}) in marked:
                            marked.add(pair)
                            changed = True
                            break
        return universe, marked

    def _nerode_partition(self):
        """Partition of the universe (may contain the virtual sink None)."""
        universe, marked = self._nerode_data()
        return frozenset(
            frozenset(
                q for q in universe
                if q == p or frozenset({p, q}) not in marked
            )
            for p in universe
        )

    def distinguishable_pairs(self):
        """
        Compute the pairs of distinguishable accessible states.

        Table-filling algorithm: a pair is marked if exactly one state is
        final, then marked again if some symbol leads to a marked pair.

        Returns
        -------
        frozenset
            Set of frozensets {p, q} of distinguishable states.

        Complexity
        ----------
        O(|Q|^4 * |Sigma|) (naive fixpoint iteration)
        """
        _, marked = self._nerode_data()
        return frozenset(pair for pair in marked if None not in pair)

    def myhill_nerode_classes(self):
        """
        Compute the Myhill-Nerode equivalence classes of accessible states.

        Returns
        -------
        frozenset
            Set of frozensets of equivalent states.

        Complexity
        ----------
        Same as distinguishable_pairs().
        """
        classes = (c - {None} for c in self._nerode_partition())
        return frozenset(c for c in classes if c)

    def is_minimal(self) -> bool:
        """
        Test whether the DFA is minimal.

        A DFA is minimal if all its states are accessible and no two
        states are equivalent (and none is equivalent to a missing-
        transition sink when the DFA is partial).

        Complexity
        ----------
        Same as distinguishable_pairs().
        """
        self._require_dfa("is_minimal")
        if set(self.accessible_states()) != set(self.states):
            return False
        return all(len(c) == 1 for c in self._nerode_partition())

    def minimize(self):
        """
        Return the minimal DFA (quotient by Myhill-Nerode equivalence).

        Inaccessible states are removed. Each state of the result is the
        frozenset of the original states it merges. For a partial DFA,
        dead states are dropped and the result stays partial.

        Complexity
        ----------
        Same as distinguishable_pairs().
        """
        self._require_dfa("minimize")
        classes = self._nerode_partition()
        live = [c - {None} for c in classes if None not in c]
        block = {q: c for c in live for q in c}
        if self.initial_state not in block:
            init = frozenset({self.initial_state})
            return type(self)(
                states={init},
                input_symbols=set(self.input_symbols),
                transitions={init: {}},
                initial_state=init,
                final_states=set(),
                allow_partial=True,
            )
        transitions = {}
        for c in live:
            rep = next(iter(c))
            row = {}
            for s in self.input_symbols:
                t = self.transitions.get(rep, {}).get(s)
                if t is not None and t in block:
                    row[s] = block[t]
            transitions[c] = row
        finals = {c for c in live if next(iter(c)) in self.final_states}
        partial = any(
            len(row) < len(self.input_symbols) for row in transitions.values()
        )
        return type(self)(
            states=set(live),
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=block[self.initial_state],
            final_states=finals,
            allow_partial=partial,
        )

    def is_prefix_closed(self) -> bool:
        """
        Test whether the language is prefix-closed.

        A language is prefix-closed iff every useful state is final
        (the empty language is prefix-closed).

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return set(self.useful_states()) <= set(self.final_states)

    def prefix_closed_sublanguage(self):
        """
        Return a DFA for the largest prefix-closed sublanguage of L.

        This is the set of words of L all of whose prefixes are in L.
        Only final states reachable through paths of final states are
        kept, and every transition leaving them is removed.

        Complexity
        ----------
        O(|Q| * |Sigma|)
        """
        from collections import deque

        self._require_dfa("prefix_closed_sublanguage")
        init = self.initial_state
        if init not in self.final_states:
            return type(self)(
                states={init},
                input_symbols=set(self.input_symbols),
                transitions={init: {}},
                initial_state=init,
                final_states=set(),
                allow_partial=True,
            )
        visited = {init}
        transitions = {}
        queue = deque([init])
        while queue:
            q = queue.popleft()
            row = {}
            for s, t in self.transitions.get(q, {}).items():
                if t in self.final_states:
                    row[s] = t
                    if t not in visited:
                        visited.add(t)
                        queue.append(t)
            transitions[q] = row
        return type(self)(
            states=set(visited),
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=init,
            final_states=set(visited),
            allow_partial=True,
        )

    def is_universal(self) -> bool:
        """
        Decide whether the language is Sigma* (all words are accepted).

        Explores the reachable subsets of states (subset construction,
        epsilon-closed). The language is universal iff every reachable
        subset contains an accepting state. A missing transition leads to
        the empty subset, so a partial DFA is never universal.

        Returns
        -------
        bool
            True if every word over the alphabet is accepted.

        Complexity
        ----------
        O(|Q| * |Sigma|) for a DFA; O(2^|Q| * |Sigma|) worst case for an
        NFA (subset construction).

        References
        ----------
        Hopcroft, Motwani & Ullman, Introduction to Automata Theory,
        Languages and Computation.
        """
        if isinstance(self, GNFA):
            raise NotImplementedError("is_universal is not defined for a GNFA")
        finals = self._accepting_states()
        start = self.epsilon_closure({self.initial_state})
        seen = {start}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            if not (current & finals):
                return False
            for a in self.input_symbols:
                targets = set()
                for q in current:
                    row = self.transitions.get(q, {})
                    if isinstance(self, NFA):
                        targets |= set(row.get(a, ()))
                    elif a in row:
                        targets.add(row[a])
                nxt = self.epsilon_closure(targets)
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        return True

    def eliminate_state(self, state):
        """
        Eliminate one intermediate state of a GNFA (state elimination).

        For every pair (p, q) of remaining states, the new label is
        R(p,q) | R(p,s) R(s,s)* R(s,q), where s is the removed state.

        Parameters
        ----------
        state
            State to remove. It must be neither the initial nor the
            final state of the GNFA.

        Returns
        -------
        GNFA
            A new GNFA of the same class with one state fewer.
            ``self`` is not modified.

        Complexity
        ----------
        O(|Q|^2) label combinations.

        References
        ----------
        Sipser, Introduction to the Theory of Computation, section 1.3.
        """
        if not hasattr(self, "final_state"):
            raise TypeError("eliminate_state requires a GNFA")
        if state not in self.states:
            raise ValueError(f"unknown state: {state!r}")
        if state in (self.initial_state, self.final_state):
            raise ValueError("cannot eliminate the initial or final state")

        def wrap(r):
            return r if len(r) <= 1 else "(" + r + ")"

        def concat(*parts):
            if any(p is None for p in parts):
                return None
            return "".join(wrap(p) if "|" in p else p for p in parts)

        def star(r):
            if not r:
                return ""
            return wrap(r) + "*"

        def union(r1, r2):
            if r1 is None:
                return r2
            if r2 is None or r1 == r2:
                return r1
            if r1 == "":
                return wrap(r2) + "?"
            if r2 == "":
                return wrap(r1) + "?"
            return r1 + "|" + r2

        def label(p, q):
            return self.transitions.get(p, {}).get(q)

        loop = star(label(state, state))
        remaining = self.states - {state}
        new_transitions = {}
        for p in remaining:
            row = {}
            for q in remaining:
                if p == self.final_state or q == self.initial_state:
                    if q in self.transitions.get(p, {}):
                        row[q] = label(p, q)
                    continue
                bypass = concat(label(p, state), loop, label(state, q))
                row[q] = union(label(p, q), bypass)
            new_transitions[p] = row
        return type(self)(
            states=frozenset(remaining),
            input_symbols=self.input_symbols,
            transitions=new_transitions,
            initial_state=self.initial_state,
            final_state=self.final_state,
        )

    def intersection(self, other):
        """Return the intersection of two DFA languages.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|)
        """
        return self.product(other, accept="and")

    def union(self, other):
        """Return the union of two DFA languages.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|)
        """
        return self.product(other, accept="or")

    def difference(self, other):
        """Return the difference of two DFA languages.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|)
        """
        return self.product(other, accept="diff")

    def language_disjoint(self, other):
        """Test whether two DFA languages have an empty intersection.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|)
        """
        return self.product(other, accept="and").is_empty()

    def is_morphism_to(self, other, state_mapping):
        """Test whether state_mapping preserves an automaton morphism.

        The mapping must preserve the initial state, final-state status,
        and every transition.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        from automata.fa.dfa import DFA
        from automata.fa.gnfa import GNFA
        from automata.fa.nfa import NFA

        if isinstance(self, GNFA) or isinstance(other, GNFA):
            return False
        if not isinstance(self, (DFA, NFA)) or not isinstance(
            other, (DFA, NFA)
        ):
            return False
        if set(self.input_symbols) != set(other.input_symbols):
            return False
        if set(state_mapping) != set(self.states):
            return False
        if not set(state_mapping.values()) <= set(other.states):
            return False
        if state_mapping[self.initial_state] != other.initial_state:
            return False

        for state in self.states:
            if (state in self.final_states) != (
                state_mapping[state] in other.final_states
            ):
                return False

            for symbol, targets in self.transitions.get(state, {}).items():
                if isinstance(self, DFA):
                    targets = {targets}
                else:
                    targets = set(targets)

                target_row = other.transitions.get(state_mapping[state], {})
                if symbol not in target_row:
                    return False

                target_targets = target_row[symbol]
                if isinstance(other, DFA):
                    target_targets = {target_targets}
                else:
                    target_targets = set(target_targets)

                if not {state_mapping[target] for target in targets} <= target_targets:
                    return False

        return True

    def syntactic_monoid(self):
        """Construct the syntactic monoid of this regular language.

        Complexity
        ----------
        O(M * |Sigma| * |Q|), where M is the number of generated
        transformations (up to |Q|^|Q|).
        """
        from ..algebra import SyntacticMonoid

        return SyntacticMonoid(self)
