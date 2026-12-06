"""Parity tests for airunner-contracts enums, runtime models, and validators."""

import math

import pytest
from pydantic import ValidationError

from airunner_contracts.enums import (
    LEGACY_TTS_GENERATOR_WORKER_ADD_TO_STREAM_SIGNAL,
    SignalCode,
    normalize_signal_code_value,
)
from airunner_contracts.runtime import (
    ChatMessage,
    LLMInvocationRequest,
    MessageRole,
    TTSInvocationRequest,
)
from airunner_contracts.runtime.tool_validation import (
    MAX_LLM_FUNCTION_TOOLS,
    MAX_LLM_TOOL_ARGUMENT_BYTES,
    MAX_LLM_TOOL_CALL_ID_CHARS,
    MAX_LLM_TOOL_CALLS,
    MAX_LLM_TOOL_NAME_CHARS,
)
from airunner_contracts.runtime.tts_invocation_request import (
    TTS_NAME_MAX_LENGTH,
    TTS_SPEED_MAX,
    TTS_SPEED_MIN,
    TTS_TEXT_MAX_LENGTH,
)


def _valid_tool(name: str = "lookup_weather") -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": "Look up weather for a location.",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
            "strict": True,
        },
    }


def _valid_tool_call(
    call_id: str = "call_1",
    name: str = "lookup_weather",
    arguments: str = '{"city":"NYC"}',
) -> dict:
    return {
        "id": call_id,
        "type": "function",
        "function": {"name": name, "arguments": arguments},
    }


def test_tts_stream_signal_matches_canonical_value() -> None:
    assert (
        SignalCode.TTS_GENERATOR_WORKER_ADD_TO_STREAM_SIGNAL.value
        == "TTSGeneratorWorker_add_to_stream_signal"
    )
    assert (
        LEGACY_TTS_GENERATOR_WORKER_ADD_TO_STREAM_SIGNAL
        == "tts_generator_worker_add_to_stream"
    )
    assert (
        normalize_signal_code_value(
            LEGACY_TTS_GENERATOR_WORKER_ADD_TO_STREAM_SIGNAL
        )
        == SignalCode.TTS_GENERATOR_WORKER_ADD_TO_STREAM_SIGNAL.value
    )
    assert (
        normalize_signal_code_value("TTSGeneratorWorker_add_to_stream_signal")
        == "TTSGeneratorWorker_add_to_stream_signal"
    )
    assert normalize_signal_code_value("other_signal") == "other_signal"


def test_chat_message_tool_calling_parity() -> None:
    user_msg = ChatMessage(role=MessageRole.USER, content="Hello", name="alice")
    assert user_msg.content == "Hello"
    assert user_msg.tool_calls == []
    assert user_msg.tool_call_id is None

    # Assistant message with tool_calls may omit content or pass content=None
    assistant_omitted = ChatMessage(
        role=MessageRole.ASSISTANT,
        tool_calls=[_valid_tool_call()],
    )
    assert assistant_omitted.content is None
    assert len(assistant_omitted.tool_calls) == 1

    assistant_null = ChatMessage(
        role=MessageRole.ASSISTANT,
        content=None,
        tool_calls=[_valid_tool_call()],
    )
    assert assistant_null.content is None

    tool_msg = ChatMessage(
        role=MessageRole.TOOL,
        content='{"temp": 72}',
        tool_call_id="call_1",
        name="lookup_weather",
    )
    assert tool_msg.tool_call_id == "call_1"


