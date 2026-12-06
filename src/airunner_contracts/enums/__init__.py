"""Service-owned enum definitions, one enum per file."""

from airunner_contracts.enums.art_version import ArtVersion
from airunner_contracts.enums.available_language import (
    AvailableLanguage,
)
from airunner_contracts.enums.canvas_tool_name import CanvasToolName
from airunner_contracts.enums.engine_response_code import (
    EngineResponseCode,
)
from airunner_contracts.enums.gender import Gender
from airunner_contracts.enums.generator_section import (
    GeneratorSection,
)
from airunner_contracts.enums.image_generator import ImageGenerator
from airunner_contracts.enums.llm_action_type import LLMActionType
from airunner_contracts.enums.mode import Mode
from airunner_contracts.enums.model_service import ModelService
from airunner_contracts.enums.model_status import ModelStatus
from airunner_contracts.enums.model_type import ModelType
from airunner_contracts.enums.normalizers import (
    DEFAULT_ART_VERSION,
    DEFAULT_IMAGE_GENERATOR,
    normalize_art_version,
    normalize_image_generator_name,
)
from airunner_contracts.enums.scheduler import Scheduler
from airunner_contracts.enums.signal_code import (
    LEGACY_TTS_GENERATOR_WORKER_ADD_TO_STREAM_SIGNAL,
    SignalCode,
    normalize_signal_code_value,
)
from airunner_contracts.enums.tts_model import TTSModel

# Keep legacy alias so any external code importing StableDiffusionVersion
# still works.
StableDiffusionVersion = ArtVersion

__all__ = [
    "AvailableLanguage",
    "CanvasToolName",
    "DEFAULT_ART_VERSION",
    "DEFAULT_IMAGE_GENERATOR",
    "EngineResponseCode",
    "Gender",
    "GeneratorSection",
    "ImageGenerator",
    "LEGACY_TTS_GENERATOR_WORKER_ADD_TO_STREAM_SIGNAL",
    "LLMActionType",
    "Mode",
    "ModelService",
    "ModelStatus",
    "ModelType",
    "Scheduler",
    "SignalCode",
    "ArtVersion",
    "StableDiffusionVersion",
    "TTSModel",
    "normalize_art_version",
    "normalize_image_generator_name",
    "normalize_signal_code_value",
]
