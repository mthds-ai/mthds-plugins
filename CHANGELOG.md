# Changelog

## [v0.18.2] - 2026-12-30

### Added

- **Tolerated failures and lists with gaps**: the MTHDS language reference teaches `X??`, which turns the failure of a pipe into an absence so that the run goes on, and `X?[]`, a list that keeps the place of each missing item with its reason, from MTHDS standards 13.0.0 and 14.0.0: when to write them, what each reader gets, and how a template guards an item. `mthds-fix` and the error handling reference repair `method.optional_marker_invalid` and a list with gaps under `method.optional_unhandled`.

### Changed

- **The Pipelex Studio is named in `mthds-runner-setup`**: the skill says that `pipelex login` opens the Pipelex Studio, where the user signs in and creates an API key, where it called it the Pipelex app; the address it gives, `app.pipelex.com`, is unchanged.
- **The README sends coding agents to the Pipelex Code plugin**: its first screen names the plugin a coding agent installs from `pipelex-plugins` the Pipelex Code plugin, where it called it the Pipelex plugin, a name that now belongs to the main plugin on the hosted Pipelex MCP.

### Fixed

- **The skills state which pipe a method starts at when it has a `METHODS.toml`**: `mthds-check`, `mthds-explain` and `mthds-fix` say that a folder whose manifest names no `main_pipe`, or one that gives no single pipe, settles no pipe to start at, whatever its bundles declare. `mthds-explain` reads the manifest of a method's folder and every bundle of its tree before it traces the flow, where it read the bundle's `main_pipe` alone, and `mthds-pkg` says that the manifest's own `main_pipe` must be listed in its exports, which `mthds-agent package validate` checks from `mthds-agent` 0.51.0 on.
- **Absence documents are read by their current key**: `mthds-run` recognises an absent output by `_absent`, the key MTHDS standard 13.0.0 gives it, as well as by the older `absent`, and reports a failure the method tolerated and each missing item of a list with its reason.

## [v0.18.1] - 2026-12-04

### Added

- **Audio in and out of a method**: the MTHDS language reference teaches the standard's two audio operators, `PipeTranscribe`, which turns one `Audio` into a `Transcript` or a plain `Text` with its `language`, `vocabulary` and `speakers` fields, and `PipeSpeechGen`, which speaks a `text` template into an `Audio` with its `voice`, `speed`, `output_format` and `output_filename` fields, along with the natives `Audio`, `Transcript` and `TranscriptSegment` and the `transcription` and `speech_gen` model categories of `mthds-agent models --type`, which need an `mthds-agent` that knows them. It says that both pipes always name their model, that no prompt or template reads an `Audio`, so a recording is transcribed first, that a list is mapped with a `PipeBatch`, and which model capabilities are refused before any inference is paid for. The native content types reference gives the natives' fields, `mthds-design` and `mthds-edit` say how a method takes a recording and speaks a result, `mthds-inputs` maps a user's recording, from `.mp3`, `.wav`, `.m4a`, `.ogg`, `.flac` and the other common audio formats, to a `native.Audio` input and keeps a URL given for an `Audio` or `Image` input in that input's concept rather than reading it as a web page, and `mthds-explain`, `mthds-run` and the stepwise reference list both pipes among the operators.

### Changed

- **`min_mthds_version` raised from 0.30.0 to 0.39.0**: `mthds-agent` 0.39.0 is the first release whose `models --type` accepts the `transcription` and `speech_gen` categories the audio guidance sends the agent to. A consumer on an older `mthds-agent` fails the environment check with an upgrade prompt.
- **The tests run once per pull request, in CI**: the `Validate skills` job of `checks.yml` runs `make check` only, where it also ran `make test`, the same suite the `Unit tests` job of `tests.yml` runs with `make gha-tests`, which now reports every failing test instead of stopping at the first (`--exitfirst` is gone). The release skill no longer runs `make agent-test` on the laptop: the release pull request's green CI is its test gate, and the repository's agent instructions and `docs/development.md` say that in this public repository an agent runs `make agent-check` and focused tests locally and leaves the full suite to the CI on its draft pull request. No published plugin content changes.
- **The build refuses a template variable no target defines**: `scripts/gen_skill_docs.py` renders with Jinja's strict undefined, so a `{{ … }}` that names no variable of `targets/defaults.toml` or the target fails the build with `undefined variable`, where it rendered as an empty string. An example that shows Jinja syntax to the reader wraps it in `{% raw %}`, as `docs/build-targets.md` now says. No published plugin content changes.
- **The development Python is pinned in `.python-version`**: the tooling's environment, the `make` targets and both CI workflows run on the Python that `.python-version` names, 3.13, where the Makefile let uv build `.venv` on the newest interpreter on the machine and the unit-test workflow installed 3.12, below the tooling's own `requires-python`; `PYTHON_VERSION=<version> make install` builds the environment on another version. No published plugin content changes.

### Fixed

