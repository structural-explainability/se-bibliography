"""Group by primary section in input order."""

from se_bibliography.models import Record


def group_sections(records: tuple[Record, ...]) -> dict[str, list[Record]]:
    """Group records by their primary section."""
    groups: dict[str, list[Record]] = {}
    for record in records:
        groups.setdefault(record.section, []).append(record)
    return groups
