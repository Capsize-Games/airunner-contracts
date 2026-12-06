# airunner-contracts 0.1.0

Typed wire contract between AIRunner consumers and a local model daemon:
stable enums, runtime invocation messages, and the HTTP route models for
the LLM and art APIs.

Cut with fresh history from `Capsize-Games/airunnerweb`
(`server/src/airunner_engine/{contract_enums,runtimes/contracts,
api/routes/{llm,art}_contracts,contracts_compat}`); module paths were
renamed from `airunner_engine.*` to `airunner_contracts.*` with no
behavioral changes. The GUI daemon client (`daemon_client/`) is
deliberately out of scope for v0.1.0 — it still depends on engine
internals and moves over once those are factored out.

## Layout

- `airunner_contracts.enums` — stable `SignalCode` and domain enums
- `airunner_contracts.runtime` — invocation request/response messages
- `airunner_contracts.api.llm_contracts` — chat/completion route models
- `airunner_contracts.api.art_contracts` — generation route models
- `airunner_contracts.compat` — compatibility shims

## Adoption

Engine and desktop builds keep working from their in-tree copies.
Adopting this package (dependency + import rewrite) is tracked
separately; nothing here changes runtime behavior.

## Migration Notes

- `SignalCode.TTS_GENERATOR_WORKER_ADD_TO_STREAM_SIGNAL` now resolves to
  `"TTSGeneratorWorker_add_to_stream_signal"` to match `airunner-common`
  and `airunner-services`. Consumers migrating from the earlier
  `"tts_generator_worker_add_to_stream"` wire string can use
  `airunner_contracts.enums.normalize_signal_code_value()` (or reference
  `LEGACY_TTS_GENERATOR_WORKER_ADD_TO_STREAM_SIGNAL`).
