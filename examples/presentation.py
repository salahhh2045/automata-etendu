"""Exécuter les expériences du manuel depuis la racine du dépôt."""

if __name__ == "__main__":

    print('1. Lire un mot dans l’automate du TD3')
    from automata_extensions.fa import ExtendedDFA

    d = ExtendedDFA(
        states={1, 2, 3}, input_symbols={"a", "b"},
        transitions={1: {"a": 2, "b": 3}, 2: {"a": 2, "b": 3},
                     3: {"a": 3, "b": 3}},
        initial_state=1, final_states={2},
    )

    print(d.trace("aa"), d.trace("ba"))
    assert d.accepts_input("aa") and not d.accepts_input("ba")
    assert not d.accepts_input("")

    print('2. Explorer le graphe')
    from automata_extensions.fa import ExtendedDFA

    d = ExtendedDFA(
        states={1, 2, 3}, input_symbols={"a", "b"},
        transitions={1: {"a": 2, "b": 3}, 2: {"a": 2, "b": 3},
                     3: {"a": 3, "b": 3}},
        initial_state=1, final_states={2},
    )

    print(d.bfs(), d.dfs(), d.dfs_recursive())
    assert d.dfs_recursive() == d.dfs() == [1, 2, 3]
    assert d.accessible_states() == {1, 2, 3}
    assert d.is_accessible(3)
    assert d.reachable_from(3) == {3}
    assert d.predecessors(2) == {1, 2}

    print('3. Retirer les états inutiles')
    from automata_extensions.fa import ExtendedDFA

    d = ExtendedDFA(
        states={1, 2, 3}, input_symbols={"a", "b"},
        transitions={1: {"a": 2, "b": 3}, 2: {"a": 2, "b": 3},
                     3: {"a": 3, "b": 3}},
        initial_state=1, final_states={2},
    )

    print(sorted(d.coaccessible_states()), sorted(d.useful_states()))
    assert not d.is_coaccessible(3)
    assert not d.is_trim()
    t = d.trim()
    assert t.states == {1, 2} and t.is_trim()
    assert t.language_equals(d)
    assert d.induced_subautomaton({1, 2}).states == t.states
    assert d.states == {1, 2, 3}

    print('4. Relier cycles et finitude')
    from automata_extensions.fa import ExtendedDFA

    d = ExtendedDFA(
        states={1, 2, 3}, input_symbols={"a", "b"},
        transitions={1: {"a": 2, "b": 3}, 2: {"a": 2, "b": 3},
                     3: {"a": 3, "b": 3}},
        initial_state=1, final_states={2},
    )

    print(sorted(sorted(c) for c in d.strongly_connected_components()))
    assert d.has_cycle() and d.has_cycle_from(1)
    assert not d.is_empty() and not d.is_finite()
    one = d.induced_subautomaton({1})
    assert one.is_empty() and one.is_finite()

    print('5. Compléter et complémenter')
    from automata_extensions.fa import ExtendedDFA

    d = ExtendedDFA(
        states={1, 2, 3}, input_symbols={"a", "b"},
        transitions={1: {"a": 2, "b": 3}, 2: {"a": 2, "b": 3},
                     3: {"a": 3, "b": 3}},
        initial_state=1, final_states={2},
    )

    t = d.trim()
    print(t.is_complete(), t.complete().is_complete())
    c = t.complement()
    assert c.accepts_input("ba") and c.accepts_input("")
    assert not c.accepts_input("aa")
    assert d.union(c).is_universal()

    print('6. Comparer deux langages')
    from automata_extensions.fa import ExtendedDFA

    d = ExtendedDFA(
        states={1, 2, 3}, input_symbols={"a", "b"},
        transitions={1: {"a": 2, "b": 3}, 2: {"a": 2, "b": 3},
                     3: {"a": 3, "b": 3}},
        initial_state=1, final_states={2},
    )

    c = d.complement()
    assert d.product(c, accept="xor").is_universal()
    assert d.union(c).is_universal()
    assert d.intersection(c).is_empty() and d.language_disjoint(c)
    assert d.difference(c).language_equals(d)
    assert d.language_subset(d.union(c))
    print(d.language_equals(d.trim()), d.is_isomorphic(d.trim()))

    print('7. Préfixes, classes et minimisation')
    from automata_extensions.fa import ExtendedDFA

    d = ExtendedDFA(
        states={1, 2, 3}, input_symbols={"a", "b"},
        transitions={1: {"a": 2, "b": 3}, 2: {"a": 2, "b": 3},
                     3: {"a": 3, "b": 3}},
        initial_state=1, final_states={2},
    )

    assert not d.is_prefix_closed()
    assert d.prefix_closed_sublanguage().is_empty()
    assert frozenset({1, 2}) in d.distinguishable_pairs()
    print(sorted(sorted(c) for c in d.myhill_nerode_classes()))
    assert d.is_minimal() and d.minimize().language_equals(d)
    r = d.residual_automaton()
    assert len(r.states) == 3 and r.language_equals(d)

    print('8. Passer d’un ε-NFA à un DFA')
    from automata_extensions.fa import ExtendedNFA

    n = ExtendedNFA(
        states={"q0", "q1", "q2"}, input_symbols={"a", "b"},
        transitions={"q0": {"": {"q1"}}, "q1": {"a": {"q2"}},
                     "q2": {"b": {"q2"}}},
        initial_state="q0", final_states={"q2"},
    )

    assert not n.is_deterministic()
    print(sorted(n.epsilon_closure("q0")))
    assert n.epsilon_closure({"q0"}) == {"q0", "q1"}
    d = n.determinize()
    assert d.is_deterministic() and d.accepts_input("abb")
    assert n.remove_epsilon_transitions().accepts_input("abb")
    assert n.reverse().accepts_input("bba")
    assert n.brzozowski_minimize().language_equals(d)

    print('9. Composer et quotienter')
    from automata_extensions.fa import ExtendedNFA

    n = ExtendedNFA(
        states={"q0", "q1", "q2"}, input_symbols={"a", "b"},
        transitions={"q0": {"": {"q1"}}, "q1": {"a": {"q2"}},
                     "q2": {"b": {"q2"}}},
        initial_state="q0", final_states={"q2"},
    )

    assert n.concatenate(n).accepts_input("abbab")
    assert n.kleene_star().accepts_input("")
    assert n.star().accepts_input("aab")
    g = n.left_quotient("a")
    h = n.right_quotient("b")
    print(g.accepts_input("bb"), h.accepts_input("ab"))
    assert not h.accepts_input("bb")

    print('10. Construire une expression régulière')
    from automata_extensions.regex import (
        Regex, EmptySet, Epsilon, Symbol, UnionExpr, ConcatExpr,
        StarExpr, EMPTY, EPSILON, union, concat, star,
    )

    a, b = Symbol("a"), Symbol("b")
    assert EmptySet() == EMPTY and Epsilon() == EPSILON
    assert UnionExpr(frozenset({EMPTY, a})).simplify() == a
    assert ConcatExpr((EPSILON, a)).simplify() == a
    assert StarExpr(EMPTY).simplify() == EPSILON
    assert union(a, EMPTY) == a
    expr = concat(a, star(b))
    assert isinstance(expr, Regex) and not expr.nullable()
    print(expr.derivative("a") == star(b), expr.derivative("b") == EMPTY)
    assert expr.to_nfa().accepts_input("abb")
    assert expr.to_dfa({"a", "b"}).accepts_input("abb")

    print('11. Éliminer un état et obtenir une regex')
    from automata_extensions.fa import ExtendedNFA

    n = ExtendedNFA(
        states={"q0", "q1", "q2"}, input_symbols={"a", "b"},
        transitions={"q0": {"": {"q1"}}, "q1": {"a": {"q2"}},
                     "q2": {"b": {"q2"}}},
        initial_state="q0", final_states={"q2"},
    )

    from automata.fa.nfa import NFA
    from automata_extensions.fa import ExtendedGNFA

    g = ExtendedGNFA.from_nfa(n)
    k = next(q for q in g.states if q not in (g.initial_state, g.final_state))
    assert len(g.eliminate_state(k).states) == len(g.states) - 1
    label = n.determinize().to_regex()
    print(label)
    back = NFA.from_regex(label, input_symbols={"a", "b"})
    assert back.accepts_input("abb") and not back.accepts_input("ba")

    print('12. Résoudre les équations d’Arden')
    from automata_extensions.fa import ExtendedDFA

    d = ExtendedDFA(
        states={1, 2, 3}, input_symbols={"a", "b"},
        transitions={1: {"a": 2, "b": 3}, 2: {"a": 2, "b": 3},
                     3: {"a": 3, "b": 3}},
        initial_state=1, final_states={2},
    )

    expr = d.to_regex_by_arden()
    assert expr == d.to_regex_arden()
    back = expr.to_dfa({"a", "b"})
    print(back.language_equals(d))
    assert back.language_equals(d)

    print('13. Lire un arbre de dérivation')
    from automata_extensions.fa.grammar import RegularGrammar, ParseTreeNode

    g = RegularGrammar(
        nonterminals={"S"}, terminals={"a"},
        productions={"S": {("a", "S"), ()}}, start_symbol="S",
    )
    tree = g.derivation_tree("aa")
    assert isinstance(tree, ParseTreeNode) and g.parse("aa")
    print(tree.yield_word(), g.derivation_tree("b"))
    leaf = ParseTreeNode("a", terminal=True)
    assert leaf.yield_word() == "a"
    n = g.to_nfa()
    assert n.accepts_input("aa")
    assert n.to_regular_grammar().parse("aa") and n.to_grammar().parse("")

    print('14. Exporter le graphe')
    from automata_extensions.fa import ExtendedDFA

    d = ExtendedDFA(
        states={1, 2, 3}, input_symbols={"a", "b"},
        transitions={1: {"a": 2, "b": 3}, 2: {"a": 2, "b": 3},
                     3: {"a": 3, "b": 3}},
        initial_state=1, final_states={2},
    )

    from pathlib import Path

    assert d.graph().source == d.dot()
    out = Path("exports-td3")
    out.mkdir(exist_ok=True)
    (out / "td3.dot").write_text(d.dot(), encoding="utf-8")
    (out / "td3.svg").write_text(d.svg(), encoding="utf-8")
    (out / "td3.pdf").write_bytes(d.pdf())
    (out / "td3.tex").write_text(d.tikz(), encoding="utf-8")
    print(sorted(p.name for p in out.glob("td3.*")))

    print('15. Calculer un morphisme et un monoïde')
    from automata_extensions.fa import ExtendedDFA

    d = ExtendedDFA(
        states={1, 2, 3}, input_symbols={"a", "b"},
        transitions={1: {"a": 2, "b": 3}, 2: {"a": 2, "b": 3},
                     3: {"a": 3, "b": 3}},
        initial_state=1, final_states={2},
    )

    from automata_extensions.fa import SyntacticMonoid, TransitionMonoid

    assert d.is_morphism_to(d, {q: q for q in d.states})
    m = d.syntactic_monoid()
    assert isinstance(m, SyntacticMonoid) and TransitionMonoid is SyntacticMonoid
    a, b = m.word_transformation("a"), m.word_transformation("b")
    assert a in m and m.identity == m.word_transformation("")
    assert m.multiply(a, b) == m.word_transformation("ab")
    print(len(m), m.multiply(a, a) == a)

    print('16. Comprendre l’héritage')
    from automata_extensions.fa import ExtendedDFA

    d = ExtendedDFA(
        states={1, 2, 3}, input_symbols={"a", "b"},
        transitions={1: {"a": 2, "b": 3}, 2: {"a": 2, "b": 3},
                     3: {"a": 3, "b": 3}},
        initial_state=1, final_states={2},
    )

    from automata_extensions.fa import ExtendedFA
    from automata_extensions.fa.mixins.analyse import AnalyseMixin
    from automata_extensions.fa.mixins.conversions import ConversionMixin
    from automata_extensions.fa.mixins.grammaire import GrammaireMixin
    from automata_extensions.fa.mixins.visualisation import VisualisationMixin

    for base in (ExtendedFA, AnalyseMixin, ConversionMixin,
                 GrammaireMixin, VisualisationMixin):
        assert isinstance(d, base)
    print(type(d).__name__)
