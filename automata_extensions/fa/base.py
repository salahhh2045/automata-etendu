"""Classe commune a tous les automates finis etendus."""
from automata.fa.fa import FA

from .mixins.analyse import AnalyseMixin
from .mixins.conversions import ConversionMixin
from .mixins.grammaire import GrammaireMixin
from .mixins.visualisation import VisualisationMixin


class ExtendedFA(
    AnalyseMixin,
    ConversionMixin,
    GrammaireMixin,
    VisualisationMixin,
    FA,
):
    """Automate fini etendu (classe abstraite)."""

    __slots__ = ()
