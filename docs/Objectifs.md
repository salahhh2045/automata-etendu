# Objectifs du sujet et preuves exécutables

Numéros issus de la section 4.1 du sujet. Chaque numéro renvoie à une fiche du manuel et à la cellule de même titre du notebook. Les résultats attendus sont ceux des assertions de la présentation.

| Nº | Objectif | API | Fiche / page du manuel |
|---:|---|---|---|
| 1 | DFS itératif et récursif | `dfs, dfs_recursive` | 02 · p. 5 |
| 2 | Parcours par niveaux | `bfs` | 02 · p. 5 |
| 3 | États accessibles | `accessible_states` | 02 · p. 5 |
| 4 | Appartenance aux accessibles | `is_accessible` | 02 · p. 5 |
| 5 | États coaccessibles | `coaccessible_states` | 03 · p. 6 |
| 6 | Appartenance aux coaccessibles | `is_coaccessible` | 03 · p. 6 |
| 7 | États utiles | `useful_states` | 03 · p. 6 |
| 8 | Émondage | `trim` | 03 · p. 6 |
| 9 | Automate émondé | `is_trim` | 03 · p. 6 |
| 10 | Composantes fortement connexes | `strongly_connected_components` | 04 · p. 7 |
| 11 | Cycle dans le graphe | `has_cycle` | 04 · p. 7 |
| 12 | Cycle accessible depuis un état | `has_cycle_from` | 04 · p. 7 |
| 13 | Langage vide | `is_empty` | 04 · p. 7 |
| 14 | Langage infini | `not is_finite()` | 04 · p. 7 |
| 15 | Reconnaissance d’un mot | `accepts_input (héritée)` | 01 · p. 4 |
| 16 | Trace d’exécution | `trace` | 01 · p. 4 |
| 17 | États atteignables depuis un état | `reachable_from` | 02 · p. 5 |
| 18 | Prédécesseurs directs | `predecessors` | 02 · p. 5 |
| 19 | Sous-automate induit | `induced_subautomaton` | 03 · p. 6 |
| 20 | Test de complétude | `is_complete` | 05 · p. 8 |
| 21 | Complétion par puits | `complete` | 05 · p. 8 |
| 22 | Complément | `complement` | 05 · p. 8 |
| 23 | Produit accessible | `product` | 06 · p. 9 |
| 24 | Inclusion | `language_subset` | 06 · p. 9 |
| 25 | Égalité des langages | `language_equals` | 06 · p. 9 |
| 26 | Isomorphisme | `is_isomorphic` | 06 · p. 9 |
| 27 | Langage clos par préfixe | `is_prefix_closed` | 07 · p. 10 |
| 28 | Sous-langage clos par préfixe maximal | `prefix_closed_sublanguage` | 07 · p. 10 |
| 29 | Paires distinguables | `distinguishable_pairs` | 07 · p. 10 |
| 30 | Partition des états | `myhill_nerode_classes` | 07 · p. 10 |
| 31 | Test de minimalité | `is_minimal` | 07 · p. 10 |
| 32 | Minimisation par partition | `minimize` | 07 · p. 10 |
| 33 | Test de déterminisme | `is_deterministic` | 08 · p. 11 |
| 34 | Fermeture par transitions ε | `epsilon_closure` | 08 · p. 11 |
| 35 | Déterminisation | `determinize` | 08 · p. 11 |
| 36 | Miroir | `reverse` | 08 · p. 11 |
| 37 | Élimination des transitions ε | `remove_epsilon_transitions` | 08 · p. 11 |
| 38 | Langage universel | `is_universal` | 05 · p. 8 |
| 39 | Élimination d’un état intermédiaire | `eliminate_state` | 11 · p. 14 |
| 40 | Source Graphviz | `dot` | 14 · p. 17 |
| 41 | Exports graphiques | `svg, pdf, tikz` | 14 · p. 17 |
| 42 | Union | `union` | 06 · p. 9 |
| 43 | Intersection | `intersection` | 06 · p. 9 |
| 44 | Différence | `difference` | 06 · p. 9 |
| 45 | Concaténation | `concatenate` | 09 · p. 12 |
| 46 | Étoile de Kleene | `kleene_star, star` | 09 · p. 12 |
| 47 | Quotient à gauche par un mot | `left_quotient` | 09 · p. 12 |
| 48 | Quotient à droite par un mot | `right_quotient` | 09 · p. 12 |
| 49 | Dérivée de Brzozowski | `Regex.derivative` | 10 · p. 13 |
| 50 | Minimisation de Brzozowski | `brzozowski_minimize` | 08 · p. 11 |
| 51 | Construction de Thompson | `Regex.to_nfa` | 10 · p. 13 |
| 52 | Conversion NFA en DFA | `determinize` | 08 · p. 11 |
| 53 | Expression par élimination | `to_regex` | 11 · p. 14 |
| 54 | Expression par équations | `to_regex_by_arden` | 12 · p. 15 |
| 55 | Automate et grammaire régulière | `to_regular_grammar, RegularGrammar.to_nfa` | 13 · p. 16 |
| 56 | Arbre de dérivation | `derivation_tree, yield_word` | 13 · p. 16 |
| 57 | Lemme d’Arden dans la résolution | `to_regex_by_arden` | 12 · p. 15 |
| 58 | Système d’équations associé à un automate | `to_regex_by_arden` | 12 · p. 15 |
| 59 | Classes et quotients du langage | `myhill_nerode_classes, residual_automaton` | 07 · p. 10 |
| 60 | Automate des résiduels | `residual_automaton` | 07 · p. 10 |
| 61 | Vérification d’un morphisme donné | `is_morphism_to` | 15 · p. 18 |
| 62 | Monoïde syntaxique | `syntactic_monoid` | 15 · p. 18 |
