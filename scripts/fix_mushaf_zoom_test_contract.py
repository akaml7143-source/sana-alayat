#!/usr/bin/env python3
"""Align the zoom regression test with the current constrained InteractiveViewer."""
from pathlib import Path
import re

path = Path("test/mushaf_zoom_stability_test.dart")
if not path.is_file():
    raise SystemExit("Mushaf zoom stability test was not restored")

lines = path.read_text(encoding="utf-8").splitlines()
matches = [
    index for index, line in enumerate(lines)
    if "FittedBox(" in line and "expect(" in line and "contains(" in line
]
if len(matches) != 1:
    raise SystemExit(
        "Expected exactly one obsolete FittedBox source assertion; "
        f"found {len(matches)}"
    )

index = matches[0]
indent = lines[index][:len(lines[index]) - len(lines[index].lstrip())]
variable_match = re.search(r"expect\(\s*([A-Za-z_]\w*)\s*,", lines[index])
if variable_match is None:
    raise SystemExit("Could not identify source variable in zoom stability assertion")
variable = variable_match.group(1)

replacement = [
    f"{indent}expect({variable}, contains('InteractiveViewer('));",
    f"{indent}expect({variable}, contains('onInteractionEnd: _handleInteractionEnd'));",
    f"{indent}expect({variable}, contains('panEnabled: _allowPan'));",
    f"{indent}expect({variable}, contains('maxScale: 5'));",
    f"{indent}expect({variable}, contains('constrained: true'));",
    f"{indent}expect({variable}, contains('boundaryMargin: const EdgeInsets.all(24)'));",
]
lines[index:index + 1] = replacement
path.write_text("\n".join(lines) + "\n", encoding="utf-8")

source = path.read_text(encoding="utf-8")
for token in (
    "InteractiveViewer(",
    "onInteractionEnd: _handleInteractionEnd",
    "panEnabled: _allowPan",
    "maxScale: 5",
    "constrained: true",
    "boundaryMargin: const EdgeInsets.all(24)",
):
    if token not in source:
        raise SystemExit("Zoom stability contract is incomplete: " + token)

print("MUSHAF_ZOOM_TEST_ALIGNED_WITH_STABLE_INTERACTIVE_VIEWER")
