"""Deterministic plain-text rendering of stored citation responses (M8-C).

This module only displays fields already stored in a caller-supplied
:class:`~chemcore.citation.CitationResponse`. Nothing is sorted, aggregated,
filled in, or inferred. A rendered response is structural citation text only:
it adds no interpretation, generated prose, score, severity, alarm, prediction,
root cause, advice, or safety conclusion.
"""

from __future__ import annotations

from chemcore.citation.models import CitationResponse


def _flat(text: str) -> str:
    """Flatten embedded newlines for display without changing stored data."""
    return text.replace("\r", " ").replace("\n", " ")


def render_citation_text(response: CitationResponse) -> str:
    """Render a citation response as deterministic plain text.

    Only stored values are shown, in stored order: the request id, target
    value, subject id, status value, every reference as ``field: value``, and
    every limitation. Empty references and limitations are shown with ``none``
    markers; no values are invented. Newlines in caller-supplied text are
    flattened for display without changing the stored data.

    Args:
        response: The caller-supplied structural citation response to render.

    Returns:
        A deterministic plain-text representation of the response.
    """
    lines = [
        "CITATION RESPONSE - structural citation; no safety conclusion",
        f"request_id: {_flat(response.request_id)}",
        f"target: {response.target.value}",
        f"subject_id: {_flat(response.subject_id)}",
        f"status: {response.status.value}",
        "references:",
    ]
    lines.extend(
        [f"  - {_flat(field)}: {_flat(value)}" for field, value in response.references]
        or ["  - none"]
    )
    lines.append("limitations:")
    lines.extend(
        [f"  - {_flat(limitation)}" for limitation in response.limitations]
        or ["  - none"]
    )
    return "\n".join(lines)


__all__ = ["render_citation_text"]
