"""Deterministic plain-text rendering of stored provenance explanations (M6-C).

This module only displays fields already stored in a caller-supplied
:class:`~chemcore.provenance.ProvenanceExplanation`. Nothing is sorted,
aggregated, filled in, or inferred. A rendered explanation is a structural
restatement: it explains why a stored status occurred, never what will happen,
and adds no interpretation, score, severity, alarm, prediction, root cause,
advice, or safety conclusion.
"""

from __future__ import annotations

from chemcore.provenance.models import ProvenanceExplanation


def _flat(text: str) -> str:
    """Flatten embedded newlines for display without changing stored data."""
    return text.replace("\r", " ").replace("\n", " ")


def render_provenance_text(explanation: ProvenanceExplanation) -> str:
    """Render a provenance explanation as deterministic plain text.

    Only stored values are shown, in stored order: the explanation id, the
    subject id, every reference as ``field: value``, and every limitation.
    Empty references and limitations are shown with ``none`` markers; no
    values are invented. Newlines in caller-supplied text are flattened for
    display without changing the stored data.

    Args:
        explanation: The caller-supplied provenance explanation to render.

    Returns:
        A deterministic plain-text representation of the explanation.
    """
    lines = [
        "PROVENANCE EXPLANATION - structural restatement; no safety conclusion",
        f"explanation_id: {_flat(explanation.explanation_id)}",
        f"subject_id: {_flat(explanation.subject_id)}",
        "references:",
    ]
    lines.extend(
        [
            f"  - {reference.field.value}: {_flat(reference.value)}"
            for reference in explanation.references
        ]
        or ["  - none"]
    )
    lines.append("limitations:")
    lines.extend(
        [f"  - {_flat(limitation)}" for limitation in explanation.limitations]
        or ["  - none"]
    )
    return "\n".join(lines)


__all__ = ["render_provenance_text"]
