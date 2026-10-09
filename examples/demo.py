"""Run the automata extension demo and export example diagrams."""

import argparse
from pathlib import Path

from automata_extensions.fa import ExtendedDFA


def main() -> None:
    """Print a small analysis and write DOT, SVG, PDF and TikZ files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).parent / "generated",
        help="directory for generated diagrams (default: examples/generated)",
    )
    args = parser.parse_args()

    automate = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q1", "b": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "automaton.dot").write_text(
        automate.dot(), encoding="utf-8"
    )
    (args.output_dir / "automaton.svg").write_text(
        automate.svg(), encoding="utf-8"
    )
    (args.output_dir / "automaton.pdf").write_bytes(automate.pdf())
    (args.output_dir / "automaton.tex").write_text(
        automate.tikz(), encoding="utf-8"
    )

    print("Le mot 'ba' est accepté :", automate.accepts_input("ba"))
    print("Regex :", automate.to_regex())
    print("Taille du monoïde syntaxique :", len(automate.syntactic_monoid()))
    print("Exports écrits dans :", args.output_dir.resolve())


if __name__ == "__main__":
    main()
