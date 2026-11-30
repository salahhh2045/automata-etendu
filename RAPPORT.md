# Rapport de projet — Automates étendus

## 1. Contexte et objectif

Le projet complète `automata-lib==9.2.0` pour un usage pédagogique autour des automates finis, des langages réguliers, des expressions régulières, des grammaires régulières et des monoïdes. La bibliothèque originale reste une dépendance inchangée; les nouvelles méthodes sont apportées par des sous-classes et des mixins dans `automata_extensions`.

Les principes retenus sont la lisibilité des algorithmes, l’immutabilité des transformations et la possibilité de composer les conversions sans altérer l’objet d’origine.

## 2. État du dépôt

Le rapport d’origine indiquait la branche `main` et le commit `c09d239` (« Complete grammar, regex, and algebra extensions »). Elle comprend les analyses d’automates, les relations et opérations de langages, les conversions, les exports graphiques, les grammaires régulières, les expressions régulières et le monoïde syntaxique.

Le bilan précédent faisait état de 121 tests réussis. La version fournie ici déduplique le module de tests, accepte un état isolé dans la fermeture ε et traite les étiquettes rationnelles dans le calcul de finitude d’un GNFA. Le DFA résiduel conserve explicitement le quotient vide lorsqu’il est accessible. Deux tests de régression accompagnent ces changements. La validation de cette révision se fait avec `python -m pytest` puis `python -m examples.presentation`. Le workflow définit les exécutions sous Python 3.10 et 3.12.

## 3. Décisions de conception

- Cibler exactement `automata-lib==9.2.0` et ne modifier aucun fichier de cette bibliothèque.
- Utiliser `ExtendedFA` et les classes `ExtendedDFA`, `ExtendedNFA` et `ExtendedGNFA`, construites par héritage multiple et mixins.
- Garder les méthodes communes au niveau de la classe de base; refuser explicitement les opérations incompatibles avec un GNFA, NFA ou DFA.
- Construire de nouveaux automates pour les transformations et normaliser les ensembles en valeurs immuables lorsque nécessaire.
- Utiliser `""` pour les transitions ε dans les automates et des nœuds explicites `EPSILON`/`EMPTY` dans l’AST regex.
- Nommer distinctement les états copiés dans les constructions binaires pour éviter les collisions entre automates sources.
- Construire les produits uniquement sur les paires accessibles et compléter les DFA avant les opérations qui en ont besoin.
- Garder les exports graphiques derrière `graph()`: DOT, SVG et PDF utilisent Graphviz; TikZ est émis directement.

## 4. Modifications techniques et API

### `automata_extensions/fa/mixins/analyse.py`

Fournit les parcours BFS/DFS, les ensembles accessibles, coaccessibles et utiles, l’émondage, les composantes fortement connexes, les tests de cycles, de vacuité, de finitude, de complétude, de déterminisme et d’universalité, les prédécesseurs, les traces, les sous-automates induits, la complétion, le complément, les produits DFA, les relations de langages, l’analyse de préfixes, la partition de Myhill–Nerode, la minimisation, l’élimination d’état GNFA, les morphismes et l’accès au monoïde syntaxique.

L’isomorphisme compare maintenant les deux DFA entiers. Il cherche une bijection qui conserve l’état initial, le statut final, les transitions étiquetées et les composants inaccessibles. Les signatures locales réduisent la recherche; le pire cas reste factoriel.

### `automata_extensions/fa/mixins/conversions.py`

Fournit la déterminisation par sous-ensembles, le renversement, l’élimination des ε-transitions, la concaténation, l’étoile de Kleene, les quotients gauche/droite, Brzozowski, la conversion automate → regex par élimination d’états et par équations d’Arden, et la construction de l’automate résiduel.

### `automata_extensions/regex/__init__.py`

Définit les nœuds immuables `EmptySet`, `Epsilon`, `Symbol`, `UnionExpr`, `ConcatExpr` et `StarExpr`, ainsi que `union`, `concat` et `star`. L’AST implémente nullabilité, dérivée de Brzozowski, simplification, conversion vers DFA par exploration des dérivées et conversion vers ε-NFA par Thompson.

