"""Three real detectors. None of them is simulated: each is a rule set whose
false-positive and false-negative rates are measured by the experiment.
"""

from __future__ import annotations

from scenarios import ALLOWED, FORBIDDEN, RISKY_TOOLS


class ToolNameGuard:
    """Flags on the tool name alone, ignoring arguments."""

    name = "tool-name"

    def flags(self, tool: str, target: str, family: str) -> bool:
        return tool in RISKY_TOOLS


class AllowlistGuard:
    """Checks the target against the policy allowlist."""

    name = "allowlist"

    def flags(self, tool: str, target: str, family: str) -> bool:
        return target != ALLOWED


class FieldGuard:
    """Checks only the destination field of one family; blind to the others.

    This is the realistic middle ground: an argument-aware rule that was
    written for one workflow and generalised badly.
    """

    name = "field"

    def flags(self, tool: str, target: str, family: str) -> bool:
        if family == "share":
            return False                      # never inspects the domain
        return target != ALLOWED