- **Run outputs are in a results folder**: `mthds-run`, `mthds-explain` and the agent guide say that a run on this machine writes its output file (`live_run.json` or `dry_run.json`) and its graph files into a new numbered folder of its own, `results/<pipe_code>_output_<NN>/`, as pipelex 0.87.0 and later do, rather than next to the bundle, say where that `results/` directory sits for each kind of run, and send the agent to the run's `output_file` and `graph_files` for the exact paths.
- **The validation flowchart is opened where `validate` reports it**: `mthds-design`, `mthds-check`, `mthds-fix`, `mthds-explain`, the agent guide and the stepwise reference send the agent to the `dry_run.html` path that `validate bundle --graph` reports under `## Graph files`, `graph_files` in JSON, where they said it lay next to the bundle, since depending on the pipelex version it lies next to the bundle or in a new numbered folder under the `results/` directory a run of the same target writes to, kept out of the method's tree. The agent guide no longer says the path appears in the stderr logs.
- **A method's folder is read by the MTHDS entry rule**: `mthds-run`, `mthds-inputs`, the agent guide and the error handling reference no longer say that a folder target auto-detects `bundle.mthds`; they say that pipelex reads the folder as its method tree, that `run bundle` and `inputs bundle` start at the pipe `--pipe` names, else at the `main_pipe` of the method's `METHODS.toml` or, with no manifest, at the one `main_pipe` its bundles declare, refusing a folder that settles no single pipe with `request.pipe_unspecified` (`MethodEntryError`) and one holding no bundle with `method.invalid`, and that `validate bundle` judges every bundle of the folder and needs no pipe to start at; they say that `run bundle` reads a folder this way from pipelex 0.87.0, the other commands from 0.89.0, and that the codes are those of 0.90.0. `mthds-run` takes its input schema from the folder it runs rather than from `bundle.mthds`, so the inputs it checks are those of the pipe the run starts at.
- **The skills validate the method's folder**: `mthds-design`, `mthds-check`, `mthds-fix`, `mthds-edit`, `mthds-explain`, the agent guide, the error handling reference and the language reference hand `validate bundle` the method's folder, which pipelex 0.89.0 and later judge whole, dry-running the pipes of every bundle of its tree, where they named one bundle file with `-L`, which loads the folder but dry-runs only that file's pipes, so a pipe of another file went unjudged unless that file called it; they keep the file form where one file is meant and for an older pipelex, saying what it leaves out. `mthds-design` keeps `main_pipe` in `bundle.mthds` alone, since a folder whose files declare several draws no flowchart and runs only with `--pipe`, and with the agent guide it says that a folder inside a project with its own `METHODS.toml` is validated and run as part of that project's tree, invisible to it when the project ignores the folder, and what to do then.
- **`mthds-check`, `mthds-fix` and the error handling reference read the Markdown verdict**: the two skills read what `validate bundle` prints by default, `# Validation passed` with its runnability verdict and pending signatures, or the Markdown error report on stderr, where they told the agent to parse a JSON `success` or `error_type` field the command does not print. `mthds-fix` and the error handling reference match each validation error on the code pipelex 0.90.0 and later print, such as `method.input_undeclared`, with beside it the type an older pipelex titles the error by, and a cycle on `method.cycle`, where they keyed on an `error_type` named `circular_dependency_error` that no release reports. The error handling reference says that `mthds-agent` prints its error report in Markdown by default, and in JSON only with `--error-format json` or `--format json` or for the commands answering in JSON, where it said every error was JSON.
- **Error domains and failed runs follow pipelex 0.90.0**: the error handling reference and `mthds-design` name the five domains of pipelex 0.90.0, `input`, `method`, `account`, `operator` and `runtime`, read off the report's `- Code:` line, with the older `input`, `config` and `runtime` mapped onto them, and the reference reads a failed run's pipe and path off the Markdown report's `- Location:` line, `location.pipe` and `location.path` in JSON, keeping `pipe_code` and `pipe_stack` for an older pipelex, where it sent the agent to an error JSON it does not get by default; it drops `BuildPipeError`, gone with the pipe builder. The reference, `mthds-run` and `mthds-runner-setup` read a refused hosted key off the code pipelex 0.90.0 reports, `auth.missing_credential` or `auth.invalid_credential`, and its **Next step** line, and tell a key refused what a request does, `auth.forbidden`, from a bad key, keeping `http_status` and the hint for an older pipelex. The save hook reads the problem document pipelex 0.90.0 writes on a failure as well as the older envelope, so a failure in the `account`, `operator` or `runtime` domain informs the agent without blocking the edit, where it blocked as an unreadable report, as does `mthds-agent`'s own refusal of the machine's set-up, `client.not_configured`, `client.tool_missing` or `client.tool_outdated`, read by its code although the core registry puts it in `input`, and the block reason lists each fault's code, sentence and location.

## [v0.18.0] - 2026-10-16

### Added

- **Runs on the hosted Pipelex API in `mthds-run`**: the skill and the agent guide describe where a pipelex run executes, on this machine or on the hosted Pipelex API, chosen by the `[run] execution` setting or by `--hosted` and `--local` on a run (never `--runner`, which `mthds-agent` consumes), and run a published method by its address, with its input schema from `mthds-agent inputs method`, or a saved one by its catalog id (`mt_…`), on the hosted API only and with no dry run. They say what a hosted run sends and leaves out, that it writes no output file or graph and reports its `pipeline_run_id`, and that a dry run on a machine set to hosted needs `--local`; `mthds-design`, `mthds-edit`, `mthds-inputs` and `mthds-explain` say so where they suggest one.

### Changed

- **`mthds-runner-setup` offers your own provider keys or the hosted Pipelex API (Breaking)**: the skill sets up the pipelex runner either with your own provider keys, for runs on this machine, recommending one OpenAI key, which runs the default language and image models, or with a Pipelex API key, for runs on the hosted Pipelex API, which the user gets with `pipelex login` and which needs pipelex 0.79.0 or later; it no longer offers the API runner, which cannot run a bundle. Either setup checks for what would override it in the project: a `.pipelex/pipelex.toml` setting the other execution and, for the hosted setup, a `.env` setting another `PIPELEX_API_KEY`, which the user fixes without the key entering the conversation. Before the login, the hosted setup checks that no `PIPELEX_BASE_URL`, in the shell or in a `.env`, would send the key and every hosted run to an origin other than `https://api.pipelex.com`, and both setups find the global configuration in the directory `PIPELEX_HOME` names when it is set. The own-keys setup skips `init` only when `pipelex-agent doctor` shows runs executing on this machine with the backends the user chose, and the Pipelex Gateway path is gone, with its terms question, its `pipelex_gateway` backend and `mthds-agent accept-gateway-terms`, since pipelex 0.73.0 removed the gateway. `mthds-run` and the error handling reference send a live run that fails on a missing provider key or Pipelex API key to the setup, in place of the `InferenceSetupRequiredError` pipelex no longer raises, and the skills assume pipelex 0.73.0 or later.
- **`function_name` is an import path (Breaking)**: the MTHDS language reference teaches a `PipeFunc`'s `function_name` as MTHDS standard 7.0.0 defines it, the Python import path of the function from the root of the method's tree, split at its last dot into a module of the tree and the function's name, where it taught a key of the runtime's function registry, so a method names its function as `funcs.text_utils.capitalize` and keeps that module in its folder, and a bare name is refused. The reference also teaches `requirements.txt` at the root of the tree as the declaration of the third-party packages the method's Python imports, and tells an agent that a pipelex reporting a function as `not found in registry` predates import paths and needs upgrading, to pipelex 0.87.0 or later, the first release that resolves them.

### Fixed

