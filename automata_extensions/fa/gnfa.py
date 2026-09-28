"""ExtendedGNFA."""
from automata.fa.gnfa import GNFA

from .base import ExtendedFA


class ExtendedGNFA(ExtendedFA, GNFA):
    """GNFA etendu."""

    __slots__ = ()
