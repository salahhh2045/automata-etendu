from pathlib import Path

from automata_extensions.fa import ExtendedDFA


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

output = Path(__file__).parent
(output / "automaton.dot").write_text(automate.dot(), encoding="utf-8")
(output / "automaton.svg").write_text(automate.svg(), encoding="utf-8")
(output / "automaton.pdf").write_bytes(automate.pdf())
(output / "automaton.tex").write_text(automate.tikz(), encoding="utf-8")

print("Le mot 'ba' est accepté :", automate.accepts_input("ba"))
print("Regex :", automate.to_regex())
print("Taille du monoïde syntaxique :", len(automate.syntactic_monoid()))
