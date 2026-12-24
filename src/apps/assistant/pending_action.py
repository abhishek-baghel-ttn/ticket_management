"""Serializable pending tool call awaiting user confirmation."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class PendingAction:
    """A write operation stored on the conversation until confirmed."""

    tool: str
    arguments: dict[str, Any]
    summary: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "tool": self.tool,
            "arguments": self.arguments,
            "summary": self.summary,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "PendingAction | None":
        if not data or not isinstance(data, dict):
            return None
        tool = data.get("tool")
        arguments = data.get("arguments")
        summary = data.get("summary")
        if not isinstance(tool, str) or not isinstance(arguments, dict):
            return None
        if not isinstance(summary, str):
            summary = "Proceed with this action?"
        return cls(tool=tool, arguments=arguments, summary=summary)
