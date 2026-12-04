# CLAUDE.md — mthds-plugins

Claude Code skills plugin for building, running, validating, and editing AI methods (.mthds bundles) using the `mthds-agent` CLI.

## Repository Structure

```
.claude-plugin/
├── plugin-base.json           # Shared plugin fields (author, repo, license)
└── marketplace.json           # Marketplace listing (all plugins)
.codex-plugin/
└── plugin-base.json           # Shared Codex plugin manifest fields
.agents/plugins/
└── marketplace.json           # Codex-discoverable copy of packaging/codex-marketplace.json (generated)
packaging/
└── codex-marketplace.json     # Canonical Codex marketplace packaging spec
targets/
├── defaults.toml              # Shared template variable defaults
├── prod.toml                  # Prod target config (version, identity)
├── dev.toml                   # Dev target config (version, identity, local install paths)
└── codex.toml                 # Codex target config (version, identity)
templates/                     # SOURCE OF TRUTH — all .j2 templates live here
├── skills/
│   ├── mthds-design/SKILL.md.j2  # Jinja2 template for each skill
│   ├── mthds-check/SKILL.md.j2
│   ├── ...
│   └── shared/
│       ├── frontmatter.md.j2      # Common YAML frontmatter (included by templates)
│       ├── preamble.md.j2         # Step 0 environment check (included by templates)
│       ├── mthds-agent-guide.md.j2  # CLI reference (rendered per target)
│       ├── error-handling.md.j2   # Error recovery (rendered per target)
│       ├── mthds-reference.md.j2  # MTHDS language reference (rendered per target)
│       ├── native-content-types.md.j2  # Type documentation (rendered per target)
│       └── upgrade-flow.md.j2    # Upgrade prompts (rendered per target)
└── hooks/
    ├── hooks.json.j2              # Claude PostToolUse hook config
    ├── codex-hooks.json.j2        # Codex PostToolUse hook config (plugin-bundled)
    └── validate-mthds.sh.j2       # .mthds file validator
skills/                        # STATIC ASSETS ONLY — canonical references/, copied into each target
└── mthds-design/references/   # Static skill-specific reference docs
bin/                           # Static executables, copied into each target
mthds/                         # Prod plugin (generated, checked in)
├── .claude-plugin/plugin.json # Generated from targets/prod.toml + plugin-base.json
├── skills/                    # Rendered with prod variables (registry install commands)
│   └── */references/          # Copies of skills/*/references/
├── hooks/                     # Rendered with prod variables
└── bin/                       # Copy of bin/
mthds-dev/                     # Dev plugin (generated, checked in)
├── .claude-plugin/plugin.json # Generated from targets/dev.toml + plugin-base.json
├── skills/                    # Rendered with dev variables (local install paths)
│   └── */references/          # Copies of skills/*/references/
├── hooks/                     # Rendered with dev variables
└── bin/                       # Copy of bin/
scripts/
├── gen_skill_docs.py          # Template renderer (multi-target)
└── check.py                   # Validation checks
```

## Build System

This plugin uses a **multi-target build system**. Templates in `templates/` are rendered with variables from TOML config files in `targets/`. Each target produces a separate plugin.

See `docs/build-targets.md` for full architecture details.

### Key commands

```bash
make build           # Build all targets (prod + dev + codex)
make check-shared    # Shared repo checks + freshness + lint/type checks
make check-claude    # Claude marketplace checks
make check-codex     # Codex packaging checks
make check           # Run all of the above
make test            # Run unit tests (the full suite: CI runs it, see Tests below)
make gen-skill-docs  # Build default target (prod); use TARGET=dev for others
```

### Tests

In this public repository an agent does not run the full test suite locally (`make test`, `make agent-test`). It runs `make agent-check` before every push and only the tests it is iterating on (`make tp TEST=<name>`), then pushes, opens the pull request as a draft and relies on the CI run on that draft, whose green `Unit tests` job is the validation; once CI is green on the last head it marks the pull request ready (`gh pr ready`) before landing. A release pull request is gated the same way: its green CI replaces a local full run. Details in `docs/development.md`.

### Editing workflow