@pytest.mark.parametrize(
    "kwargs",
    [
        {"role": MessageRole.USER, "content": None},
        {"role": MessageRole.USER},
        {"role": MessageRole.ASSISTANT, "content": None},
        {
            "role": MessageRole.USER,
            "content": "hi",
            "tool_calls": [_valid_tool_call()],
        },
        {"role": MessageRole.TOOL, "content": "result"},
        {
            "role": MessageRole.USER,
            "content": "hi",
            "tool_call_id": "call_1",
        },
        {
            "role": MessageRole.ASSISTANT,
            "content": None,
            "tool_calls": [{"type": "other"}],
        },
        {
            "role": MessageRole.ASSISTANT,
            "content": None,
            "tool_calls": [_valid_tool_call(call_id="   ")],
        },
        {
            "role": MessageRole.ASSISTANT,
            "content": None,
            "tool_calls": [_valid_tool_call(name="bad\nname")],
        },
        {
            "role": MessageRole.ASSISTANT,
            "content": None,
            "tool_calls": [
                _valid_tool_call(
                    arguments="x" * (MAX_LLM_TOOL_ARGUMENT_BYTES + 1)
                )
            ],
        },
        {
            "role": MessageRole.ASSISTANT,
            "content": None,
            "tool_calls": [
                _valid_tool_call(call_id=f"c_{i}")
                for i in range(MAX_LLM_TOOL_CALLS + 1)
            ],
        },
        {
            "role": MessageRole.TOOL,
            "content": "ok",
            "tool_call_id": "x" * (MAX_LLM_TOOL_CALL_ID_CHARS + 1),
        },
        {
            "role": MessageRole.USER,
            "content": "ok",
            "name": "x" * (MAX_LLM_TOOL_NAME_CHARS + 1),
        },
    ],
)
def test_chat_message_rejects_invalid_tool_shapes(kwargs: dict) -> None:
    with pytest.raises(ValidationError):
        ChatMessage(**kwargs)


def test_llm_invocation_request_tools_and_tool_choice_parity() -> None:
    req = LLMInvocationRequest(
        model="local-model",
        model_service="local",
        reasoning_effort="medium",
        messages=[ChatMessage(role=MessageRole.USER, content="Weather?")],
        tools=[_valid_tool()],
        tool_choice={"type": "function", "function": {"name": "lookup_weather"}},
    )
    assert len(req.tools) == 1
    assert req.tool_choice == {
        "type": "function",
        "function": {"name": "lookup_weather"},
    }
    assert req.model_service == "local"
    assert req.reasoning_effort == "medium"

    req_auto = LLMInvocationRequest(tool_choice="auto")
    assert req_auto.tool_choice == "auto"


@pytest.mark.parametrize(
    "kwargs",
    [
        {"tools": [_valid_tool(f"fn_{i}") for i in range(MAX_LLM_FUNCTION_TOOLS + 1)]},
        {"tools": [{"type": "code_interpreter"}]},
        {"tools": [{"type": "function", "function": {"name": "bad\x00name"}}]},
        {"tools": [{"type": "function", "function": {"name": "ok", "parameters": "bad"}}]},
        {"tools": [{"type": "function", "function": {"name": "ok", "strict": "yes"}}]},
        {"tool_choice": "   "},
        {"tool_choice": "x" * (MAX_LLM_TOOL_NAME_CHARS + 1)},
        {"tool_choice": {"type": "auto"}},
        {"tool_choice": {"type": "function", "function": {"name": "bad\rname"}}},
    ],
)
def test_llm_invocation_request_rejects_invalid_tools_and_choice(
    kwargs: dict,
) -> None:
    with pytest.raises(ValidationError):
        LLMInvocationRequest(**kwargs)


def test_tts_invocation_request_validators_parity() -> None:
    req = TTSInvocationRequest(
        text="x" * TTS_TEXT_MAX_LENGTH,
        model="  kokoro  ",
        voice="  af_heart  ",
        speed=TTS_SPEED_MIN,
    )
    assert req.model == "kokoro"
    assert req.voice == "af_heart"
    assert req.speed == TTS_SPEED_MIN

    req_max = TTSInvocationRequest(text="Hello", speed=TTS_SPEED_MAX)
    assert req_max.speed == TTS_SPEED_MAX


@pytest.mark.parametrize(
    "kwargs",
    [
        {"text": ""},
        {"text": "   \t\n  "},
        {"text": "x" * (TTS_TEXT_MAX_LENGTH + 1)},
        {"text": "hello", "speed": TTS_SPEED_MIN - 0.01},
        {"text": "hello", "speed": TTS_SPEED_MAX + 0.01},
        {"text": "hello", "speed": math.nan},
        {"text": "hello", "speed": math.inf},
        {"text": "hello", "model": "   "},
        {"text": "hello", "voice": ""},
        {"text": "hello", "model": "bad\x00model"},
        {"text": "hello", "voice": "bad\nvoice"},
        {"text": "hello", "voice": "bad\rvoice"},
        {"text": "hello", "model": "m" * (TTS_NAME_MAX_LENGTH + 1)},
        {"text": "hello", "voice": "v" * (TTS_NAME_MAX_LENGTH + 1)},
    ],
)
def test_tts_invocation_request_rejects_invalid_inputs(kwargs: dict) -> None:
    with pytest.raises(ValidationError):
        TTSInvocationRequest(**kwargs)
