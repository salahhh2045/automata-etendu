# Automates étendus

Extensions pédagogiques de `automata-lib==9.2.0` pour les automates finis. Le projet ajoute ses classes et mixins sous `automata_extensions`; les fichiers de la bibliothèque d’origine ne sont pas modifiés. Les transformations construisent de nouveaux objets et préservent l’automate source.

Ce projet étend [automata-lib](https://github.com/caleb531/automata), développée par Caleb Evans et distribuée sous [licence MIT](LICENSE).

- [Manuel PDF avec exemples autonomes](docs/Manuel.pdf)
- [Correspondance des 62 objectifs avec les démonstrations](docs/Objectifs.md)
- [Notebook de présentation](examples/Presentation.ipynb) et [texte pour la voix off](docs/Presentation.md)

## Installation

Python 3.10 ou plus récent, Graphviz et son exécutable `dot` doivent être disponibles.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
dot -V
```

Sous Linux ou macOS, active l’environnement avec `source .venv/bin/activate`.

## Fonctionnalités

- **Analyse** : BFS, DFS itératif et récursif, accessibilité, coaccessibilité, états utiles, émondage, composantes fortement connexes, cycles, vacuité, finitude, prédécesseurs, trace d’exécution et sous-automates induits.
- **DFA** : complétion, complément, produit paresseux, inclusion, égalité de langages, isomorphisme des DFA, états inaccessibles compris, classes de Myhill–Nerode, états distinguables et minimisation.
- **NFA** : ε-fermeture, déterminisation, renversement et suppression des transitions ε.
- **Opérations de langages** : union, intersection, différence, concaténation, étoile de Kleene et quotients gauche/droite.
- **Expressions régulières** : AST immuable, simplification, nullabilité, dérivées de Brzozowski et conversions vers NFA (Thompson) et DFA (dérivées).
- **Conversions** : automate vers expression régulière par élimination d’états ou résolution d’équations d’Arden; automate vers grammaire régulière et conversion inverse; automate résiduel.
- **Grammaires** : grammaires régulières droites, reconnaissance de mots et arbres de dérivation.
- **Visualisation** : objet Graphviz, DOT, SVG, PDF et TikZ.
- **Algèbre** : morphismes d’automates et monoïde syntaxique.

Les algorithmes DFA qui supposent des automates déterministes lèvent `NotImplementedError` sur un NFA ou un GNFA. Les opérations binaires DFA exigent le même alphabet explicite. Les méthodes d’analyse ne modifient pas l’automate source.

## Exemple

```python
from automata_extensions.fa import ExtendedNFA
from automata_extensions.regex import Symbol, concat, star

automate = ExtendedNFA(
    states={"q0", "q1"},
    input_symbols={"a", "b"},
    transitions={"q0": {"a": {"q1"}}, "q1": {"b": {"q1"}}},
    initial_state="q0",
    final_states={"q1"},
)

assert automate.accepts_input("abbb")
deterministe = automate.determinize()
expression = concat(Symbol("a"), star(Symbol("b")))
nfa = expression.to_nfa()
svg = automate.svg()
```

La démo courte s’exécute avec `python -m examples.demo`. Elle écrit les exports dans `examples/generated/`, un dossier ignoré par Git, pour ne pas modifier les exemples versionnés. Pour choisir un autre dossier : `python -m examples.demo --output-dir chemin/vers/sortie`.

Les exports SVG et PDF appellent Graphviz; installer le paquet Python `graphviz` seul ne fournit pas le programme système `dot`.

## Algorithmes et complexités

Dans le tableau, `Q` désigne le nombre d’états, `E` le nombre de transitions et `Σ` la taille de l’alphabet. Ces bornes décrivent le cœur algorithmique; l’impression et le placement graphique dépendent aussi de Graphviz.

| Famille | Méthodes | Complexité temporelle |
| --- | --- | --- |
| Parcours et émondage | `accessible_states`, `coaccessible_states`, `trim`, BFS, DFS, SCC | `O(Q + E)` |
| Complétion | `complete` | `O(Q · Σ)` |
| Produit et relations de langages | `product`, `language_subset`, `language_equals` | `O(Q₁ · Q₂ · Σ)` sur les paires atteignables |
| Partition de Myhill–Nerode | `distinguishable_pairs`, `myhill_nerode_classes`, `minimize` | `O(Q⁴ · Σ)` pour cette version pédagogique par remplissage de table |
| Déterminisation | `determinize` | jusqu’à `O(2^Q · Σ)` |
| Renversement / ε-suppression | `reverse`, `remove_epsilon_transitions` | polynomial en `Q`, `E` et `Σ`; voir les docstrings |
| Expressions régulières | dérivée et conversion en DFA | jusqu’à `O(2^R · Σ)` états dérivés, où `R` est la taille de l’AST |
| Regex vers NFA | `Regex.to_nfa` (Thompson) | `O(R)` états et transitions |
| Regex par élimination / Arden | `to_regex`, `to_regex_by_arden` | `O(Q³)` opérations de labels ou substitutions, hors croissance de l’expression |
| Monoïde syntaxique | `syntactic_monoid` | exponentiel au pire; le monoïde peut avoir jusqu’à `Q^Q` transformations |

Les autres méthodes documentent leur coût dans leurs docstrings. Les algorithmes de conversion peuvent produire des expressions régulières beaucoup plus grandes que leur entrée.

## Tests

```powershell
python -m pytest
```

La suite couvre les cas usuels, limites et conversions. Graphviz doit être installé pour les tests d’export SVG et PDF.

## Structure

```text
automata_extensions/
  fa/
    base.py                 # ExtendedFA et composition des mixins
    dfa.py, nfa.py, gnfa.py # wrappers automata-lib
    algebra.py, grammar.py
    mixins/                 # analyse, conversions, grammaires, visualisation
  regex/                    # AST et opérations sur les expressions régulières
tests/
examples/
RAPPORT.md                  # bilan détaillé, limites et pistes futures
```

Voir [RAPPORT.md](RAPPORT.md) pour l’architecture, les choix de conception, le bilan des objectifs et les limites connues.

## Rejouer la présentation

Depuis la racine du dépôt, après installation, exécuter `python -m examples.presentation`.
Les blocs du notebook présentent le code ; le module affiche les résultats et vérifient les propriétés annoncées par des assertions.
Le notebook présente les mêmes expériences. Dans VS Code ou Jupyter, sélectionner le noyau Python de l’environnement du projet.
