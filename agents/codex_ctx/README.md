# codex_ctx-v1.1.1

Codex agent for Valkyrie (from `codex-v1.0.0` in `vals-ai/public-agent-registry`) with a runtime `context_mode` kwarg. Same tasks and grader in every mode.

| `-k context_mode` | Context across `[[steps]]` |
|---|---|
| `fresh` (default) | New Codex session each stage. Earlier sessions (`~/.codex/sessions` etc.) are deleted first, so state comes only from the workspace. |
| `specialized` | Fresh context each stage (as `fresh`) plus one specialist system prompt per stage (`roles/*.md`), prepended to the instruction and picked from the stage title: discovery → value engineering → security/procurement → negotiation → legal/signature → close/deal desk → CS handoff → expansion. Unknown titles get a short generic role. |
| `resume` | One session across all stages: later stages run `codex exec resume <thread id>`. Codex auto-compacts when the context fills. |

```bash
valk agent push agents/codex_ctx
valk run start --agent codex_ctx-v1.1.1 --dataset multistep-revenue/smoke \
  --model openai/gpt-5.5 --provider modal -k context_mode resume \
  -s OPENAI_API_KEY openai-api-key
```

OpenAI models can also run through OpenRouter: pass `--model openrouter/openai/<model>` with
`-s OPENROUTER_API_KEY openrouter-api-key` and no OpenAI key. Codex then uses OpenRouter's Responses API.
