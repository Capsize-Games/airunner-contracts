"""Shared validation helpers for LLM tool schemas and tool-call messages."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional, Union

MAX_LLM_FUNCTION_TOOLS = 16
MAX_LLM_FUNCTION_TOOL_BYTES = 64 * 1024
MAX_LLM_TOOL_CALLS = 16
MAX_LLM_TOOL_CALL_BYTES = 64 * 1024
MAX_LLM_TOOL_ARGUMENT_BYTES = 16 * 1024
MAX_LLM_TOOL_NAME_CHARS = 128
MAX_LLM_TOOL_CALL_ID_CHARS = 256


def _bounded_json_size(value: Any, limit: int, label: str) -> None:
    try:
        size = len(
            json.dumps(
                value,
                ensure_ascii=False,
                separators=(",", ":"),
                allow_nan=False,
            ).encode("utf-8")
        )
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must contain JSON values") from exc
    if size > limit:
        raise ValueError(f"{label} exceeds the configured size limit")


def _valid_function_name(value: Any) -> bool:
    return (
        isinstance(value, str)
        and bool(value.strip())
        and len(value) <= MAX_LLM_TOOL_NAME_CHARS
        and not any(char in value for char in ("\x00", "\n", "\r"))
    )


def validate_function_tools(
    value: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Bound standard function definitions; schemas are forwarded, never executed."""
    if len(value) > MAX_LLM_FUNCTION_TOOLS:
        raise ValueError("too many function tools")
    for tool in value:
        function = tool.get("function") if isinstance(tool, dict) else None
        if (
            not isinstance(tool, dict)
            or tool.get("type") != "function"
            or not isinstance(function, dict)
        ):
            raise ValueError(
                "function tools must use the standard function schema"
            )
        if not _valid_function_name(function.get("name")):
            raise ValueError("function name is invalid")
        description = function.get("description")
        if description is not None and (
            not isinstance(description, str) or len(description) > 4096
        ):
            raise ValueError("function description is invalid")
        parameters = function.get("parameters")
        if parameters is not None and not isinstance(parameters, dict):
            raise ValueError("function parameters must be a JSON schema object")
        strict = function.get("strict")
        if strict is not None and not isinstance(strict, bool):
            raise ValueError("function strict must be a boolean")
    _bounded_json_size(value, MAX_LLM_FUNCTION_TOOL_BYTES, "function tools")
    return value


def validate_tool_choice(
    value: Optional[Union[str, Dict[str, Any]]],
) -> Optional[Union[str, Dict[str, Any]]]:
    """Bound string and standard named-function tool choices."""
    if value is None:
        return None
    if isinstance(value, str):
        if not value.strip() or len(value) > MAX_LLM_TOOL_NAME_CHARS:
            raise ValueError("tool choice is invalid")
        return value
    if not isinstance(value, dict):
        raise ValueError(
            "tool choice must be a string or function choice object"
        )
    function = value.get("function")
    if (
        value.get("type") != "function"
        or not isinstance(function, dict)
        or not _valid_function_name(function.get("name"))
    ):
        raise ValueError("function tool choice is invalid")
    _bounded_json_size(value, 1024, "tool choice")
    return value


def validate_message_tool_calls(
    value: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Bound standard assistant function-call messages before backend forwarding."""
    if len(value) > MAX_LLM_TOOL_CALLS:
        raise ValueError("too many tool calls in one message")
    for call in value:
        function = call.get("function") if isinstance(call, dict) else None
        if (
            not isinstance(call, dict)
            or call.get("type") != "function"
            or not isinstance(function, dict)
        ):
            raise ValueError(
                "tool calls must use the standard function-call shape"
            )
        call_id = call.get("id")
        if (
            not isinstance(call_id, str)
            or not call_id.strip()
            or len(call_id) > MAX_LLM_TOOL_CALL_ID_CHARS
        ):
            raise ValueError("tool call id is invalid")
        if not _valid_function_name(function.get("name")):
            raise ValueError("tool call function name is invalid")
        arguments = function.get("arguments")
        if (
            not isinstance(arguments, str)
            or len(arguments.encode("utf-8")) > MAX_LLM_TOOL_ARGUMENT_BYTES
        ):
            raise ValueError("tool call arguments are invalid")
    _bounded_json_size(value, MAX_LLM_TOOL_CALL_BYTES, "message tool calls")
    return value
