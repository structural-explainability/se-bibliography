"""Structural checks, not verification of scholarly claims."""

from se_bibliography.models import Record


def validate(records: tuple[Record, ...]) -> list[str]:
    """Validate a tuple of Record objects for structural issues."""
    errors = []
    seen: set[str] = set()
    for record in records:
        if record.key.casefold() in seen:
            errors.append(f"Duplicate citation key: {record.key}")
        seen.add(record.key.casefold())
        if not record.title:
            errors.append(f"Missing title: {record.key}")
    return errors
