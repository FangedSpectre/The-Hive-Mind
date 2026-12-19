"""The runtime that wires agents together into a single hive run."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Callable

from .agents import (
    CriticAgent,
    Finding,
    PlannerAgent,
    SynthesizerAgent,
    WorkerAgent,
)
from .blackboard import Blackboard
from .tools import select_tool


@dataclass
class RunResult:
    """Everything a caller needs to understand one hive run."""

    task: str
    answer: str
    findings: list[Finding]
    critiques: list[dict[str, Any]]
    trace: list[dict[str, Any]]
    duration_ms: float
    board: Blackboard = field(repr=False, default_factory=Blackboard)

    def to_dict(self) -> dict[str, Any]:
        return {
            "task": self.task,
            "answer": self.answer,
            "findings": [finding.to_dict() for finding in self.findings],
            "critiques": list(self.critiques),
            "trace": list(self.trace),
            "duration_ms": round(self.duration_ms, 3),
        }


class HiveRuntime:
    """Runs plan -> execute -> review -> synthesize over a shared blackboard."""

    def __init__(
        self,
        board: Blackboard | None = None,
        planner: PlannerAgent | None = None,
        critic: CriticAgent | None = None,
        synthesizer: SynthesizerAgent | None = None,
        on_event: Callable[[dict[str, Any]], None] | None = None,
    ) -> None:
        self.board = board or Blackboard()
        self.planner = planner or PlannerAgent()
        self.critic = critic or CriticAgent()
        self.synthesizer = synthesizer or SynthesizerAgent()
        self.on_event = on_event

    def _emit(self, trace: list[dict[str, Any]], event: str, **payload: Any) -> None:
        record = {"event": event, "t": time.time(), **payload}
        trace.append(record)
        if self.on_event is not None:
            self.on_event(record)

    def run(self, task: str) -> RunResult:
        if not task or not task.strip():
            raise ValueError("task must not be empty")

        started = time.perf_counter()
        trace: list[dict[str, Any]] = []
        self._emit(trace, "run.start", task=task)

        steps = self.planner.plan(task, self.board)
        self._emit(trace, "plan.ready", steps=steps)

        findings: list[Finding] = []
        critiques: list[dict[str, Any]] = []

        for step in steps:
            tool = select_tool(step)
            if tool is None:
                finding = Finding(
                    step=step,
                    tool="none",
                    error="no tool matched this step",
                    confidence=0.0,
                )
                self._emit(trace, "step.unrouted", step=step)
            else:
                worker = WorkerAgent(tool)
                self._emit(trace, "step.dispatch", step=step, agent=worker.name)
                finding = worker.execute(step, self.board)

            findings.append(finding)
            self._emit(trace, "step.result", step=step, ok=finding.ok, value=finding.value)

            critique = self.critic.review(finding, self.board)
            critiques.append(critique.to_dict())
            self._emit(
                trace,
                "step.review",
                step=step,
                approved=critique.approved,
                notes=list(critique.notes),
            )

        approved = [critique for critique in critiques if critique["approved"]]
        if approved:
            self._emit(trace, "critique.summary", approved=len(approved), total=len(critiques))

        answer = self.synthesizer.synthesize(findings, self.board)
        duration_ms = (time.perf_counter() - started) * 1000
        self._emit(trace, "run.finish", duration_ms=round(duration_ms, 3))

        return RunResult(
            task=task,
            answer=answer,
            findings=findings,
            critiques=critiques,
            trace=trace,
            duration_ms=duration_ms,
            board=self.board,
        )