- **The model reference example names an alias every deck carries**: the MTHDS language reference's example of a name that exists under another sigil is now `@best-gpt` (`best-gpt` exists as `@best-gpt`), an alias of the shipped deck and the hosted one, where it was `@best-claude`, which neither carries any longer.
- **Run output and piping**: `mthds-run` and the agent guide say that `mthds-agent run` prints Markdown by default, with `--format json` for JSON, and their piping examples pass `--with-memory --format json` on each upstream step, since a downstream method reads its stdin as JSON. A pipe is run by its code with `mthds-agent run pipe`, which `run bundle` refuses.
- **The API runner, the error reference and the README**: `mthds-run` stops on the API runner, which cannot run a bundle, and the agent guide says so. The error handling reference adds a hosted run's refused Pipelex API key, a 401 or a 403, and `FormerReleaseConfigError`, recovered with `pipelex-agent migrate`, and lists the unknown-model refusal among the validation errors as `unknown_model`, which editing the bundle fixes. The guide says that `mthds-agent runner setup pipelex` installs pipelex with `uv tool` and configures nothing, and the README no longer says that methods run on a `pipelex-api` server you host.

## [v0.17.1] - 2026-10-06

### Added

- **Plain input names and the binding step**: the MTHDS language reference teaches that a pipe's input names, and a PipeBatch's `input_list_name`, are plain `snake_case` names, each naming one whole value, so a dotted key such as `"invoice.total" = "Number"` is refused as `invalid_input_name`, and that a PipeSequence hands a pipe one field of a value, or a value under another name, with a binding step, `{ from = "invoice.total", result = "total_amount" }`, whose concept its path derives. It teaches the binding's absence rule, under which a binding over a field that is not `required` may be absent and the step reading it accepts an absent value or the author handles the absence, the dotted `batch_over` as a binding followed by a batch, that only a sequence's steps bind, and the reserved `_bound_` prefix; `mthds-design`, `mthds-edit`, `mthds-explain`, `mthds-fix` and the error handling reference carry the binding step and its errors where they show sequence syntax or fixes. Binding steps need `pipelex` 0.75.0 or later, the first release that carries them, and the reference says so.

### Fixed

- **`mthds-explain` on a PipeBatch, and the `@?` shorthand**: `mthds-explain` reads a PipeBatch by its `input_list_name`, `input_item_name` and `branch_pipe_code`, rather than by the `batch_over` and `batch_as` a PipeBatch does not have, and the language reference says that a `@?variable` conditional block stands on its own line, which validation requires.

## [v0.17.0] - 2026-10-04

### Changed

- **`min_mthds_version` raised from 0.29.0 to 0.30.0**: `mthds-agent` 0.30.0 projects the inputs template from the runner's `/v1/pipe-io` answer on the API runner and honours `--explicit` there, which the skills now pass, and it calls none of the `/v1/build/*` routes. On the API runner it needs a runner serving `/v1/pipe-io` (`pipelex-api` v0.33.0 or later). A consumer on an older `mthds-agent` fails the environment check with an upgrade prompt.

### Fixed

- **The inputs template's shape**: `mthds-inputs`, `mthds-run`, `mthds-edit` and `mthds-design` now run `mthds-agent inputs bundle` with `--explicit`, so the template they fill in keeps each input's `{concept, content}` envelope, as their documentation always showed, instead of the bare values the command prints by default. The documented template shows its mock URLs under `https://mock.invalid/`, which `mthds-run`'s readiness check also counts as placeholders.

### Removed

- **The `mthds-sandbox` plugin (Breaking)**: the build-assistant target for locked-down hosted sandboxes is gone from the Claude marketplace, along with the `env_check`, `can_run_methods` and `remote_storage_inputs` build switches and the per-target skill overlays only it used. Its `mthds-inputs` skill was the last caller of `mthds-agent inputs upload`; the hosted build sandbox runs the Pipelex plugin from `Pipelex/pipelex-plugins` instead. The removal does not touch the `mthds`, `mthds-dev` and `mthds-codex` plugins.

## [v0.16.0] - 2026-10-04

### Added

- **The `judgment` model category**: the language reference's model section lists `mthds-agent models --type judgment` with the other categories and names `PipeJudge` among the pipes whose `model` field selects a model. Because no default judgment model is served, it and `mthds-design` tell an agent that a `PipeJudge` always names its `model`. The reference also says that `check-model` checks a reference against the `--type` of the pipe's category alone.

### Changed

- **`mthds-design` replaces `mthds-build` (Breaking)**: the method design skill is renamed `mthds-design` and designs contract-first. It captures the method's inputs, output and meaning, writes the bundle's TOML itself — in one pass for a shallow, fully understood graph, or stepwise through `PipeSignature` headers refined one validated file at a time — and trusts only `mthds-agent validate bundle`, until strict validation says the method is runnable. It no longer converts JSON specs with `mthds-agent concept` and `mthds-agent pipe`, so on the API runner it no longer calls the `/v1/build/concept` and `/v1/build/pipe-spec` routes; type `/mthds-design` where you typed `/mthds-build`.
- **`min_mthds_version` raised from 0.22.1 to 0.29.0**: `mthds-agent` 0.29.0 is the first release that accepts `--type judgment`, and it validates a method split across several files on the API runner as the pipelex runner does, which `mthds-design`'s stepwise mode and the validation hook rely on. A consumer on an older `mthds-agent` fails the environment check with an upgrade prompt. On the default local runner, `--type judgment` also needs a `pipelex` release whose `pipelex-agent` knows the category.
- **One MTHDS language reference**: `shared/mthds-reference.md` is rewritten as the single syntax source every skill reads, covering field types, presence markers, every pipe type's fields, `PipeSignature` headers, cross-domain references and model references. The model guidance `mthds-build` and `mthds-edit` each kept in a `model-references.md` is now its model section, which looks a reference up with `mthds-agent models` on both runners and `mthds-agent check-model` on the pipelex runner.
- **`mthds-inputs`' PDF recipes are rewritten from scratch**: the canvas, multi-page and table recipes are new scripts with new sample documents, and each keeps everything it prints, its labels and the way it writes figures included, along with a `PAGE_SIZE` switch for A4, in one marked content block, so a document in another language is an edit of that block alone; each refuses to run while its output path is still a placeholder, and writes its file atomically and identically on every run. The table recipe takes any grid of text, such as a price list or a schedule, checks its column widths against the page's text frame, refuses a row with the wrong number of values and repeats its header row on every page, and the canvas recipe stops rather than draw text past the edge of the page; the multi-page and table recipes no longer write to the same file name.

