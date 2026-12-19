"""Optional read-only HTTP adapter for ChemCore evidence access (M7-C).

This sibling package lives outside the independent ``chemcore`` core. It is
GET-only and read-only over caller-supplied in-memory artifacts, and uses only
``chemcore.access`` outputs. It adds no interpretation, score, severity,
prediction, advice, or safety conclusion.
"""
