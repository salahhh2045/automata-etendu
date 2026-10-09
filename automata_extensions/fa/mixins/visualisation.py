"""Visualisation des automates avec Graphviz."""
from graphviz import Digraph
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA


class VisualisationMixin:
    """Méthodes de visualisation des automates finis."""

    __slots__ = ()

    def graph(self) -> Digraph:
        """Construire le graphe Graphviz de l'automate.

        Returns
        -------
        graphviz.Digraph
            Graphe orienté contenant les états et les transitions.

        Complexity
        ----------
        O(|Q| log |Q| + |E|)
        """
        graph = Digraph(name="automaton")
        graph.attr(rankdir="LR")

        ordered_states = sorted(self.states, key=str)
        node_ids = {
            state: f"state_{index}"
            for index, state in enumerate(ordered_states)
        }

        graph.node("__initial__", shape="point", label="")
        graph.edge("__initial__", node_ids[self.initial_state])

        if isinstance(self, GNFA):
            final_states = {self.final_state}
        else:
            final_states = self.final_states

        for state in ordered_states:
            shape = "doublecircle" if state in final_states else "circle"
            graph.node(node_ids[state], label=str(state), shape=shape)

        if isinstance(self, GNFA):
            for source, row in self.transitions.items():
                for target, regex in row.items():
                    if regex is not None:
                        label = "ε" if regex == "" else str(regex)
                        graph.edge(
                            node_ids[source],
                            node_ids[target],
                            label=label,
                        )
        elif isinstance(self, NFA):
            for source, row in self.transitions.items():
                for symbol, targets in row.items():
                    label = "ε" if symbol == "" else str(symbol)
                    for target in targets:
                        graph.edge(
                            node_ids[source],
                            node_ids[target],
                            label=label,
                        )
        else:
            for source, row in self.transitions.items():
                for symbol, target in row.items():
                    graph.edge(
                        node_ids[source],
                        node_ids[target],
                        label=str(symbol),
                    )

        return graph

    def dot(self) -> str:
        """Retourner la représentation DOT de l'automate.

        Returns
        -------
        str
            Source Graphviz au format DOT.

        Complexity
        ----------
        O(|Q| log |Q| + |E|)
        """
        return self.graph().source

    def svg(self) -> str:
        """Générer le diagramme au format SVG.

        Returns
        -------
        str
            Document SVG sous forme de texte.
        """
        return self.graph().pipe(format="svg").decode("utf-8")

    def pdf(self) -> bytes:
        """Générer le diagramme au format PDF.

        Returns
        -------
        bytes
            Document PDF sous forme binaire.
        """
        return self.graph().pipe(format="pdf")