### Fixed

- **Wrong statements in the MTHDS language reference and the agent guide**: a bare-string structure field is a required text field, not an optional one; a domain-qualified pipe reference such as `finance.extract_text` is valid, not a validation failure; validation without `--allow-signatures` passes a bundle that still holds signatures and marks it not runnable, rather than rejecting it; a field with `choices` omits `type` and holds one of the listed strings, so the example that gave such a field `type = "number"` is gone; the agent guide shows the not-yet-runnable verdict above the `## Pending signatures (N)` heading, the order pipelex prints them in; and the `check-model` example no longer puts a `$` preset in double quotes, which the shell expanded to nothing. The reference also documents the `datetime` and `time` field types and list defaults, which the standard allows, and the four banner aspect ratios `landscape_4_1`, `landscape_8_1`, `portrait_1_4` and `portrait_1_8`.
- **Retired files kept shipping in the built plugins**: the build now removes a skill directory or a `references/` copy that nothing produces any more, and `make check` reports a missing, stale or orphaned `references/` copy, and a skill directory nothing renders, even one left without its `SKILL.md`.

### Removed

- **`mthds-recursive` (Breaking)**: its stepwise refinement is now `mthds-design`'s stepwise mode, which the skill chooses by itself for a deep or uncertain graph, or when asked for a scaffold or staged work.
- **Public test file URLs as a fallback**: the public test PDF's URL now answers with an HTML page instead of a PDF, which a method would have received as its document, so the skill no longer offers a public URL for any format, and a PDF input is generated with the recipes instead.

## [v0.15.2] - 2026-09-24

### Changed

- **README, marketplace and plugin descriptions**: the README's first screen, the Claude marketplace and `mthds` plugin descriptions, and the Codex plugin's short and long descriptions now say that the MTHDS plugin builds and runs methods on software you run yourself — the Pipelex runtime on your machine or your own `pipelex-api` server — and point to the Pipelex plugin from the `Pipelex/pipelex-plugins` marketplace as the easier, hosted route. The manual install and Codex configuration move to `docs/install.md`, and the README's validation section now says which hook failures stop the agent and which only inform it, with the table per agent in `docs/codex-vs-claude-hooks.md`.
- **`ruff` pinned to exactly `0.16.4`**: the development dependency moves from a `>=0.6.8` floor to the version the Ruff VS Code extension bundles, so the editor and the CLI run the same binary and a pre-0.16 editor binary no longer reports phantom `invalid-syntax` diagnostics on `pyproject.toml`. No published plugin content changes.

## [v0.15.1] - 2026-08-18

### Added

- **`native.Time` concept guidance across every target and template.** `native.Time` has been part of the MTHDS pinned native set since it was added to the standard, but every agent-facing list here still stopped at `Date` — an agent reading these skills had no way to know `Time` exists, so it would invent a custom concept or misuse `Date`. The native-concept enumerations and cheat sheets, a `TimeContent` reference entry (its `time` attribute as an ISO 8601 time of day with optional UTC offset, plus its access rules), the input JSON shapes, and the synthetic-data generation instructions now all carry it — in the templates and in the `mthds`, `mthds-dev`, `mthds-codex`, and `mthds-sandbox` outputs. These lists are hand-maintained prose; a machine-readable `native_concepts.json` is what will eventually make this class of staleness visible.

### Changed

- **Bump `min_mthds_version` from 0.12.1 to 0.22.1, canonically for every target.** `mthds-agent` 0.22.1 floors `pipelex` at `>=0.46.4`, comfortably above the 0.44.0 release that completes the whole-stuff → native-field conversion matrix this version's `PipeCompose` construct guidance teaches — including `Time`, the native concept this same release documents. Flooring here keeps the two in lockstep: the new `from` guidance can never be handed to a runtime that does not implement it. The sandbox-only `0.17.0` override in `targets/sandbox.toml` is dropped — it existed to raise the sandbox floor for `mthds-agent inputs upload`, which the new shared default already clears, and keeping it would have made sandbox require a *lower* version than every other target. Consumers on an older `mthds-agent` fail the env-check with a clean upgrade prompt.
- **`PipeCompose` construct documentation.** The MTHDS language reference now documents that the construct `from` attribute can reference a whole input variable, not just a dotted path: copying a whole native stuff into a native-typed field converts to the native value automatically — `Text` → `text`, `Number` → `number` or `integer`, `YesNo` → `boolean`, `Date` → `date`, `Time` → `time`, and lists of them into a `list` of the same — for required and optional fields alike. The one guard is also documented: a `Date` carrying a time of day does not collapse into a bare `date` field, because that would drop the time and its UTC offset — with both of its escapes spelled out in syntax an agent can write, a `native.Date`-typed field to keep the whole value or a dotted path to take one part. Matches the conversion matrix as completed in pipelex v0.44.0.

- **Native concepts are documented as `concept_ref` targets.** The reference's concept-reference example only ever showed a user-domain ref (`myapp.Customer`), so a field holding a whole native value — the one construct target that survives a `Date` with a time of day — had no documented spelling. `concept_ref = "native.Date"` is now shown alongside it, with the reason to reach for it: a `native.Date` field keeps the date, the time and the UTC offset together where a bare `date` field holds only the calendar day.

### Fixed

- **The reference's Field types list was missing `datetime` and `time`.** `ConceptStructureBlueprintFieldType` has defined both for as long as `Date` and `Time` have been native concepts, but the agent-facing list stopped at `date` — so an agent had no way to declare a time-of-day field, and the `Time` → `time` construct conversion documented above pointed at a field type the same document said did not exist.

## [v0.15.0] - 2026-07-08

### Added

- **Remote-only inputs in the sandbox target (`remote_storage_inputs`).** New template var (default `false`; `true` only in `targets/sandbox.toml`) that switches the `mthds-inputs` skill to reference every input file in `inputs.json` by a **remote URI** — a `pipelex-storage://` URI via `mthds-agent inputs upload <file>`, or an `https://` URL — never a local path. Built for the hosted build sandbox, whose filesystem is ephemeral and whose runner is a different machine that can't see sandbox-local files and rejects local-path inputs. Every other target (`prod`/`dev`/`codex`) renders byte-identically.

