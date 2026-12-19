"""Hive Mind: a small, deterministic multi-agent runtime.

Agents coordinate through a shared blackboard instead of calling each other,
so every run is traceable, reproducible, and testable offline.
"""

from .agents import (
    CriticAgent,
    Critique,
    Finding,
    PlannerAgent,
    SynthesizerAgent,
    WorkerAgent,
)
from .blackboard import Blackboard, Entry
from .runtime import HiveRuntime, RunResult
from .scheduler import Scheduler, SchedulerConfig
from .store import Job, RunStore
from .tools import REGISTRY, Tool, ToolError, calculate, select_tool, sort_words, text_stats

__all__ = [
    "Blackboard",
    "CriticAgent",
    "Critique",
    "Entry",
    "Finding",
    "Job",
    "HiveRuntime",
    "PlannerAgent",
    "REGISTRY",
    "RunResult",
    "RunStore",
    "Scheduler",
    "SchedulerConfig",
    "SynthesizerAgent",
    "Tool",
    "ToolError",
    "WorkerAgent",
    "calculate",
    "select_tool",
    "sort_words",
    "text_stats",
]

__version__ = "0.1.0"
