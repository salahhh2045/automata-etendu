from dataclasses import dataclass
from types import MappingProxyType
from typing import FrozenSet, Mapping, Tuple


@dataclass(frozen=True)
class ParseTreeNode:
    """Node in a regular-grammar derivation tree."""

    label: str
    children: Tuple["ParseTreeNode", ...] = ()
    terminal: bool = False

    def yield_word(self) -> str:
        """Return the word spelled by the tree's terminal leaves.

        Complexity
        ----------
        O(number of nodes in the derivation tree).
        """
        if self.terminal:
            return self.label
        return "".join(child.yield_word() for child in self.children)

@dataclass(frozen=True)
class RegularGrammar:
    """Immutable right-linear grammar."""

    nonterminals: FrozenSet[str]
    terminals: FrozenSet[str]
    productions: Mapping[str, FrozenSet[Tuple[str, ...]]]
    start_symbol: str

    def __post_init__(self):
        """Validate the grammar and freeze its sets and productions.

        Complexity
        ----------
        O(|N| + |T| + |P|), where |P| is the number of productions.
        """
        nonterminals = frozenset(self.nonterminals)
        terminals = frozenset(self.terminals)

        if self.start_symbol not in nonterminals:
            raise ValueError("start_symbol must be a nonterminal")
        if nonterminals & terminals:
            raise ValueError("terminals and nonterminals must be disjoint")
        if set(self.productions) - nonterminals:
            raise ValueError("productions contain an unknown nonterminal")

        productions = {
            nonterminal: frozenset(
                tuple(rule)
                for rule in self.productions.get(nonterminal, ())
            )
            for nonterminal in nonterminals
        }

        for rules in productions.values():
            for rule in rules:
                if rule == ():
                    continue
                if len(rule) == 1 and rule[0] in terminals:
                    continue
                if (
                    len(rule) == 2
                    and rule[0] in terminals
                    and rule[1] in nonterminals
                ):
                    continue
                raise ValueError(f"invalid right-linear rule: {rule!r}")

        object.__setattr__(self, "nonterminals", nonterminals)
        object.__setattr__(self, "terminals", terminals)
        object.__setattr__(
            self, "productions", MappingProxyType(productions)
        )

    def derivation_tree(self, word):
        """Build a leftmost derivation tree, or return None if rejected.

        The breadth-first search visits each (nonterminal, input position)
        configuration at most once.

        Complexity
        ----------
        O(|N| * (|w| + 1) * P), where P is the maximum number of rules
        for a nonterminal.
        """
        from collections import deque

        symbols = tuple(word)
        start = (self.start_symbol, 0)
        queue = deque([start])
        visited = {start}
        predecessor = {}
        successful_step = None

        while queue:
            configuration = queue.popleft()
            nonterminal, position = configuration

            rules = sorted(self.productions[nonterminal], key=repr)
            for rule in rules:
                if not rule:
                    if position == len(symbols):
                        successful_step = (configuration, rule)
                        break
                elif len(rule) == 1:
                    if (
                        position + 1 == len(symbols)
                        and symbols[position] == rule[0]
                    ):
                        successful_step = (configuration, rule)
                        break
                else:
                    terminal, target = rule
                    if (
                        position < len(symbols)
                        and symbols[position] == terminal
                    ):
                        next_configuration = (target, position + 1)
                        if next_configuration not in visited:
                            visited.add(next_configuration)
                            predecessor[next_configuration] = (
                                configuration,
                                nonterminal,
                                rule,
                            )
                            queue.append(next_configuration)

            if successful_step is not None:
                break

        if successful_step is None:
            return None

        configuration, final_rule = successful_step
        successful_path = [(configuration[0], final_rule)]
        while configuration != start:
            previous, nonterminal, rule = predecessor[configuration]
            successful_path.append((nonterminal, rule))
            configuration = previous
        successful_path.reverse()

        tree = None
        for nonterminal, rule in reversed(successful_path):
            if not rule:
                children = ()
            elif len(rule) == 1:
                children = (ParseTreeNode(rule[0], terminal=True),)
            else:
                terminal, _ = rule
                children = (
                    ParseTreeNode(terminal, terminal=True),
                    tree,
                )
            tree = ParseTreeNode(nonterminal, children)

        return tree

    def parse(self, word) -> bool:
        """Return whether this grammar generates ``word``.

        Complexity
        ----------
        O(|N| * (|w| + 1) * P), where P is the maximum rules per
        nonterminal.
        """
        return self.derivation_tree(word) is not None

    def to_nfa(self):
        """Convert this right-linear grammar to an ExtendedNFA.

        Complexity
        ----------
        O(|N| + |P|), where |P| is the number of productions.
        """
        from .nfa import ExtendedNFA

        terminal_final = ("grammar_terminal_final",)
        has_terminal_rule = any(
            len(rule) == 1
            for rules in self.productions.values()
            for rule in rules
        )

        states = set(self.nonterminals)
        if has_terminal_rule:
            states.add(terminal_final)

        transitions = {state: {} for state in states}
        final_states = set()

        for source, rules in self.productions.items():
            for rule in rules:
                if not rule:
                    final_states.add(source)
                elif len(rule) == 1:
                    transitions[source].setdefault(rule[0], set()).add(
                        terminal_final
                    )
                else:
                    symbol, target = rule
                    transitions[source].setdefault(symbol, set()).add(target)

        if has_terminal_rule:
            final_states.add(terminal_final)

        return ExtendedNFA(
            states=states,
            input_symbols=set(self.terminals),
            transitions=transitions,
            initial_state=self.start_symbol,
            final_states=final_states,
        )


__all__ = ["RegularGrammar"]


