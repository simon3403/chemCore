"""Immutable bounded evidence citation records for ChemCore (M8-A).

This subpackage provides caller-supplied citation targets, structural citation
statuses, citation requests, and citation responses with structural validation
only. It holds records over stored artifact identifiers and structural fields;
it performs no composition, rendering, lookup, or computation, and adds no LLM,
NLP, RAG, corpus, embeddings, generated prose, interpretation, advice, score,
threshold, alarm, severity, prediction, root cause, or safety conclusion.
"""

from chemcore.citation.exceptions import CitationValidationError
from chemcore.citation.models import (
    CitationRequest,
    CitationResponse,
    CitationStatus,
    CitationTarget,
)

__all__ = [
    "CitationRequest",
    "CitationResponse",
    "CitationStatus",
    "CitationTarget",
    "CitationValidationError",
]