La construction de Thompson crée des fragments à deux bornes et les relie par ε-transitions pour l’union, la concaténation et l’étoile. Elle est linéaire en taille de l’AST.

### `automata_extensions/fa/grammar.py` et `mixins/grammaire.py`

`RegularGrammar` représente une grammaire linéaire à droite validée et immuable. La conversion automate ↔ grammaire conserve le langage. `derivation_tree(word)` retourne un arbre pour un mot reconnu et `None` sinon; `parse(word)` est le prédicat correspondant.

### `automata_extensions/fa/algebra.py`

`SyntacticMonoid` détermine l’automate, minimise et complète le DFA, puis explore les transformations engendrées par les symboles. Il expose l’identité, les générateurs, les éléments, la multiplication et la transformation induite par un mot.

### `automata_extensions/fa/mixins/visualisation.py`

Construit une représentation Graphviz déterministe en ordonnant les états, et fournit DOT, SVG, PDF et TikZ. L’exécutable système `dot` est requis pour les rendus Graphviz.

### Packaging, exemple et CI

`pyproject.toml` fixe les dépendances, l’extra de développement et la découverte des paquets. `examples/demo.py` accepte `--output-dir`; les fichiers créés par défaut dans `examples/generated/` sont ignorés par Git. Le workflow GitHub Actions installe Graphviz, teste Python 3.10 et 3.12, exécute pytest et lance la démo.

## 5. Architecture et flux principaux

```text
automata_extensions.fa
  ExtendedFA
    ├── AnalyseMixin
    ├── ConversionMixin
    ├── GrammaireMixin
    └── VisualisationMixin
  ExtendedDFA / ExtendedNFA / ExtendedGNFA

automata_extensions.regex
  Regex AST ── dérivées ──> ExtendedDFA
       └────── Thompson ──> ExtendedNFA

ExtendedDFA / ExtendedNFA
  ├── grammaire régulière
  ├── ExtendedGNFA ── élimination ──> regex
  └── DFA minimal ── transformations ──> monoïde syntaxique
```

## 6. Couverture des objectifs numérotés

La table [Objectifs](docs/Objectifs.md) relie chacun des 62 objectifs de la section 4.1 à une méthode et à une démonstration. Les domaines traités sont les suivants : parcours, accessibilité, cycles, langages vides/finis, traces, prédécesseurs, sous-automates, complétion, produits et relations, préfixes, Myhill–Nerode, minimisation, ε-fermetures, déterminisation, renversement, universalité, élimination GNFA, exports, opérations de langages, quotients, dérivées, Brzozowski, conversions regex/automate/grammaire, arbres, Arden, résiduels, morphismes et monoïde syntaxique.

La conversion Regex → NFA a été ajoutée dans le cadre de cet audit. Le rapport vérifie les objectifs du cahier des charges détaillé; il ne présente pas comme implémentées toutes les idées plus larges de la section 2.3.

## 7. Choix algorithmiques et complexités

- Parcours et calculs de graphe : BFS/DFS et SCC ont un coût `O(|Q| + |E|)`.
- Complétion : `O(|Q| · |Σ|)`.
- Produits DFA et relations dérivées : `O(|Q₁| · |Q₂| · |Σ|)` dans le pire cas, avec exploration paresseuse des seules paires accessibles.
- Déterminisation et Brzozowski : exponentiels au pire en raison de la construction par sous-ensembles.
- Partition de Myhill–Nerode : implémentation pédagogique par remplissage itératif de table; les docstrings documentent sa borne polynomiale moins optimisée.
- Élimination GNFA et Arden : `O(|Q|³)` opérations de labels/substitutions, hors croissance potentiellement exponentielle des expressions.
- Thompson : `O(|R|)` états et transitions.
- Monoïde syntaxique : potentiellement exponentiel; il peut contenir jusqu’à `|Q|^|Q|` transformations.

Les docstrings des méthodes restent la référence pour les coûts détaillés et les hypothèses locales.

## 8. Limites connues