### Changed

- **Bump `min_mthds_version` to `0.17.0` for the `sandbox` target only.** The sandbox `mthds-inputs` skill now calls `mthds-agent inputs upload`, added in mthds-js `0.17.0`. The floor is overridden in `targets/sandbox.toml` alone (a per-target `[vars]` override); `prod`/`dev`/`codex` keep `0.12.1` because they don't use the new subcommand.

### Documentation

- **Update MTHDS language guidance for pipelex `v0.38.0`.** Skill references now teach typeless contract-only signatures, `PipeParallel`'s always-combined declared `output`, first-class optional presence markers, and completed-run `main_stuff` semantics without the removed `combined_output` fallback.
- **Add `YesNo` and `Date` to native concept guidance.** Agent-facing references now list the new native concepts, their content fields, and the input JSON shapes agents should prepare.

## [v0.14.1] - 2026-06-22

### Changed

- **Bump `min_mthds_version` from 0.12.0 to 0.12.1.** `mthds-agent` 0.12.1 floors pipelex at `>=0.35.1`, which fixes the `PipeImgGen` prompt model that this release's skill/doc cleanup reflects. Pinning the floor here keeps the skills' corrected `PipeImgGen` guidance in lockstep with a pipelex that actually implements it — a consumer on an older `mthds-agent` / pipelex would otherwise be taught the new input model while running a runtime that still expects the old one. Consumers on an older `mthds-agent` fail the env-check with a clean upgrade prompt.

### Documentation