1. Edit `.j2` files in `templates/` (never edit `skills/*.md` or `hooks/*` directly — they're generated)
2. Run `make build` to regenerate all targets
3. Run `make check` to validate

### Template variables

Variables are defined in `targets/defaults.toml` and can be overridden per-target in `targets/<name>.toml`. Key variables:

- `min_mthds_version` — minimum required mthds-agent version (source of truth: `defaults.toml`)
- `marketplace_name` — marketplace name for env-check paths
- `mthds_install_cmd` / `mthds_upgrade_cmd` — mthds-agent install/upgrade commands
- `pipelex_install_cmd` / `pipelex_upgrade_cmd` — pipelex install/upgrade commands
- `plxt_install_cmd` / `plxt_upgrade_cmd` — plxt install/upgrade commands

The dev target overrides install commands to use local container paths for CCC testing.

### Version management

- **Prod plugin version**: source of truth is `targets/prod.toml [plugin].version`. The `mthds/.claude-plugin/plugin.json` is generated by the build.
- **Dev plugin version**: source of truth is `targets/dev.toml [plugin].version`. The `mthds-dev/.claude-plugin/plugin.json` is generated by the build.
- **Marketplace version**: `.claude-plugin/marketplace.json metadata.version` — independent, bumped on any release.
- **min_mthds_version**: `targets/defaults.toml [vars].min_mthds_version` — shared across all targets, overridable per target.

## Local development with Claude Code

To dogfood local changes instead of the published GitHub plugin, point the `mthds-plugins` marketplace at this checkout. By default that marketplace is registered from `mthds-ai/mthds-plugins` (GitHub), so a session runs the *published* prod plugin, not your edits.

**One-time setup** — run inside Claude Code, replacing the path with the absolute path to this checkout (the directory containing this file). Removing a marketplace uninstalls its plugins, and re-adding does not auto-reinstall them, so the `install` step is required:

```
/plugin marketplace remove mthds-plugins
/plugin marketplace add /absolute/path/to/mthds-plugins
/plugin install mthds@mthds-plugins
/reload-plugins
```

The `mthds` plugin now resolves from `./mthds` (the prod output) in this repo, and every new session uses local automatically. To switch back to the published version: `/plugin marketplace remove mthds-plugins`, then `/plugin marketplace add mthds-ai/mthds-plugins`, then `/plugin install mthds@mthds-plugins`.

**Iteration loop** — after editing any `.j2` template or `targets/*.toml`:

1. `make build` — regenerate the `mthds/` output from templates (see Editing workflow above)
2. `/reload-plugins` (in Claude Code) — pick up the rebuilt skills and hooks without restarting

Notes:
- The marketplace serves the **prod** output (`mthds/`). The `mthds-dev/` output uses container install paths and is only consumed by the `internal-tools` Docker integration tests — don't install it on your host.
- The plugin and the `mthds-agent` CLI it shells out to are decoupled: the plugin calls whatever `mthds-agent` is on PATH. To test against a local CLI build, `npm install -g ../mthds-js` (or `npm link`).
- A session-only alternative that leaves your global config untouched: `claude --plugin-dir /absolute/path/to/mthds-plugins/mthds`. Same plugin name, so the local copy shadows the installed one for that session; iterate with `make build` + `/reload-plugins`.

## Iterating on a local pipelex runtime at the same time

When you are developing this plugin **and** a pipelex feature in parallel, point the `pipelex` runtime at your local worktree so the plugin exercises your in-progress runtime instead of the published PyPI release. This is the preferred setup for co-developing the plugin and pipelex.

Why this is the right lever: the plugin never imports pipelex — its skills and its PostToolUse hooks shell out to `mthds-agent`, which spawns `pipelex` / `pipelex-agent` **by bare name**, resolved through `PATH`. The only reliable way to redirect that lookup is to make the `pipelex` command itself resolve to your worktree. A repo-scoped `PATH` override is not usable here: Claude Code's `settings.json` `env` field does not expand `${PATH}` (a literal value would break `PATH` for the whole session), and direnv does not fire in Claude's non-interactive Bash tool.

Reinstall the `pipelex` uv tool as an **editable** pointer to your pipelex worktree (worktrees of `pipelex/` live alongside it as `_<name>/` — e.g. `../_recursive`):

```bash
uv tool install --force --editable /absolute/path/to/pipelex-worktree
```

This is editable, so edits in the worktree take effect immediately — no reinstall between iterations. It also re-points `pipelex-agent` and `pipelex-dev`, which is what `mthds-agent` and the Codex hook actually invoke. Note the trade-off: it is the *global* `pipelex` command, so every shell and every repo now runs the worktree until you revert.

Verify and revert:

```bash
pipelex --version                                              # sanity check
grep editable ~/.local/share/uv/tools/pipelex/uv-receipt.toml # confirms the source is your worktree, not PyPI
uv tool install --force pipelex                                # revert to the published PyPI release
```

## PostToolUse Hook

Both Claude Code and Codex run a `PostToolUse` hook against `.mthds` files after every edit. The validation pipeline is the same shape, and both hooks ship inside the plugin.

Both hooks share the same Stage 3 decision model: BLOCK on errors the bundle or the command must fix — the `method` and `input` domains from pipelex 0.90.0, `input` before (or missing / unknown — default to block for safety) — with the validation report as the agent-actionable reason; emit `hookSpecificOutput.additionalContext` on environment errors — the `account`, `operator` and `runtime` domains from pipelex 0.90.0, `config` and `runtime` before, and the client codes of the machine's set-up, `client.not_configured`, `client.tool_missing` and `client.tool_outdated`, which the core registry puts in `input` and both hooks read by code first — so the agent is informed without editing the file (environment issue, not a bundle issue).

**`--format` vs `--error-format` (non-obvious, easy to get wrong).** `mthds-agent validate` passes through to `pipelex-agent validate`, which has **two independent** output controls: `--format markdown|json` governs the **success** envelope on **stdout**, and `--error-format markdown|json` governs the **error** report on **stderr**. The trap: `--error-format` **inherits `--format`** when omitted, so `--format json` *alone* flips **both** streams to JSON. The Claude Stage 3 classifier reads the **structured JSON verdict** — `is_valid` (and `pending_signatures`) from the success envelope on stdout, and from the error report on stderr the problem document's `code` / `domain` / `detail` / `message` / `errors` from pipelex 0.90.0, or the older envelope's `error_domain` / `message` / `validation_errors` — so it pins **`--format json --error-format json`** explicitly (both streams JSON). It also pins **`--allow-signatures`**, which dry-runs each `PipeSignature` header against a mock and exits 0 on a valid bundle. A signature is never a validation error, so in either mode an in-progress bundle rides the success envelope with `is_valid: true` and its `pending_signatures`; the classifier reads that field, never the exit code, which strict mode sets to 1 on the pipelex runner for a bundle that is not yet runnable. This is one invocation, not two. (Canonical reference for the CLI's two-stream design: `pipelex/cli/agent_cli/CLAUDE.md` §"Output format".)

For a full audit of **every** `mthds-agent` call across the plugin (both hooks + all skills), its consumer (software vs LLM), how it exploits stdout/stderr, and whether each format choice is correct — plus the empirically-verified per-command default formats and the open findings to fix — see `docs/mthds-agent-output-audit.md` (working doc).

**Claude (`hooks/validate-mthds.sh`, generated from `templates/hooks/validate-mthds.sh.j2`):**
- Matches `Write|Edit`; receives `tool_input.file_path` directly
- Stages: `plxt lint` (blocks) → `plxt fmt` (warns) → `mthds-agent validate bundle … --allow-signatures --format json --error-format json` (blocks on method- and input-domain errors, emits additionalContext on account, operator and runtime ones, config and runtime before pipelex 0.90.0, and on `mthds-agent`'s own set-up refusals, such as `client.tool_missing` when `pipelex-agent` is missing, and a non-blocking `pending_signatures` nudge on a valid-but-not-runnable bundle)
- Bundled in the Claude plugin (`hooks/hooks.json`) and auto-loaded by Claude Code

**Codex (`mthds-agent codex hook`, in mthds-js):**
- Matches `^apply_patch$`; parses `tool_input.command` (patch envelope) for `*** Update File: / Add File: / Move to:` headers
- Stages: `plxt lint` (blocks) → `plxt fmt` (blocks) → `pipelex-agent validate bundle` (reads both shapes of error report the Claude hook reads; blocks on method- and input-domain errors, emits additionalContext on account, operator and runtime ones, config and runtime before pipelex 0.90.0, and on the three set-up client codes; reads a problem whose domain it does not know by its code's family, blocking when the family is unknown too). Pipelex's `validate bundle` path is offline-safe — no gateway or remote-config fetch — so Stage 3 runs cleanly inside the Codex sandbox.
- Bundled in the Codex plugin as `hooks/codex-hooks.json` (generated from `templates/hooks/codex-hooks.json.j2`) and declared via the `hooks` field in `.codex-plugin/plugin.json`. Codex discovers it directly when `[features] plugin_hooks = true` — set by `mthds-agent codex apply-config`. Requires Codex 0.130+.
- The hook command is just `mthds-agent codex hook`; validation logic lives in mthds-agent so it is versioned with the npm package, not the plugin.

`mthds-agent codex apply-config` configures `~/.codex/` for the Codex plugin (sandbox network + `[features] plugin_hooks`) and removes any obsolete `~/.codex/hooks.json` entry left by the retired `install-hook` command.

Both pass silently if the file is not `.mthds`. Both block if `plxt` is not installed.

See `docs/codex-vs-claude-hooks.md` for the full comparison and upstream history.

## Prerequisites

The `mthds-agent` CLI must be on PATH. Install via: `npm install -g mthds`

## Key Dependency

This plugin calls `mthds-agent` (from the `mthds-js` repo). Changes to the `mthds-agent` CLI interface can break the hook and skill docs.
