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

        Complexity
        ----------
        Placement et rendu délégués à Graphviz; la construction du graphe
        interne coûte O(|Q| log |Q| + |E|).
        """
        return self.graph().pipe(format="svg").decode("utf-8")

    def pdf(self) -> bytes:
        """Générer le diagramme au format PDF.

        Returns
        -------
        bytes
            Document PDF sous forme binaire.

        Complexity
        ----------
        Placement et rendu délégués à Graphviz; la construction du graphe
        interne coûte O(|Q| log |Q| + |E|).
        """
        return self.graph().pipe(format="pdf")

    def tikz(self) -> str:
        """Générer un extrait TikZ de l'automate.

        Le document LaTeX doit charger automata et positioning.

        Returns
        -------
        str
            Code LaTeX contenant un environnement tikzpicture.

        Complexity
        ----------
        O(|Q| log |Q| + |E| log |E|) à cause du tri des états et des arêtes.
        """
        def escape_text(value: str) -> str:
            replacements = {
                "\\": r"\textbackslash{}",
                "&": r"\&",
                "%": r"\%",
                "$": r"\$",
                "#": r"\#",
                "_": r"\_",
                "{": r"\{",
                "}": r"\}",
                "~": r"\textasciitilde{}",
                "^": r"\textasciicircum{}",
            }
            return "".join(replacements.get(char, char) for char in value)

        ordered_states = sorted(self.states, key=str)
        node_ids = {
            state: f"n{index}"
            for index, state in enumerate(ordered_states)
        }

        if isinstance(self, GNFA):
            final_states = {self.final_state}
        else:
            final_states = self.final_states

        edges = {}

        def add_edge(source, target, label):
            edges.setdefault((source, target), []).append(label)

        if isinstance(self, GNFA):
            for source, row in self.transitions.items():
                for target, regex in row.items():
                    if regex is not None:
                        label = (
                            r"\(\varepsilon\)"
                            if regex == ""
                            else r"\texttt{" + escape_text(str(regex)) + "}"
                        )
                        add_edge(source, target, label)
        elif isinstance(self, NFA):
            for source, row in self.transitions.items():
                for symbol, targets in row.items():
                    label = (
                        r"\(\varepsilon\)"
                        if symbol == ""
                        else r"\texttt{" + escape_text(str(symbol)) + "}"
                    )
                    for target in targets:
                        add_edge(source, target, label)
        else:
            for source, row in self.transitions.items():
                for symbol, target in row.items():
                    label = r"\texttt{" + escape_text(str(symbol)) + "}"
                    add_edge(source, target, label)

        lines = [
            "% Requires \\usetikzlibrary{automata,positioning} in the preamble.",
            r"\begin{tikzpicture}[>=stealth,shorten >=1pt,node distance=2.5cm,on grid,auto]",
        ]

        for index, state in enumerate(ordered_states):
            options = ["state"]
            if state == self.initial_state:
                options.append("initial")
            if state in final_states:
                options.append("accepting")
            if index > 0:
                previous = ordered_states[index - 1]
                options.append(f"right=of {node_ids[previous]}")

            label = r"\texttt{" + escape_text(str(state)) + "}"
            lines.append(
                f"  \\node[{', '.join(options)}] "
                f"({node_ids[state]}) {{{label}}};"
            )

        state_order = {
            state: index
            for index, state in enumerate(ordered_states)
        }

        for (source, target), labels in sorted(
            edges.items(),
            key=lambda item: (
                state_order[item[0][0]],
                state_order[item[0][1]],
            ),
        ):
            label = ", ".join(sorted(set(labels)))
            if source == target:
                lines.append(
                    f"  \\path[->] ({node_ids[source]}) "
                    f"edge[loop above] node {{{label}}} "
                    f"({node_ids[target]});"
                )
            else:
                lines.append(
                    f"  \\path[->] ({node_ids[source]}) "
                    f"edge node[midway] {{{label}}} "
                    f"({node_ids[target]});"
                )

        lines.append(r"\end{tikzpicture}")
        return "\n".join(lines)
