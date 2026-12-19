"""Immutable bounded evidence citation records and composition for ChemCore (M8).

This subpackage provides caller-supplied citation targets, structural citation
statuses, citation requests, and citation responses, plus deterministic
citation composition and explicit structural refusals (M8-A and M8-B). It
holds records over stored artifact identifiers and structural fields; it
performs no rendering, lookup beyond exact identifier matching, or
computation, and adds no LLM, NLP, RAG, corpus, embeddings, generated prose,
interpretation, advice, score, threshold, alarm, severity, prediction, root
cause, or safety conclusion.
"""

from chemcore.citation.exceptions import CitationValidationError
from chemcore.citation.models import (
    CitationRequest,
    CitationResponse,
    CitationStatus,
    CitationTarget,
)
from chemcore.citation.service import compose_citation, refuse_out_of_scope

__all__ = [
    "CitationRequest",
    "CitationResponse",
    "CitationStatus",
    "CitationTarget",
    "CitationValidationError",
    "compose_citation",
    "refuse_out_of_scope",
]