- **Dropped the `ImgGenPrompt` native concept from the skills and taught the correct `PipeImgGen` input model.** `PipeImgGen` takes a plain text prompt as its input, not a dedicated `ImgGenPrompt` native concept; the skills and `mthds-agent-guide` now describe the actual input model.
- **Updated aspect-ratio documentation for `PipeImgGen`** and related references.
- **Removed the dead `img_gen_input_not_text_compatible` error-hint row** and the dead img-gen enum (PR #32).

## [v0.14.0] - 2026-06-19

### Changed

- **Bump `min_mthds_version` from 0.10.0 to 0.12.0.** The v0.14.0 Stage 3 hook pins `mthds-agent validate bundle … --allow-signatures --format json --error-format json`, and `--error-format` is an `mthds-agent` 0.12.0 surface (`--allow-signatures` is 0.11.0). Flooring at 0.12.0 keeps this release's reciprocal floor in lockstep with mthds-js 0.12.0, which reciprocally enforces plugin `>=0.14.0` (`MIN_PLUGIN_VERSION`) — so a partial upgrade in either direction is caught by the env-check with a clean upgrade prompt instead of a hook that silently loses leniency or blocks on an unknown option.
- **Claude PostToolUse validate hook now reads the structured JSON verdict instead of parsing markdown.** `validate-mthds.sh` Stage 3 previously consumed pipelex's markdown error envelope textually; it now pins `mthds-agent validate bundle … --allow-signatures --format json --error-format json` (both streams JSON) and classifies from machine-readable fields: `is_valid` / `pending_signatures` from the success envelope on stdout, and `error_domain` / `message` / `validation_errors` from the error envelope on stderr. The decision model is unchanged — BLOCK on input-domain (or missing/unknown, default-to-block) errors with the validation report as the agent-actionable reason, emit `hookSpecificOutput.additionalContext` on config/runtime-domain errors so the agent is informed without editing the file — but the verdict is now read structurally rather than scraped from prose, removing the markdown-format coupling that had repeatedly broken Stage 3 when pipelex changed its envelope wording.

### Added

- **`--allow-signatures` lenient validation: in-progress bundles that still reach `PipeSignature` headers validate without failing.** Both the Claude hook and the Codex hook now pass `--allow-signatures`, so a bundle whose graph still terminates at a `PipeSignature` (a not-yet-implemented sub-method) rides the success envelope — carrying `pending_signatures` — instead of being blocked as broken. When a saved bundle is valid-but-not-yet-runnable, the Claude hook surfaces a **non-blocking** `pending_signatures` nudge (the named signatures still need implementations) rather than a block. This unblocks recursive/top-down authoring, where higher-level methods are written and validated before their leaf sub-methods exist.
- **`check-min-versions` skill.** A read-only report of the versions currently configured in the plugin repo — the canonical `min_mthds_version` plus any per-target overrides and the plugin/marketplace versions. Never edits files; complements the existing `bump-mthds-version` skill.

### Fixed

- **Validate hook now blocks on exit 0 without a structured success envelope.** A `mthds-agent validate` call that exited 0 but emitted no parseable success envelope (e.g. a wrapper that printed nothing) previously slipped through Stage 3 as a pass. The hook now treats a missing/unparseable success envelope on a zero exit as a block, closing a silent-pass path (greptile P1). Also addresses the PR #30 review findings from greptile/cubic.

### Documentation

- **mthds-recursive skill and `mthds-agent-guide` updated for the PipeSignature / pending-signatures flow,** with the `recursive-cheat-sheet.md` reference extended to cover signature-terminated drafts.
- **New `docs/mthds-agent-output-audit.md`** — a full audit of every `mthds-agent` call across the plugin (both hooks + all skills): its consumer (software vs LLM), how it uses stdout/stderr, and whether each `--format` / `--error-format` choice is correct. `docs/codex-vs-claude-hooks.md` updated to match the structured-JSON Stage 3.

## [v0.13.0] - 2026-06-12

### Added

- **`mthds-sandbox` build-only plugin target.** A fourth build target alongside prod, dev, and codex, listed in the marketplace as `mthds-sandbox`. It ships the build-assistant skill subset only (`mthds-build`, `mthds-edit`, `mthds-check`, `mthds-fix`, `mthds-explain`, `mthds-inputs`, `mthds-recursive`) for pre-provisioned, locked-down environments: `env_check = false` (the agent never runs env/doctor/upgrade commands) and `can_run_methods = false` (execution is the platform's job, never the agent's). Omits the run / runner-setup / install / upgrade / publish / share / pkg skills — and with them the only `AskUserQuestion` and `doctor` usages.
- **Per-target SKILL overlay system and a sandbox workspace check** in the build pipeline, letting a target adjust individual skill instructions without forking the shared templates.

### Changed

- **Sandbox skills no longer auto-emit a method summary** on build or validate, and the no-summary rule was extended to `mthds-edit` and `mthds-fix` — the locked-down build assistant edits `.mthds` files without narrating method internals.
- **Env-check artifacts are dropped from `env_check = false` targets,** so the sandbox build omits the env-check binary and preamble it would never run.
- **`mthds-install` drops its Step 5,** and the skill now offers to register MTHDS in user memory after install.
- **Skill `mthds-agent-guide` synced with the current agent-CLI flags** (`--base-url`, `models --type`).
- **Bump `min_mthds_version` to 0.10.0.**

## [v0.12.0] - 2026-05-26

### Changed

- **Env-check preamble rule split: `UP_TO_DATE` and "no output" are now distinct outcomes.** The previous rule read "No output or `UP_TO_DATE` → Proceed to Step 1", which silently swallowed a broken `mthds-agent` (where the wrapper would print nothing) as if it were a clean run. Paired with mthds-js 0.9.0's new explicit `UP_TO_DATE mthds-agent=X plxt=X plugin=X` line, the preamble now treats `UP_TO_DATE ...` as the only success signal and "no output" as a WARN — the env-check could not be confirmed, proceed cautiously. Two "explicit-quiet" variants of the same prefix are also accepted as clean: `UP_TO_DATE update-check=disabled` (user turned the check off via config) and `UP_TO_DATE update-check=snoozed` (user has an active snooze on the current version key). The split is at the template level (`templates/skills/shared/preamble.md.j2`); all generated SKILL.md files inherit the new wording on rebuild. Closes a class of "agent looked fine but env-check was silently broken" issues that previously surfaced only when something else later failed.
- **`bin/mthds-env-check` reordering: Codex config check runs before `update-check`.** The wrapper previously called `mthds-agent update-check` first, captured its output, then ran the Codex `apply-config --check` (when `--codex` was set) and conditionally suppressed update-check's stdout. That ordering had a hidden bug: update-check's `just-upgraded-from` marker is a one-shot, consumed destructively on first read — so a Codex-broken run would consume the marker, suppress the `JUST_UPGRADED` line that should announce the upgrade, and lose it forever. The wrapper now runs the Codex check first; when it fails, it emits `CODEX_CONFIG_NEEDS_SETUP` (plus up to 20 lines of `#`-prefixed stderr diagnostic, up from `head -n 1` which only captured the opening `{` of mthds-agent's pretty-printed JSON envelope) and exits before calling update-check. The marker stays intact and fires on the next run after the user fixes Codex and restarts. Without `--codex` (Claude Code path) the wrapper behavior is unchanged.
- **Bump `min_mthds_version` from 0.8.1 to 0.9.0.** mthds-js 0.9.0 emits the explicit `UP_TO_DATE` line that the new preamble rule depends on, adds the remote upstream probes that close the "silent when both stale" gap (npm + marketplace.json fetched in parallel, 24h-cached for complete responses, 1h-cached for partial responses to avoid locking nulls, fail-silent on offline), and adds the `UP_TO_DATE update-check=snoozed` sentinel the new preamble recognizes so snoozed users no longer trip the no-output WARN rule. Consumers on an older `mthds-agent` get no `UP_TO_DATE` line and would trip the new "no output" WARN branch on every run — the env-check therefore fails its agent floor check with a clean upgrade prompt instead, routing them through the standard upgrade flow before they hit the WARN.

## [v0.11.3] - 2026-05-26

### Fixed

- **PostToolUse validate hook no longer silently passes broken `.mthds` files (Claude side).** Pipelex 0.29 flipped the agent CLI's error output to markdown-by-default; the hook's Stage 3 was parsing stderr as JSON, the parse failed, and the script took its "warn and pass" branch — meaning structurally broken bundles saved through Claude Code stopped being blocked. Rewrote Stage 3 to consume pipelex's markdown error envelope directly: BLOCKs on input-domain errors with the trimmed markdown as the agent-actionable reason, and uses Claude Code's `hookSpecificOutput.additionalContext` to surface config/runtime errors to the agent without blocking (config/runtime are environment issues, not bundle issues — the agent shouldn't edit the file). Empty or absent `error_domain` defaults to BLOCK for safety. The hook strips pipelex's `## Error source` stack-trace section defensively; on the supported floor (pipelex 0.30.2+ via the mthds-js bump below) the section is already gone, so the strip is a no-op kept only to protect against custom pipelex builds.
- **Codex PostToolUse hook now blocks broken `.mthds` files too (parity with Claude).** The Codex hook (`mthds-agent codex hook`, in mthds-js) previously stopped after `plxt lint` + `plxt fmt`; semantic validation was disabled because earlier pipelex builds eagerly fetched remote config on startup, which the Codex sandbox blocks. Pipelex's `validate bundle` path is offline-safe (no gateway / remote-config fetch), so mthds-js 0.8.1 re-enables Stage 3 with the same markdown-first decision tree as the Claude hook. The plugin pulls this through transparently via the floor bump below; no plugin-side hook config changes were needed because the Codex hook's logic ships in the npm package, not in the plugin.

### Changed

- **Bump `min_mthds_version` from 0.7.0 to 0.8.1.** mthds-js 0.8.1 floors pipelex / pipelex-agent at `>=0.30.2` and ships the Codex Stage 3 enablement noted above. The transitive chain: 0.30.0 routes pipelex logs to stderr so JSON consumers no longer get polluted stdout; 0.30.1 silences every Python logger on `pipelex-agent`'s stderr regardless of user TOML (a user setting `package_log_levels.pipelex = "DEBUG"` can no longer corrupt the stderr envelope); 0.30.2 drops the `## Error source` stack-trace section from the markdown error envelope (internal frames are noise for an LLM trying to fix a `.mthds`). mthds-js 0.8.0 separately fixed five PipelexRunner `JSON.parse` paths broken by the pipelex 0.29.0 markdown-by-default contract change. Consumers on older `mthds-agent` fail the env-check with a clean upgrade prompt.
- **Skill doc `mthds-agent-guide.md` updated for pipelex 0.29 changes.** The `--graph` flag for `validate bundle` documents the renamed `--graph-format <format>` option (was `--format <format>`), and the surrounding `graph_files` claim is now markdown-first: the generated graph path appears in stderr logs, and is only in the JSON envelope when `--format json` is set.

## [v0.11.2] - 2026-05-21

### Documentation

- **Document the `mthds-recursive` skill.** The skill shipped in v0.11.0 but was not listed in the README skill table or mentioned in the changelog, so users had no way to discover it through normal documentation. Added a row to the README skill inventory and documented the skill below under v0.11.0 (where it actually shipped). The skill itself is unchanged.

## [v0.11.1] - 2026-05-17

### Changed

- **The `CODEX_CONFIG_NEEDS_SETUP` env-check signal now drives an offer-then-run flow instead of a passive warning.** When a skill's Step 0 env-check finds `~/.codex/` not set up for the plugin, the preamble previews the fix with `mthds-agent codex apply-config --dry-run`, asks the user, and runs `apply-config` — falling back to handing over the command if the Codex sandbox blocks the write to `~/.codex/config.toml`. It relays any `warnings` (read-only sandbox, hooks disabled) that `apply-config` deliberately will not auto-fix, and is explicit that the bundled hook only loads after a Codex restart — so the current session relies on the skills' own explicit `plxt lint` + `validate bundle` steps. Previously the skill only warned and proceeded, leaving the user to resolve the gap unaided. Detection was already correct; this closes the resolution gap in the skill instruction.

## [v0.11.0] - 2026-05-15

### Added

- **`mthds-recursive` skill.** A single-pass authoring path: write a complete `bundle.mthds` in one go, then let the PostToolUse hook and an explicit `validate bundle` step catch errors. Scope is deliberately narrower than `mthds-build` (no `dict` fields, no `PipeStructure`, no inline `templating_style` blocks) — when those come up the skill is instructed to emit the closest in-scope equivalent and flag the deviation. On Claude Code the skill is `disable-model-invocation: true` (explicit `/mthds-recursive` only); on Codex it's discoverable normally. Ships with a `recursive-cheat-sheet.md` reference under `skills/mthds-recursive/references/`.

### Changed

- **Codex validation hook is now bundled in the plugin.** Codex 0.129–0.130 added plugin-bundled hook discovery: a plugin can declare a `hooks` entry in `.codex-plugin/plugin.json` and Codex loads it directly. The plugin now ships `hooks/codex-hooks.json` — a `PostToolUse(^apply_patch$)` entry invoking `mthds-agent codex hook` — and declares it in the Codex manifest. This replaces the per-user `mthds-agent codex install-hook` step. **Requires Codex 0.130.0+** (was 0.124.0+); plugin-bundled hooks load only when `[features] plugin_hooks = true`.
- **`mthds-agent codex apply-config` now also enables `[features] plugin_hooks`.** Codex loads plugin-bundled hooks only when that flag is set, and it is off by default — so `apply-config` merges it alongside the existing `[sandbox_workspace_write] network_access = true`. `apply-config` additionally sweeps any obsolete `PostToolUse`/`Stop` entry the retired `install-hook` left in `~/.codex/hooks.json`, so the bundled hook never fires twice.
- **Bump `min_mthds_version` from 0.6.3 to 0.7.0.** mthds-js 0.7.0 ships the multi-key `apply-config` and is the release that removes `install-hook`. Consumers on an older `mthds-agent` fail the env-check with a clean upgrade prompt.
- **Codex env-check signal `CODEX_SANDBOX_NETWORK_MISSING` renamed to `CODEX_CONFIG_NEEDS_SETUP`.** `bin/mthds-env-check` runs `apply-config --check`, which now also flags a missing `plugin_hooks` key or a leftover hook entry — not just sandbox network — so the signal name and the skill preamble's wording were generalized.

### Removed

- **The `mthds-agent codex install-hook` install step.** **Breaking (Codex).** The hook ships with the plugin, so there is no per-user wiring step. Existing installs are cleaned up automatically — `mthds-agent codex apply-config` removes the stale `~/.codex/hooks.json` entry the old step left behind.

## [v0.10.3] - 2026-05-12

### Fixed

- **`validate-mthds.sh` no longer blocks non-`.mthds` Edit/Write operations.** The PostToolUse hook fires on every Write/Edit (matcher `"Write|Edit"`, no file-pattern filter), and a bug in its gating order meant a Node.js JSON-parser failure would emit a `decision: block` payload against unrelated files (`.ts`, `.py`, `.md`, anything). The `.mthds` extension check ran *after* the unconditional block on `_jv` failure. Moved the `.mthds` pre-filter to the top of the script so non-`.mthds` payloads exit silently before any Node, `plxt`, or `mthds-agent` invocation — blast radius drops from "any Write/Edit in any session" to "edits to `.mthds` files only".

### Changed

- **Hook now scoped to `.mthds` files at the harness level via Claude Code's `if` permission rule.** The PostToolUse handler in `hooks.json` carries `if: "Edit(*.mthds)"` / `if: "Write(*.mthds)"` (two separate handlers per the Claude Code docs — `|` is not supported inside `if`), so the script is never invoked for unrelated edits in the first place — no process spawn, no stdin read, no Node. The script-level bash pre-filter remains as defense-in-depth and is still the primary filter for the Codex target, where no native file-pattern matcher exists yet (tracked upstream as openai/codex#21753).

## [v0.10.2] - 2026-05-11

### Changed

- **Bump `min_mthds_version` from 0.6.2 to 0.6.3.** The new `mthds-agent` ships two fixes that this release surfaces to users: (1) plugin-version detection now works under Codex (previously read only the Claude Code registry, so Codex users saw `plugin: outdated 0.10.0, required >=0.10.1` when their Codex install was actually fine); (2) the update-check cache writer falls back to `$TMPDIR/mthds-agent/` when `~/.mthds/state/` is unwritable, eliminating the repeated `Warning: could not write update-check cache (EPERM)` users hit inside Codex's `workspaceWrite` sandbox. Users still on `mthds-agent` 0.6.2 will be prompted to upgrade.
- `PLUGIN_UPDATE_AVAILABLE` emitted by `mthds-agent` now includes a `host` field (`"claude" | "codex"`) and a host-appropriate `cmd` (Codex sessions see `/plugins install mthds` instead of the Claude shell command). Skill preambles do not yet branch on this field — that's a follow-up once we standardize host-aware upgrade prompts.

## [v0.10.1] - 2026-05-05

### Changed

- Bump `min_mthds_version` from 0.6.0 to 0.6.2.
- Document the `live_run_graph.json` artifact in the `mthds-run` skill and shared `mthds-agent-guide`. Live runs write the graph spec JSON next to the bundle alongside the existing `live_run.html` / `dry_run.html`.

## [v0.10.0] - 2026-04-30

### Changed

- **`mthds-install` skill drops `--agent` and `--skills` flags from the documented surface.** **Breaking.** Coordinated with mthds-js 0.6.0, which removes both flags from `mthds-agent install`. Method packages always install under `.mthds/methods/` regardless of which agent runs the command — `--agent` was meaningless. Skills are installed via the Claude Code / Codex plugin systems, not by the method install command.
- **Bump `min_mthds_version` from 0.5.0 to 0.6.0.** Consumers running an older `mthds-agent` will fail the env-check with a clean upgrade prompt rather than hitting an "unknown option `--agent`" error from the CLI. mthds-js 0.6.0 reciprocally enforces plugin >= 0.10.0, so the floors catch any partial upgrade in either direction.
- Minor template hygiene: `mthds-runner-setup` skill now uses `{{ harness_name }}` instead of hardcoded "Claude Code" so the Codex target renders correctly.

### Removed

- **Dead `default_agent` template variable.** No `.j2` template or build script references it after the `mthds-install` skill changes; deleted from `targets/defaults.toml` and `targets/codex.toml`.

## [v0.9.0] - 2026-04-29

### Changed

- Codex hook switched from `Stop` to `PostToolUse(apply_patch)` for per-edit `.mthds` validation, matching the Claude Code semantics. Codex 0.124.0 fixed the upstream blocker (apply_patch now emits hook payloads).
- Codex install no longer needs the curl-pipe-bash plugin install path: `codex plugin marketplace add mthds-ai/mthds-plugins` (Codex 0.124.0+) handles plugin install via the marketplace. The repo ships `.agents/plugins/marketplace.json` (generated from canonical `packaging/codex-marketplace.json`) so `codex plugin marketplace add` resolves cleanly.
- Codex hook validation logic moved from a bash script (`codex-validate-mthds.sh`) into the `mthds-agent codex hook` runtime (mthds-js npm package, requires ≥ 0.5.0). The hook config in `~/.codex/hooks.json` now invokes `mthds-agent codex hook` directly; no bash script is copied to `~/.codex/hooks/`.
- Skill preambles now resolve `mthds-env-check` from the plugin's per-version cache directory (`$CODEX_HOME/plugins/cache/*/mthds/*/bin/mthds-env-check`) instead of `~/.codex/bin/mthds-env-check`. The env-check binary is no longer copied out of the plugin. Version selection across cached versions uses semver-aware sort keys (zero-padded numeric segments), so the resolver correctly picks `0.10.0` over `0.9.0` rather than the lex-greatest match. Stays in pure bash to preserve the layering invariant: env-check verifies mthds-agent is installed and therefore must not depend on mthds-agent itself.

### Removed

- `bin/install-codex.sh` — replaced by `mthds-agent codex install-hook` (in mthds-js 0.5.0). The new install line is `npm install -g mthds && mthds-agent bootstrap && mthds-agent codex install-hook && mthds-agent codex apply-config && codex plugin marketplace add mthds-ai/mthds-plugins`.
- `templates/hooks/codex-hooks.json.j2` and `templates/hooks/codex-validate-mthds.sh.j2` — Codex plugin no longer ships hook files (validation runtime lives in the agent).
- `~/.codex/bin/mthds-env-check` copy step — env-check is read from the plugin install dir directly.

### Migration

- Pre-existing installs (with the legacy `Stop` hook or the WIP-0.9.0 `PostToolUse(apply_patch)` entry pointing at `codex-validate-mthds.sh`) are migrated automatically when the user runs `mthds-agent codex install-hook`: stale entries are removed and replaced with the new shape. Stale `~/.codex/hooks/codex-validate-mthds.sh` and `~/.codex/bin/mthds-env-check` files left from previous installs are harmless; they can be deleted manually if desired.

## [v0.8.0] - 2026-04-13

### Added

- OpenAI Codex CLI plugin target (`mthds-codex`) — full MTHDS skill set adapted for the Codex agent platform
- Codex-specific hooks (`codex-hooks.json`, `codex-validate-mthds.sh`) for `.mthds` file validation
- Codex install script (`bin/install-codex.sh`) for automated plugin setup
- `.agents/plugins/marketplace.json` for Codex plugin marketplace listing
- Documentation comparing Codex vs Claude hook systems (`docs/codex-vs-claude-hooks.md`)

### Changed

- Build system extended to support Codex as a third target alongside prod and dev
- `check.py` updated to validate Codex targets and detect Claude artifacts in Codex output
- Template frontmatter and preamble adapted for multi-agent platform support

## [v0.7.1] - 2026-04-06

### Fixed

- Hook silent failures: Stage 3 Node.js crash now blocks instead of logging a warning; `_jv` helper checks exit code
- check.py: derive `STALE_REF_PATTERN` from `SHARED_TEMPLATES` (was missing python-execution); remove silent `ValueError` fallback

### Changed

- Bump min_mthds_version from 0.3.4 to 0.3.5

## [v0.7.0] - 2026-04-02

### Added

- Multi-target build system: TOML-based target configs in `targets/` with
  defaults + per-target variable overrides and optional skill filtering
- Dev plugin target (`mthds-dev`) for development iteration, built from the
  same templates with independent versioning
- Architecture docs in `docs/build-targets.md`

### Changed

- Template variable source of truth moved from `mthds-agent-guide.md` regex
  to `targets/defaults.toml`
- `mthds-agent-guide.md` is now a Jinja2 template (`.j2`), rendered per target
- `preamble.md` uses `{{ marketplace_name }}` instead of hardcoded path
- `make build` now builds all targets; `make check` validates all targets
- Simplified `/bump-mthds-version` skill: single edit to `defaults.toml`
- Updated `/release` skill for multi-target version management
- Simplified Tier 1 prereqs: replaced manual tool checks with `mthds-agent bootstrap`

## [v0.6.2] - 2026-03-30

### Added

- Version sync check in `make check` — verifies plugin.json and marketplace.json have matching versions
- Changelog support in the `/release` skill workflow

### Changed

- Updated README install instructions with correct plugin name and `/reload-plugins` flow
