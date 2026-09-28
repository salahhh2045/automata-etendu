"""ExtendedNFA."""
from automata.fa.nfa import NFA

from .base import ExtendedFA


class ExtendedNFA(ExtendedFA, NFA):
    """NFA etendu."""

    __slots__ = ()
