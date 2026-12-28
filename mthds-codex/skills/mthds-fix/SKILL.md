---
name: mthds-fix
description: Fix issues in MTHDS bundles. Use when user says "fix this workflow", "fix this method", "repair validation errors", "the pipeline is broken", "fix the .mthds file", after /mthds-check found issues, or when validation reports errors. Automatically applies fixes and re-validates in a loop.
min_mthds_version: 0.39.0

---

# Fix MTHDS bundles

Automatically fix issues in MTHDS method bundles.

## Process

### Step 0 — Environment Check (mandatory, do this FIRST)

Run this command to check toolchain status:

```bash
# Wrapped in `bash -c` so the bash array syntax below works even when the
# session shell is zsh (Codex runs blocks under the user's shell).
bash -c '
# Pick the cached env-check from the plugin version with the highest semver.
# Pad each numeric segment to fixed width so lex sort matches semver sort
# (avoids the 0.10 < 0.9 lex-order trap). Sort keys are digits-only by
# construction, so the [[ > ]] compare is locale-independent. Bash 3.2 OK.
_best_f=""; _best_k=""
for f in "${CODEX_HOME:-$HOME/.codex}"/plugins/cache/*/mthds/*/bin/mthds-env-check; do
  [ -x "$f" ] || continue
  _v="${f%/bin/*}"; _v="${_v##*/}"
  _k=""; IFS=. read -ra _parts <<<"${_v%%[-+]*}"
  for _p in "${_parts[@]}"; do _p=${_p%%[!0-9]*}; _k="${_k}$(printf %06d "${_p:-0}")"; done
  [[ "$_k" > "$_best_k" ]] && { _best_f="$f"; _best_k="$_k"; }
done
[ -n "$_best_f" ] && exec "$_best_f" "0.39.0" --codex
echo "MTHDS_ENV_CHECK_MISSING"
'
```

**Interpret the output:**

- `MTHDS_AGENT_MISSING` → STOP. Do not proceed. Tell the user:

> The `mthds-agent` CLI is required but not installed. Install it with:
>
> ```
> npm install -g mthds
> ```
>
> Then re-run this skill.

- `MTHDS_AGENT_VERSION_UNKNOWN` → STOP. The installed `mthds-agent` returned an unparseable version. Tell the user:

> Could not parse the output of `mthds-agent --version`. Your installation may be corrupt. Reinstall with:
>
> ```
> npm install -g mthds@latest
> ```
>
> Then re-run this skill.

- `MTHDS_AGENT_OUTDATED <installed> <required>` → The installed `mthds-agent` is too old for this plugin. **Do not hard-stop.** Instead, tell the user their mthds-agent (v\<installed>) is older than the required v\<required>, then follow the [upgrade flow](../shared/upgrade-flow.md) to offer upgrading mthds-agent via `npm install -g mthds@latest`. After the upgrade flow completes (whether the user upgraded or declined), proceed to Step 1. The upgrade flow's "Not now" and "Never ask" options let users continue with current versions.

- `MTHDS_UPDATE_CHECK_FAILED ...` → WARN. The update check command failed. Show the error output to the user. Suggest checking network connectivity and `mthds-agent` installation. Proceed to Step 1 with current versions.

- `UPGRADE_AVAILABLE ...` → Read [upgrade flow](../shared/upgrade-flow.md) and follow the upgrade prompts before continuing to Step 1.

- `JUST_UPGRADED ...` → Announce what was upgraded to the user, then continue to Step 1.

- `UP_TO_DATE ...` → Proceed to Step 1. The line is a terse list of verified installed versions (e.g. `UP_TO_DATE mthds-agent=0.10.0 plxt=0.4.0 plugin=0.12.0`); if you mention the env-check in your preamble acknowledgement, relay the agent and plugin versions you saw. Two "explicit-quiet" variants share the same prefix and are also clean — proceed to Step 1 without warning, and do not relay the quiet state unless the user is troubleshooting:
  - `UP_TO_DATE update-check=disabled` — the user has turned update-check off via config.
  - `UP_TO_DATE update-check=snoozed` — the user has an active snooze on the current version key; an upgrade would otherwise be available, but they explicitly asked for quiet.

