# Automates étendus

Extensions pédagogiques basées sur `automata-lib==9.2.0`. La bibliothèque d’origine n’est pas modifiée.

## Installation

Python 3.10 ou plus récent et Graphviz sont requis.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
dot -V
```

## Fonctionnalités

- Analyse des automates : accessibilité, émondage, cycles, complétion et minimisation.
- Opérations sur les langages : union, intersection, différence, concaténation, étoile et quotients.
- Conversions : déterminisation, expressions régulières et grammaires régulières.
- Expressions régulières : AST, simplification, dérivées de Brzozowski et conversion en DFA.
- Visualisation : exports DOT, SVG, PDF et TikZ.
- Algèbre : morphismes et monoïde syntaxique.

## Exemple

```powershell
python -m examples.demo
```

Le script crée les fichiers DOT, SVG, PDF et TikZ dans `examples`.

## Tests

```powershell
python -m pytest
```
