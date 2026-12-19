"""Deterministic plain-text rendering of stored evidence patterns (M5-C).

This module only displays fields already stored in a caller-supplied
:class:`~chemcore.patterns.EvidencePattern`. Nothing is sorted, aggregated,
filled in, or inferred. A rendered pattern is not a finding, a prediction, or
a safety conclusion; the renderer adds no interpretation, score, probability,
risk, severity, alarm, root cause, advice, or conclusion.
"""

from __future__ import annotations

from chemcore.patterns.models import EvidencePattern


def _flat(text: str) -> str:
    """Flatten embedded newlines for display without changing stored data."""
    return text.replace("\r", " ").replace("\n", " ")


def render_evidence_pattern_text(pattern: EvidencePattern) -> str:
    """Render an evidence pattern as deterministic plain text.

    Only stored values are shown, in stored order: the pattern id, every group
    key as ``field: value``, every structural count as
    ``field, value, status, count``, and every limitation. Empty keys, counts,
    and limitations are shown with ``none`` markers; no zeros or other values
    are invented. Newlines in caller-supplied text are flattened for display
    without changing the stored data.

    Args:
        pattern: The caller-supplied evidence pattern to render.

    Returns:
        A deterministic plain-text representation of the pattern.
    """
    lines = [
        "EVIDENCE PATTERN - structural report; no safety conclusion",
        f"pattern_id: {_flat(pattern.pattern_id)}",
        "keys:",
    ]
    lines.extend(
        [f"  - {key.field.value}: {_flat(key.value)}" for key in pattern.keys]
        or ["  - none"]
    )
    lines.append("counts:")
    lines.extend(
        [
            f"  - {count.key.field.value}, {_flat(count.key.value)}, "
            f"{count.status.value}, {count.count}"
            for count in pattern.counts
        ]
        or ["  - none"]
    )
    lines.append("limitations:")
    lines.extend(
        [f"  - {_flat(limitation)}" for limitation in pattern.limitations]
        or ["  - none"]
    )
    return "\n".join(lines)


__all__ = ["render_evidence_pattern_text"]