- No output → WARN. The env-check produced no output at all, which usually means `mthds-agent` itself is broken or the wrapper script bailed before printing. Tell the user the environment check could not be confirmed, then proceed cautiously to Step 1.

- `MTHDS_ENV_CHECK_MISSING` → WARN. The env-check script was not found at either expected path. Tell the user the environment check could not run, but proceed to Step 1.

- `CODEX_CONFIG_NEEDS_SETUP` → Codex's `~/.codex/` is not set up for the mthds plugin, so the bundled `.mthds` validation hook will not load. When this fires it is the **only** terminal status the env-check emits — `update-check` is skipped entirely (not run, not suppressed) because fixing the hook is the prerequisite and `update-check`'s upgrade marker is one-shot; the user re-runs and gets fresh update info next time. The env-check may print one or more `#`-prefixed diagnostic lines after the status — relay them if present. Resolve this before Step 1:

  1. **Preview** — run `mthds-agent codex apply-config --dry-run` and show the user the output. `WOULD_APPLY` lists the keys it will add under `applied`; `ALREADY_OK` means no keys need adding. Either way, relay any `warnings` entries — those (e.g. read-only sandbox, hooks disabled) need a hand-fix `apply-config` will not perform. If `ALREADY_OK` with no warnings, treat as resolved and go to Step 1.
  2. **Ask** — use AskUserQuestion: "Apply Codex config now?" with options "Apply now" / "Skip".
  3. **Apply now** — run `mthds-agent codex apply-config`:
     - `APPLIED` / `ALREADY_OK` → tell the user the config is fixed and they must **restart Codex** for the validation hook to load (it will not load in this session). Relay any `warnings` — those still need a hand-fix.
     - Error about conflicting keys → show it verbatim; the user must hand-edit `~/.codex/config.toml`, then re-run `mthds-agent codex apply-config`.
     - Error from the sandbox blocking the write to `~/.codex/config.toml` → ask the user to run `mthds-agent codex apply-config` themselves in a terminal, then restart Codex.
  4. **Skip** — tell the user the validation hook stays off until they run `mthds-agent codex apply-config` and restart Codex.

  Then proceed to Step 1. This session has no PostToolUse hook. The mthds skills still run `mthds-agent validate bundle` explicitly, so `.mthds` files built or edited through a skill are still semantically validated — but the write-time `plxt lint`/`fmt` pass depends on the hook and will not run until Codex is restarted.

- Any other output → WARN. The preamble produced unexpected output. Show it to the user verbatim. Proceed to Step 1 cautiously.


Until the environment check passes, write no `.mthds` file and do no other work: the CLI is required for validation, formatting and execution, and without it the output will be broken.

> **No backend setup needed**: This skill works without configuring inference backends or API keys. You can start building/validating methods right away. Backend configuration is only needed to run methods with live inference — use `/mthds-runner-setup` when you're ready.

### Step 1: Validate and Identify Errors

Validate the method's folder, the directory holding its `.mthds` files:

```bash
mthds-agent validate bundle <bundle-directory>/
```

pipelex reads the folder as its method tree and judges every bundle of that tree, so the errors listed cover every file of the method, each naming its file, whichever file declares `main_pipe` (see "A Method's Folder as the Target" in the [agent guide](../shared/mthds-agent-guide.md)). The folder is also the validation's library, which keeps the project's other bundles out of its namespace.

To fix one bundle file alone, as when the user names one file of a folder holding other methods, name the file with its folder as the library: `mthds-agent validate bundle <file>.mthds -L <bundle-directory>/` loads the folder's bundles for the file to call but dry-runs only the file's own pipes, so a pipe of another file is judged only when one of them calls it.

pipelex judges a folder whole from 0.89.0 on. An older pipelex validates the folder's `bundle.mthds`, else its only `.mthds` file, as the one-file form does, and refuses a folder holding several `.mthds` files and no `bundle.mthds`. On such a pipelex, validate the bundle file declaring the method's `main_pipe` in the one-file form, and say in the report that a pipe none of its pipes calls was not dry-run.

