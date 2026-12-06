"""Neutral chat message contract."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from airunner_contracts.runtime.message_role import MessageRole
from airunner_contracts.runtime.tool_validation import (
    MAX_LLM_TOOL_CALLS,
    MAX_LLM_TOOL_CALL_ID_CHARS,
    MAX_LLM_TOOL_NAME_CHARS,
    validate_message_tool_calls,
)


class ChatMessage(BaseModel):
    """Neutral chat message representation."""

    model_config = ConfigDict(extra="forbid")

    role: MessageRole
    content: Optional[str] = None
    name: Optional[str] = Field(default=None, max_length=MAX_LLM_TOOL_NAME_CHARS)
    tool_calls: List[Dict[str, Any]] = Field(
        default_factory=list, max_length=MAX_LLM_TOOL_CALLS
    )
    tool_call_id: Optional[str] = Field(
        default=None, min_length=1, max_length=MAX_LLM_TOOL_CALL_ID_CHARS
    )

    @field_validator("tool_calls")
    @classmethod
    def _validate_tool_calls(
        cls, value: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        return validate_message_tool_calls(value)

    @model_validator(mode="after")
    def _validate_tool_message_shape(self) -> "ChatMessage":
        if self.tool_calls and self.role is not MessageRole.ASSISTANT:
            raise ValueError("only assistant messages may contain tool calls")
        if self.role is MessageRole.TOOL and not self.tool_call_id:
            raise ValueError("tool messages require tool_call_id")
        if self.tool_call_id is not None and self.role is not MessageRole.TOOL:
            raise ValueError("tool_call_id is only valid on tool messages")
        if self.content is None and not (
            self.role is MessageRole.ASSISTANT and self.tool_calls
        ):
            raise ValueError(
                "null content is only valid for assistant tool calls"
            )
        return self