- Le projet implémente les automates finis et les grammaires régulières, pas les PDA ni les grammaires algébriques complètes.
- Il ne fournit pas d’animation HTML, de génération d’exercices, de contre-exemples automatiques ni d’opération shuffle; ces idées figurent dans l’analyse générale du sujet mais pas dans la liste détaillée des 62 objectifs.
- Le rendu SVG/PDF dépend du programme Graphviz `dot`; l’installation du seul module Python `graphviz` n’est pas suffisante.
- Le remplissage de table Myhill–Nerode est volontairement pédagogique et moins efficace que Hopcroft.
- Le monoïde syntaxique peut être très grand; aucun seuil de taille n’est actuellement appliqué.
- Les états fournis par `automata-lib` doivent être hashables. Les méthodes regex opèrent sur des symboles textuels non vides.

## 9. TODO priorisé

### Important

- Examiner les résultats du workflow GitHub après le premier push.
- Ajouter, si le cours le demande explicitement, une grammaire algébrique et l’interface PDA correspondante.
- Ajouter des tests de propriétés générés pour les conversions et opérations binaires.

### Améliorations

- Proposer une option de minimisation de Hopcroft, en conservant la version par tableau comme référence pédagogique.
- Ajouter des contre-exemples de mots pour les relations de langages fausses.
- Ajouter une animation HTML et le shuffle si ces objectifs deviennent obligatoires.
- Construire une documentation API générée à partir des docstrings.

## 10. Contexte de travail et préférences

- Le développement se fait sur Windows, dans PowerShell, avec Python 3.12 et Graphviz.
- Le dépôt est privé et sa branche principale est `main`.
- Le flux préféré est de donner des blocs PowerShell complets lorsqu’une action locale est nécessaire.
- L’objectif est un code exécutable et démontrable, avec tests et commits poussés sur GitHub.
- Garder les modifications focalisées, expliquer les erreurs avec des étapes concrètes et éviter les détours non nécessaires.

## 11. Guide de reprise

Pour reprendre le projet :

1. Lire ce rapport, puis `README.md` et `pyproject.toml`.
2. Vérifier `automata_extensions/fa/base.py` et les trois wrappers avant de modifier l’héritage.
3. Lire les mixins par domaine et les tests correspondants.
4. Créer un test comportemental avant d’ajouter un algorithme ou un cas limite.
5. Lancer `python -m pytest`; installer Graphviz si les tests SVG/PDF échouent avec `ExecutableNotFound`.
6. Lancer la démo; ses fichiers par défaut restent dans le dossier ignoré `examples/generated/`.
7. Vérifier `git diff --check`, l’état GitHub Actions et la synchronisation de `main`.

Ordre de lecture conseillé : `fa/base.py` → `fa/dfa.py`, `fa/nfa.py`, `fa/gnfa.py` → `mixins/analyse.py` → `mixins/conversions.py` → `regex/__init__.py` → `grammar.py` et `mixins/grammaire.py` → `algebra.py` → visualisation et tests.

## 12. Glossaire

- **DFA / AFD** : automate fini déterministe.
- **NFA / AFN** : automate fini non déterministe, éventuellement avec transitions ε.
- **GNFA** : automate dont les transitions sont étiquetées par des expressions régulières.
- **Mixin** : classe de méthodes réutilisables intégrée par héritage multiple.
- **ε-fermeture** : ensemble des états atteignables sans consommer de symbole.
- **Émondage / trim** : suppression des états qui ne sont pas à la fois accessibles et coaccessibles.
- **Dérivée de Brzozowski** : expression décrivant les suffixes acceptés après lecture d’un symbole.
- **Lemme d’Arden** : méthode de résolution d’équations de langages de la forme `X = AX ∪ B`.
- **Résiduel** : quotient gauche du langage par un mot donné.
- **Monoïde syntaxique** : transformations de l’automate minimal induites par les mots du langage.

## Mémoire de travail

Les extensions doivent rester hors de `automata-lib`; les conversions et transformations doivent laisser leur entrée intacte. Lors d’une modification à la démo, ne pas recommencer à écrire dans les exports suivis dans `examples/`; utiliser `--output-dir` ou le dossier par défaut ignoré. Lors d’un test local des exports, distinguer un échec d’algorithme d’une absence de l’exécutable système `dot`. Les alphabets des opérations DFA binaires doivent rester explicites et identiques.
