# claude_code_ctx-v1.0.0

Claude Code agent for Valkyrie with a runtime `context_mode` kwarg. Same tasks and grader in every mode.

| `-k context_mode` | Context across `[[steps]]` |
|---|---|
| `fresh` (default) | New conversation each stage. Earlier stages' Claude transcripts (`~/.claude/projects` etc.) are deleted first, so the agent can only recover state from the workspace (deal plan, CRM, sent emails, evidence). |
| `specialized` | Fresh context each stage (as `fresh`) plus one specialist system prompt per stage (`roles/*.md`, researched in `docs/specialized-agent-prompts.md`), prepended to the instruction and picked from the stage title: discovery → value engineering → security/procurement → negotiation → legal/signature → close/deal desk → CS handoff → expansion. Unknown titles get a short generic role. |
| `resume` | One conversation across all stages: each stage runs `claude -p --resume <previous session id>`. Claude Code auto-compacts when the context fills. |

The session id is kept in `~/.rb_agent_ctx/session_id`, which persists because every step runs in the same container.

```bash
valk agent push agents/claude_code_ctx
valk run start --agent claude_code_ctx-v1.0.0 --dataset multistep-revenue/smoke \
  --model anthropic/claude-sonnet-4-6 --provider modal -k context_mode resume \
  -s ANTHROPIC_API_KEY anthropic-api-key
```

Based on `claude_code-v1.0.0` from `vals-ai/public-agent-registry`; only `contract.yaml` and `collect_outputs.py` differ.
