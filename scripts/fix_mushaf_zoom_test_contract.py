#!/usr/bin/env python3
"""Align zoom regression checks with the current constrained InteractiveViewer."""
from pathlib import Path
import re

path = Path("test/mushaf_zoom_stability_test.dart")
if not path.is_file():
    raise SystemExit("Mushaf zoom stability test was not restored")

lines = path.read_text(encoding="utf-8").splitlines()
obsolete = [
    index for index, line in enumerate(lines)
    if (
        "FittedBox(" in line
        or "fit: BoxFit.scaleDown" in line
        or "softWrap: false" in line
        or "TextOverflow.visible" in line
    )
    and "expect(" in line and "contains(" in line
]
if not obsolete:
    raise SystemExit("No obsolete fixed-page-fit assertions were found")

first = obsolete[0]
variable_match = re.search(r"expect\(\s*([A-Za-z_]\w*)\s*,", lines[first])
if variable_match is None:
    raise SystemExit("Could not identify source variable in zoom stability assertion")
variable = variable_match.group(1)
indent = lines[first][:len(lines[first]) - len(lines[first].lstrip())]

replacement = [
    f"{indent}expect({variable}, contains('InteractiveViewer('));",
    f"{indent}expect({variable}, contains('onInteractionEnd: _handleInteractionEnd'));",
    f"{indent}expect({variable}, contains('panEnabled: _allowPan'));",
    f"{indent}expect({variable}, contains('maxScale: 5'));",
    f"{indent}expect({variable}, contains('constrained: true'));",
    f"{indent}expect({variable}, contains('alignment: Alignment.center'));",
    f"{indent}expect({variable}, contains('boundaryMargin: const EdgeInsets.all(24)'));",
    f"{indent}expect({variable}, contains('clipBehavior: Clip.hardEdge'));",
]

updated = []
for index, line in enumerate(lines):
    if index == first:
        updated.extend(replacement)
    if index not in obsolete:
        updated.append(line)

path.write_text("\n".join(updated) + "\n", encoding="utf-8")

source = path.read_text(encoding="utf-8")
for token in (
    "InteractiveViewer(",
    "onInteractionEnd: _handleInteractionEnd",
    "panEnabled: _allowPan",
    "maxScale: 5",
    "constrained: true",
    "alignment: Alignment.center",
    "boundaryMargin: const EdgeInsets.all(24)",
    "clipBehavior: Clip.hardEdge",
):
    if token not in source:
        raise SystemExit("Zoom stability contract is incomplete: " + token)

if "FittedBox(" in source or "fit: BoxFit.scaleDown" in source:
    raise SystemExit("Legacy fixed-page-fit assertions remain in zoom test")

print(
    "MUSHAF_ZOOM_TEST_ALIGNED_WITH_STABLE_INTERACTIVE_VIEWER: "
    f"replaced {len(obsolete)} legacy layout assertions"
)