Read the verdict it prints in Markdown, as it is; pass no `--format`:
- **Valid**: stdout opens with `# Validation passed` — nothing to fix, report clean status. Pipes listed under `## Pending signatures (N)` are `PipeSignature` placeholders still to implement, which `/mthds-design` does, not errors to fix here; on the pipelex runner such a method also exits with code 1, so go by the verdict, not the exit code.
- **Invalid**: the command exits with code 1 and prints its error report on stderr, in Markdown, with the error domain and each validation error, located on its file and, where it has one, its pipe — fix each one (Step 2)
- **A model or configuration error**, about the environment rather than the bundle — see [Error Handling Reference](../shared/error-handling.md#model--config-errors) (cannot be fixed by editing the .mthds file)

### Step 2: Fix .mthds Validation Errors

Match each validation error to its row below to determine the fix. From pipelex 0.90.0 the error report lists each error under its `### Errors` heading as `` - `<code>`: <detail> (<location>) ``: match the **Code** column. Before 0.90.0 it numbered each error and titled it in bold with its type in words, such as `1. **Missing Input Variable**` for `missing_input_variable`: match the **Type before 0.90.0** column. Where one code covers several types, the error's detail says which.

| Code | Type before 0.90.0 | Fix Strategy |
|------|--------------------|-------------|
| `method.input_undeclared` | `missing_input_variable` | Add the missing variable(s) to the parent pipe's `inputs` line |
| `method.input_unused` | `extraneous_input_variable` | Remove the unused variable(s) from the pipe's `inputs` line |
| `method.input_concept_mismatch` | `input_stuff_spec_mismatch` | Correct the concept type in `inputs` to match what the sub-pipe expects |
| `method.output_concept_mismatch` | `inadequate_output_concept` | Change the `output` field to the correct concept type |
| `method.output_concept_mismatch` | `llm_output_cannot_be_image` | Use PipeImgGen instead of PipeLLM for image generation |
| `method.output_multiplicity_mismatch` | `inadequate_output_multiplicity` | Add or remove `[]` from the output concept |
| `method.cycle` | none: an error headed **Validation Error**, whose message starts `Cycle detected` | Break the cycle the error names, such as concepts that refine or reference one another in a loop, by removing one of its links |
| `method.identifier_invalid` | `invalid_pipe_code_syntax` | Rename the pipe to valid snake_case |
| `method.identifier_invalid` | `invalid_input_name` | For a dotted input name, declare the root with its whole concept and read the field in the template, or add a binding step to the calling sequence (`{ from = "invoice.total", result = "total_amount" }`) and declare the bound name. Rename a name starting with `_bound_`. |
| `method.concept_unresolved` | `unknown_concept`, `unresolved_concept` | Add the concept definition to the bundle, or fix the typo |
| `method.name_conflict` | `batch_item_name_collision` | Rename `input_item_name` (or `batch_as`) to a distinct singular form of the list name. Also update the branch pipe's `inputs` to use the new item name. |
| `method.binding_step_invalid` | `binding_step_invalid` | Give the binding step `from` and a plain `result` only, or move a binding out of a `PipeParallel`'s `branches` into a sequence step before it |
| `method.field_path_unresolved` | `binding_path_unresolved` | Fix the path's segment the message names, using the fields it lists |
| `method.optional_marker_invalid` | `optional_marker_invalid` | Move or change the presence marker (see [Presence Markers](#presence-markers)) |
| `method.optional_unhandled` | `optional_not_handled`, `optional_output_required`, `optional_input_unguarded`, `optional_branch_required_field` | Read the maybe-absent value through an optional input with a guard, or declare the output that gives it `?`, or `X?[]` for a list (see [Presence Markers](#presence-markers)) |

For error type descriptions, see [Error Handling — Validation Error Types](../shared/error-handling.md#validation-error-types).

#### Presence Markers

The [language reference](../shared/mthds-reference.md#4-multiplicity-and-presence) explains `?`, `??`, `!` and lists with gaps, `X?[]`. Never remove a `??` or force an input with `!` only to silence an error: the run would then stop on the failure or the absence the method was written to survive.

`method.optional_marker_invalid` names the pipe, not the rule its marker breaks. Look in its `inputs` and `output` for:

| Written | Write instead |
|---------|---------------|
| `X[]?` or `X![]` | `X[]`, or `X?[]` when items may be missing |
| `X?[3]` | `X?[]` |
| `X??[]` | `X?[]`, with `X??` on the output of the pipe the batch runs |
| `X??` on an input | `X?`, with a guard on the read |
| `X!` on an output | `X` |
| `X?[]` on an operator's output | One value, `X??`, and run the pipe in a batch whose list is `X?[]` |
| `X?[]` on the input of a `PipeExtract` or a `PipeTranscribe` | One item, `X`, and run the pipe in a batch over the list |

When the marker is none of these, the runtime predates it: upgrade it with `/mthds-upgrade`.

`method.optional_unhandled` names the site where the value escapes:

| Site | Fix |
|------|-----|
| `sequence_step`, `condition` | Declare the named pipe's output `X?`, or `X?[]` for a list, or end the sequence with a step that handles the absence: one reading the value as `X?`, or the list as `X[]` or `X?[]` |
| `condition_output` | Declare the condition's output `X?`. When its outcomes give lists, keep `X[]` and replace `"continue"` with a pipe that returns an empty list, since a list is never absent |
| `batch_result` | Declare the `PipeBatch`'s output `X?[]` |
| `template` | Guard the read: `@?name` or `{% if name %}`, and for a field of an item of an `X?[]` input, `{% if item %}` inside the loop, or declare the input `X[]` |
| `parallel_branch` | Make the field not `required`. For a list that may hold failed items, make the output `Composite`, or fill the field after the batch with a `PipeCompose` reading the list as `X[]` |
| `construct_field` | Make the field not `required`, or drop the input's `?`, the only fix under `list_to_dict_keyed_by`. For a list with gaps, declare the input `X[]` |

### Step 3: Fix TOML Formatting Issues

After applying semantic fixes, run `mthds-agent plxt lint <file>.mthds` on each file you changed as a quick TOML/schema correctness check. If lint passes, run `mthds-agent plxt fmt <file>.mthds` to auto-format the file before re-validating semantically in the next step.

Beyond what plxt catches, watch for these common issues:

**Multi-line inputs** — must be on a single line:
```toml
# WRONG
inputs = {
    a = "A",
    b = "B"
}

# CORRECT
inputs = { a = "A", b = "B" }
```

**Pipe ordering** — controllers before sub-pipes:
```toml
# CORRECT: main pipe first, then sub-pipes in execution order
[pipe.main_workflow]
type = "PipeSequence"
steps = [
    { pipe = "step_one", result = "intermediate" },
    { pipe = "step_two", result = "final" }
]

[pipe.step_one]
...

[pipe.step_two]
...
```

**Missing required fields** — add with sensible defaults:
- `description` on every pipe and concept
- `type` on every pipe
- `output` on every pipe

### Step 4: Re-validate

After applying fixes, re-validate the target of Step 1, the method's folder unless Step 1 took the one-file form:

```bash
mthds-agent validate bundle <bundle-directory>/
```

Continue the fix-validate loop until the verdict reads `# Validation passed`. Some fixes reveal new issues — for example, fixing a `missing_input_variable` may expose an `input_stuff_spec_mismatch` on the newly added input.

On the **final successful** validation, re-run with `--graph` to generate a flowchart:

```bash
mthds-agent validate bundle <bundle-directory>/ --graph
```

Handed a folder, `--graph` draws the pipe the method starts at as a flowchart, `dry_run.html`, whose path the command reports under `## Graph files`. A folder that settles no single pipe to start at, because its `METHODS.toml` names no `main_pipe`, or one that gives no single pipe in the domains exporting it, or, with no manifest, because its bundles declare none or several, draws nothing and says why under `## Graph`, the verdict standing as it is.

### Step 5: Report Results

- List all changes made (which pipes were modified and how)
- Show the final validation result
- Flag any remaining warnings or suggestions
- Mention the generated `dry_run.html` flowchart at the path the command reported under `## Graph files`, or the reason given under `## Graph` when none was drawn

## Reference

- [Error Handling](../shared/error-handling.md) — read when CLI returns an error to determine recovery
- [MTHDS Agent Guide](../shared/mthds-agent-guide.md) — read for CLI command syntax or output format details
- [MTHDS Language Reference](../shared/mthds-reference.md) — read when writing or modifying .mthds TOML syntax
- [Native Content Types](../shared/native-content-types.md) — read when fixing type mismatches involving native concepts, to verify available attributes
