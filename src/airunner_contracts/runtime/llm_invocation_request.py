"""LLM invocation request contract."""

from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, field_validator

from airunner_contracts.runtime.chat_message import ChatMessage
from airunner_contracts.runtime.tool_validation import (
    MAX_LLM_FUNCTION_TOOLS,
    validate_function_tools,
    validate_tool_choice,
)


class LLMInvocationRequest(BaseModel):
    """Request payload for LLM invocation."""

    model_config = ConfigDict(extra="forbid")

    model: Optional[str] = None
    model_service: Optional[str] = None
    messages: List[ChatMessage] = Field(default_factory=list)
    max_tokens: Optional[int] = None
    temperature: float = 0.7
    stream: bool = False
    tools: List[Dict[str, Any]] = Field(
        default_factory=list, max_length=MAX_LLM_FUNCTION_TOOLS
    )
    tool_choice: Optional[Union[str, Dict[str, Any]]] = None
    enable_thinking: Optional[bool] = None
    reasoning_effort: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("tools")
    @classmethod
    def _validate_tools(
        cls, value: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        return validate_function_tools(value)

    @field_validator("tool_choice")
    @classmethod
    def _validate_tool_choice(
        cls, value: Optional[Union[str, Dict[str, Any]]]
    ) -> Optional[Union[str, Dict[str, Any]]]:
        return validate_tool_choice(value)
