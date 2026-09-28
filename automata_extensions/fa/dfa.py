"""ExtendedDFA."""
from automata.fa.dfa import DFA

from .base import ExtendedFA


class ExtendedDFA(ExtendedFA, DFA):
    """DFA etendu."""

    __slots__ = ()
