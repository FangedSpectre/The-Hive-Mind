"""Agents that participate in a hive run.

Each agent has one narrow job and communicates only through the blackboard.
`PlannerAgent` decomposes a task, `WorkerAgent` executes a single step with a
tool, `CriticAgent` checks the result, and `SynthesizerAgent` assembles the
final answer.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from .blackboard import Blackboard
from .tools import Tool, ToolError


@dataclass
class Finding:
    """The outcome of one worker attempting one step."""

    step: str
    tool: str
    value: Any = None
    error: str | None = None
    confidence: float = 1.0

    @property
    def ok(self) -> bool:
        return self.error is None

    def to_dict(self) -> dict[str, Any]:
        return {
            "step": self.step,
            "tool": self.tool,
            "value": self.value,
            "error": self.error,
            "confidence": self.confidence,
            "ok": self.ok,
        }


@dataclass
class Critique:
    """A critic's verdict on a finding."""

    step: str
    approved: bool
    notes: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {"step": self.step, "approved": self.approved, "notes": list(self.notes)}


class PlannerAgent:
    """Split a task into ordered steps, posting the plan to the blackboard."""

    name = "planner"

    _SPLIT = re.compile(r"\s*(?:;|\bthen\b|\band then\b|\n+|\u2192|->)\s*", re.I)

    def plan(self, task: str, board: Blackboard) -> list[str]:
        raw = [part.strip(" .") for part in self._SPLIT.split(task) if part.strip(" .")]
        steps = raw or [task.strip()]
        board.post("plan", steps, author=self.name, tags=("plan", "task"))
        return steps


class WorkerAgent:
    """Execute one step with the tool it was assigned."""

    def __init__(self, tool: Tool) -> None:
        self.tool = tool
        self.name = f"worker:{tool.name}"

    def execute(self, step: str, board: Blackboard) -> Finding:
        try:
            value = self.tool.run(step)
            finding = Finding(step=step, tool=self.tool.name, value=value)
        except ToolError as exc:
            finding = Finding(step=step, tool=self.tool.name, error=str(exc), confidence=0.0)

        board.post(
            f"finding:{self.tool.name}",
            finding.to_dict(),
            author=self.name,
            tags=("finding", "result" if finding.ok else "error"),
            confidence=finding.confidence,
        )
        return finding


class CriticAgent:
    """Sanity-check findings before they reach the final answer."""

    name = "critic"

    _REQUIRED = ("step", "tool", "ok")

    def review(self, finding: Finding, board: Blackboard) -> Critique:
        notes: list[str] = []

        if not finding.ok:
            notes.append(f"step failed: {finding.error}")
        if finding.ok and finding.value in (None, "", [], {}):
            notes.append("step produced an empty result")
        if finding.ok and isinstance(finding.value, float) and finding.value != finding.value:
            notes.append("result is not a number (NaN)")

        approved = not notes
        critique = Critique(step=finding.step, approved=approved, notes=tuple(notes))
        board.post(
            f"critique:{finding.tool}",
            critique.to_dict(),
            author=self.name,
            tags=("critique", "approved" if approved else "rejected"),
            confidence=1.0 if approved else 0.5,
        )
        return critique


class SynthesizerAgent:
    """Combine approved findings into a readable answer."""

    name = "synthesizer"

    def synthesize(self, findings: list[Finding], board: Blackboard) -> str:
        if not findings:
            answer = "No steps were produced for this task."
        else:
            lines = []
            for finding in findings:
                if finding.ok:
                    lines.append(f"- {finding.step} -> {finding.value} ({finding.tool})")
                else:
                    lines.append(f"- {finding.step} -> failed: {finding.error} ({finding.tool})")
            answer = "\n".join(lines)

        board.post("answer", answer, author=self.name, tags=("answer", "final"))
        return answer
