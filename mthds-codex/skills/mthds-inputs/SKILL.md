---
name: mthds-inputs
description: Prepare inputs for MTHDS methods. Use when user says "prepare inputs", "create inputs", "use my files", "generate test data", "template", "synthesize inputs", "mock inputs", "I have a PDF/image/document to use", "make sample data", or wants to create inputs.json for running a .mthds pipeline. Handles user-provided files, synthetic data generation, placeholder templates, and mixed approaches. Defaults to automatic mode.
min_mthds_version: 0.30.0

---

# Prepare Inputs for MTHDS methods

Prepare input data for running MTHDS method bundles. This skill is the single entry point for all input preparation needs: extracting a placeholder template, generating synthetic test data, integrating user-provided files, or any combination.

## Mode Selection

### How mode is determined

1. **Explicit override**: If the user states a preference, always honor it:
   - Automatic signals: "just do it", "go ahead", "automatic", "quick", "don't ask"
   - Interactive signals: "walk me through", "help me", "guide me", "step by step", "let me decide"

2. **Skill default**: Each skill defines its own default based on the nature of the task.

3. **Request analysis**: If no explicit signal and no strong skill default, assess the request:
   - Detailed, specific requirements → automatic
   - Brief, ambiguous, or subjective → interactive

### Mode behavior

**Automatic mode:**
- State assumptions briefly before proceeding
- Make reasonable decisions at each step
- Present the result when done
- Pause only if a critical ambiguity could lead to wasted work

**Interactive mode:**
- Ask clarifying questions at the start
- Present options at decision points
- Confirm before proceeding at checkpoints
- Allow the user to steer direction

### Mode switching

- If in automatic mode and the user asks a question or gives feedback → switch to interactive for the current phase
- If in interactive mode and the user says "looks good, go ahead" or similar → switch to automatic for remaining phases

**Default**: Automatic.

**Input strategy detection heuristics** (evaluated in order):

| Signal | Strategy |
|--------|----------|
| User provides file paths, folder paths, or mentions "my data" / "this file" / "use these images" / "here's my PDF" | **User Data** (or Mixed if some inputs remain unfilled) |
| User says "test data" / "generate inputs" / "synthesize" / "fake data" / "sample data" | **Synthetic** |
| User says "template" / "schema" / "placeholder" / "what inputs does it need?" | **Template** |
| No clear signal (e.g., called after `/mthds-design` with no further context) | **Template**, then offer to populate |

**Interactive additions**: Ask about:
- Which user files map to which inputs (when ambiguous)
- Domain/industry context for realistic synthetic data
- Whether to generate edge cases or happy-path data
- Specific values or constraints for certain fields

---

## Step 0 — Environment Check (mandatory, do this FIRST)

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
[ -n "$_best_f" ] && exec "$_best_f" "0.30.0" --codex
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

---

## Process

### Step 1: Identify the Target Method

Determine the `.mthds` bundle and its output directory (`<output_dir>`). This is usually the directory containing `bundle.mthds` (e.g., `mthds-wip/pipeline_01/`).

The `inputs.json` file is saved directly in this directory (next to `bundle.mthds`):
- `<output_dir>/inputs.json`

If data files need to be generated or copied (images, PDFs, etc.), they go in a subdirectory:
- `<output_dir>/inputs/`

The `/inputs` subdirectory is only created when there are actual data files to store. Paths to these files are referenced from within `inputs.json`.

> **Path resolution rule**: All `url` values in `inputs.json` are resolved **relative to the `inputs.json` file itself** (i.e., relative to the bundle directory), NOT relative to the current working directory. When referencing local files, you MUST either:
> 1. **Copy files** into `<output_dir>/inputs/` and reference with a path relative to the `inputs.json` file, e.g., `inputs/the_doc.pdf` (preferred — keeps the bundle self-contained), or
> 2. **Use a URL or absolute path**, e.g., `https://example.com/doc.pdf` or `/Users/alice/data/invoice.pdf`

### Step 2: Get Input Schema

Extract the input template from the method:

```bash
mthds-agent inputs bundle <bundle.mthds> -L <bundle-dir>/ --explicit [--pipe <domain.pipe_code>]
```

`--explicit` wraps every input in its `{concept, content}` envelope, the shape every strategy below fills in. Without it the command prints bare values, a URL or a string, which name no concept.

A bundle file named alone gives the template of its own `main_pipe`, unless `--pipe` names another pipe. On the pipelex runner the target can instead be the method's folder, `mthds-agent inputs bundle <bundle-dir>/ --explicit`, which is the surer choice for a method split across several files: pipelex reads the folder as its method tree and gives the template of the pipe `--pipe` names, else of the pipe a run of the folder starts at, the `main_pipe` of its `METHODS.toml`, whatever its bundles declare, or, with no manifest, the one `main_pipe` its bundles declare, whatever their files are called. A folder that decides no single pipe, because its `METHODS.toml` declares no `main_pipe` or, with no manifest, because its bundles declare none or several, is refused with the problem `request.pipe_unspecified`, raised as `MethodEntryError`, whose `params.candidates` lists the pipes it could start at: name the pipe with `--pipe`, and pass the same `--pipe` to the run. A folder holding no `.mthds` bundle at all is refused with the problem `method.invalid` instead, which `--pipe` cannot fix: point the command at the method's own folder. pipelex reads a folder this way from 0.89.0 on, and an older pipelex takes the folder's `bundle.mthds`, else its only `.mthds` file. These codes are those of pipelex 0.90.0 and later: 0.89.0 reports both refusals as a `MethodEntryError` with no code.

**Output format:**
```json
{
  "success": true,
  "pipe_ref": "doc_processing.process_document",
  "inputs": {
    "document": {
      "concept": "native.Document",
      "content": {"url": "https://mock.invalid/url"}
    },
    "context": {
      "concept": "native.Text",
      "content": {"text": "text_value"}
    }
  }
}
```

For error handling, see [Error Handling Reference](../shared/error-handling.md).

### Step 3: Choose Input Strategy

Based on the heuristics above and what the user has provided, follow the appropriate strategy:

- [Template Strategy](#template-strategy) — placeholder JSON, no real data
- [Synthetic Strategy](#synthetic-strategy) — AI-generated realistic test data
- [User Data Strategy](#user-data-strategy) — integrate user-provided files
- [Mixed Strategy](#mixed-strategy) — user files + synthetic for the rest

---

## Template Strategy

The fastest path. Produces a placeholder `inputs.json` that the user can fill in manually.

1. Take the `inputs` object from Step 2's output
2. For `url` fields, replace the mock URLs (`https://mock.invalid/...`) with descriptive placeholders that explicitly tell the path resolution is relative to inputs.json, e.g:
  good: `<VARNAME-url-or-path-relative-to-this-inputs-file>` ✅ do this
  bad:  `<path-to-VARNAME>` ❌ don't do that
This placeholder means "replace with either a real URL, an absolute path, or a path relative to the saved `inputs.json` file itself," not relative to the current working directory.
3. Save it to `<output_dir>/inputs.json` (next to `bundle.mthds`)
4. Report the saved file path and show the template content
5. Offer: "To populate this with realistic test data, re-run /mthds-inputs and ask for synthetic data. Or provide your own files."

---

## Synthetic Strategy

Generate realistic fake data tailored to the method's purpose.

### Identify Input Types

Parse the schema to identify what types of synthetic data are needed:

| Concept | Content Fields | Synthesis Method |
|---------|---------------|------------------|
| `native.Text` | `text` | Generate realistic text matching the method context |
| `native.Number` | `number` | Generate appropriate numeric values |
| `native.YesNo` | `yes_no` | Generate a boolean `true`/`false` answer |
| `native.Date` | `date`, `time?` | Generate ISO 8601 date/time values; never use epoch numbers |
| `native.Time` | `time` | Generate an ISO 8601 time of day; never use seconds-since-midnight numbers |
| `native.Image` | `url`, `caption?`, `mime_type?` | Use `synthesize_image` pipeline |
| `native.Document` | `url`, `mime_type?` | Use document generation skills or Python |
| `native.Audio` | `url`, `mime_type?`, `title?`, `duration_seconds?` | Ask the user for a recording; a spoken test script can come from a method with a `PipeSpeechGen` step |
| `native.Page` | `text_and_images`, `page_view?` | Composite: text + optional images |
| `native.TextAndImages` | `text?`, `images?` | Composite: text + image list |
| `native.JSON` | `json_obj` | Generate structured JSON matching context |
| Custom structured | Per-field types | Recurse through structure fields |

**List types** (`Type[]` or `Type[N]`): Generate multiple items. Variable lists typically need 2-5 items; fixed lists need exactly N items.

### Generate Text Content

Create realistic text that matches the method's purpose:
- If the method processes invoices, generate invoice-like text
- If it analyzes reports, generate report-style content
- Match expected length (short prompts vs long documents)

### Generate Numeric Content

Generate sensible values within expected ranges based on the method context.

### Generate Structured Concepts

Fill each field according to its type and description.

### Generate File Inputs

When inputs require actual files (Image, Document), use the appropriate generation method. See [Image Generation](#image-generation) and [Document Generation](#document-generation) below. An `Audio` input has no local generation method: ask the user for a recording, or speak a test script with a method that has a `PipeSpeechGen` step, as the `native.Audio` row above says.

### Assemble and Save

Create the complete `inputs.json` and save to `<output_dir>/inputs.json` (next to `bundle.mthds`). Any generated data files go in `<output_dir>/inputs/`.

---

## User Data Strategy

Integrate the user's own files into the method's input schema.

### Step A: Inventory User Files

Collect all files the user has provided (explicit paths, folders, or files mentioned earlier in conversation). For each file, determine its type:

| Extension(s) | Detected Type | Maps To |
|--------------|---------------|---------|
| `.pdf` | PDF document | `native.Document` (mime: `application/pdf`) |
| `.docx`, `.doc` | Word document | `native.Document` (mime: `application/vnd.openxmlformats-officedocument.wordprocessingml.document`) |
| `.xlsx`, `.xls` | Spreadsheet | `native.Document` (mime: `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`) |
| `.pptx`, `.ppt` | Presentation | `native.Document` (mime: `application/vnd.openxmlformats-officedocument.presentationml.presentation`) |
| `.jpg`, `.jpeg` | JPEG image | `native.Image` (mime: `image/jpeg`) |
| `.png` | PNG image | `native.Image` (mime: `image/png`) |
| `.webp` | WebP image | `native.Image` (mime: `image/webp`) |
| `.gif` | GIF image | `native.Image` (mime: `image/gif`) |
| `.svg` | SVG image | `native.Image` (mime: `image/svg+xml`) |
| `.tiff`, `.tif` | TIFF image | `native.Image` (mime: `image/tiff`) |
| `.bmp` | BMP image | `native.Image` (mime: `image/bmp`) |
| `.mp3` | MP3 audio | `native.Audio` (mime: `audio/mpeg`) |
| `.wav` | WAV audio | `native.Audio` (mime: `audio/wav`) |
| `.m4a` | MPEG-4 audio, as phones record it | `native.Audio` (mime: `audio/mp4`) |
| `.ogg`, `.oga`, `.opus` | Ogg audio (Vorbis or Opus) | `native.Audio` (mime: `audio/ogg`) |
| `.flac` | FLAC audio | `native.Audio` (mime: `audio/flac`) |
| `.aac` | AAC audio | `native.Audio` (mime: `audio/aac`) |
| `.aiff`, `.aif` | AIFF audio | `native.Audio` (mime: `audio/aiff`) |
| `.caf` | Core Audio file | `native.Audio` (mime: `audio/x-caf`) |
| `.webm`, `.weba` | WebM audio, as browsers record it | `native.Audio` (mime: `audio/webm`) |
| `.mka` | Matroska audio | `native.Audio` (mime: `audio/x-matroska`) |
| `.wma` | Windows Media audio | `native.Audio` (mime: `audio/x-ms-wma`) |
| `.3gp` | 3GPP audio, as older phones record it | `native.Audio` (mime: `audio/3gpp`) |
| `.3g2` | 3GPP2 audio, as older phones record it | `native.Audio` (mime: `audio/3gpp2`) |
| `.amr` | AMR voice recording | `native.Audio` (mime: `audio/amr`) |
| `.txt` | Plain text | `native.Text` (read file content) |
| `.md` | Markdown text | `native.Text` (read file content) |
| `.json` | JSON data | `native.JSON` or custom structured concept |
| `.csv` | CSV data | `native.Text` (read as text) or `native.JSON` (parse to objects) |
| `.html`, `.htm` | HTML | `native.Html` |
| `http://...`, `https://...` | Web page URL | `native.Document` (mime: `text/html`) |

**A URL takes the concept of the input it fills, not the shape of its address.** The extension rows apply to a URL whose path ends in one of those extensions, and the web page row applies only to a URL that is a web page and fills a `Document` input. A URL the user gives for an `Image` or `Audio` input, or for a concept that refines one, such as an extensionless media endpoint or a signed recording link, keeps that concept: take its `mime_type` from its extension, from what the user says or from the server's `Content-Type`, and leave `mime_type` out when none of them tells you. Never turn such a URL into a `native.Document` with `text/html`: an `Audio` input refuses a `Document`.

### Step B: Expand Folders

When the user provides a folder path:

1. List all files in the folder (non-recursive by default, recursive if user requests)
2. Filter to supported file types
3. Group files by detected type
4. Match to list-type inputs (`Image[]`, `Document[]`, etc.)

**Example**: User provides `./invoices/` containing 5 PDFs. The method expects `documents: Document[]`. Map all 5 PDFs to that list input.

### Step C: Match Files to Inputs

For each input variable in the schema, attempt to match user-provided files:

**Matching rules** (applied in order):

1. **Exact name match**: Input variable `invoice` matches a file named `invoice.pdf`
2. **Type match (single candidate)**: If only one input expects `native.Image` and the user provided exactly one image file, match them
3. **Type match (multiple candidates)**: If multiple inputs of the same type exist:
   - In **automatic mode**: match by name similarity (variable name vs filename)
   - In **interactive mode**: ask the user which file goes where
4. **Folder to list**: If a folder contains files of a single type and an input expects a list of that type, map the folder contents to that input
5. **Unmatched files**: Report them and ask if they should be ignored or mapped to a specific input
6. **Unfilled inputs**: After matching, any inputs still without data can be left as placeholders or filled with synthetic data (see [Mixed Strategy](#mixed-strategy))

### Step D: Copy Files to Output Directory

Copy (or symlink) user files into `<output_dir>/inputs/` so `inputs.json` can reference them with paths **relative to the `inputs.json` file itself** (i.e., relative to the bundle directory where `inputs.json` lives). This keeps the pipeline directory self-contained. Only create the `inputs/` subdirectory if there are actual files to copy.

Use descriptive filenames: if the input variable is `invoice`, copy to `<output_dir>/inputs/invoice.pdf` (preserving original extension).

### Step E: Build Content Objects

For each matched file, construct the proper content object:

**Document input:**
```json
{
  "concept": "native.Document",
  "content": {
    "url": "inputs/invoice.pdf",
    "mime_type": "application/pdf"
  }
}
```

**Web page Document input:**
```json
{
  "concept": "native.Document",
  "content": {
    "url": "https://example.com/article",
    "mime_type": "text/html"
  }
}
```

**Image input:**
```json
{
  "concept": "native.Image",
  "content": {
    "url": "inputs/photo.jpg",
    "mime_type": "image/jpeg"
  }
}
```

**Audio input:**
```json
{
  "concept": "native.Audio",
  "content": {
    "url": "inputs/interview.m4a",
    "mime_type": "audio/mp4"
  }
}
```

An `Audio` is never a `Document`: map a recording to an input whose concept is `Audio` or refines it. Which formats and lengths a recording may have depends on the transcription model the method names, which refuses a file it cannot read before the call; set `duration_seconds` only when the length is known, never a guess.

**Text input** (from `.txt` or `.md` file — read the file content):
```json
{
  "concept": "native.Text",
  "content": {
    "text": "<actual file content read from the .txt/.md file>"
  }
}
```

**Image list input** (from folder):
```json
{
  "concept": "native.Image",
  "content": [
    {"url": "inputs/img_001.jpg", "mime_type": "image/jpeg"},
    {"url": "inputs/img_002.jpg", "mime_type": "image/jpeg"},
    {"url": "inputs/img_003.png", "mime_type": "image/png"}
  ]
}
```

### Step F: Assemble and Save

Combine all content objects into a single `inputs.json` and save to `<output_dir>/inputs.json` (next to `bundle.mthds`).

### Step G: Report

Show the user:
- Which files were matched to which inputs
- Any unfilled inputs (offer synthetic or placeholder)
- The final `inputs.json` content
- Path to the saved file

---

## Mixed Strategy

Combines user data with synthetic generation for any remaining gaps.

1. Follow [User Data Strategy](#user-data-strategy) Steps A-E to match user files
2. For each unfilled input, apply [Synthetic Strategy](#synthetic-strategy)
3. Assemble the complete `inputs.json` combining both sources
4. Report which inputs came from user data and which were synthesized

---

## Image Generation

Use the `synthesize_image` Pipelex pipeline to generate test images.

**Command:**

First, create an input file (e.g., `<output_dir>/image_request.json`):
```json
{
  "request": {
    "concept": "synthetic_data.ImageRequest",
    "content": {
      "category": "<category>",
      "description": "<optional description>"
    }
  }
}
```

Then run:
```bash
mthds-agent run bundle pipelex/builder/synthetic_inputs/synthesize_image.mthds -L pipelex/builder/synthetic_inputs/ --inputs <output_dir>/image_request.json
```

**Image Categories:**

| Category | Use For | Example Description |
|----------|---------|---------------------|
| `photograph` | Real-world photos, product images, portraits | "A professional headshot of a business person" |
| `screenshot` | UI mockups, app screens, web pages | "A mobile banking app dashboard showing account balance" |
| `chart` | Data visualizations, graphs, plots | "A bar chart showing quarterly sales by region" |
| `diagram` | Technical diagrams, flowcharts, architecture | "A system architecture diagram with microservices" |
| `document_scan` | Scanned papers, receipts, forms | "A scanned invoice from a hardware store" |
| `handwritten` | Handwritten notes, signatures | "Handwritten meeting notes on lined paper" |

**Output**: The pipeline saves the generated image to `<output_dir>/inputs/` and returns the file path.

For image synthesis error handling, see [Error Handling Reference](../shared/error-handling.md).

---

## Document Generation

Generate test documents based on the document type needed.

### PDF Documents

> `reportlab` is a dependency of `pipelex` — always available, no additional installation needed.
> For how to invoke Python, see [Python Execution Reference](../shared/python-execution.md).
> Every word a recipe prints, labels included, and the way it writes figures sit in its content block, so a document in another language is an edit of that block alone.

#### Basic PDF (canvas)

One page drawn with the canvas API, for letters, notes, notices and certificates. Coordinates are points (1/72 inch) up and right from the bottom-left corner; y is the text's baseline.

```bash
"$(uv tool dir)/pipelex/bin/python" << 'PYEOF'
import os
import sys
from pathlib import Path

from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

OUT = "<output_dir>/inputs/test_document.pdf"
if "<" in OUT or ">" in OUT:
    sys.exit(f"Refusing to run: OUT still holds a placeholder: {OUT}")
Path(OUT).parent.mkdir(parents=True, exist_ok=True)

# ==== CONTENT: all printed text; edit only this block ====
# Built-in fonts: characters outside Latin-1 print as black boxes.
PAGE_SIZE = letter  # or A4
CLINIC = "Wrenfield Veterinary Clinic"
ADDRESS = ["214 Sorrel Street, Aldenmoor Springs", "Tel. 555-0147"]
DATE = "October 6, 2026"
RECIPIENT = ["Ms. Dana Whitlock", "88 Quarry Hill Road", "Aldenmoor Springs"]
SUBJECT = "Vaccination reminder for Biscuit (patient WVC-30412)"
BODY = [
    "Dear Ms. Whitlock,",
    "Biscuit is due for her yearly rabies and DHPP boosters. We have booked her in with Dr. Pascoe on "
    "Thursday, October 22, 2026, at 10:15 a.m. Please bring her vaccination card.",
    "If this time does not suit you, call us at least a day ahead.",
    "Kind regards,",
]
SIGNER = "Dr. Imogen Pascoe, DVM"
# ==== END CONTENT ====

MARGIN = 72


def render(path):
    width, height = PAGE_SIZE
    room = width - 2 * MARGIN
    y = height - MARGIN
    # invariant=1: byte-identical reruns.
    c = Canvas(path, pagesize=PAGE_SIZE, invariant=1)
    c.setTitle(SUBJECT)

    def put(text, font="Helvetica", size=11, right=False):
        # The canvas never wraps, clips or adds pages: overflow would vanish silently.
        nonlocal y
        if c.stringWidth(text, font, size) > room or y < MARGIN:
            raise ValueError(f"Does not fit the page; shorten it or use Platypus: {text!r}")
        c.setFont(font, size)
        if right:
            c.drawRightString(width - MARGIN, y, text)
        else:
            c.drawString(MARGIN, y, text)
        y -= size * 1.4  # the step grows with the font, or big lines touch

    put(CLINIC, "Helvetica-Bold", 20)
    for line in ADDRESS:
        put(line, size=9)
    c.line(MARGIN, y, width - MARGIN, y)
    y -= 36
    put(DATE, right=True)
    y -= 15
    for line in RECIPIENT:
        put(line)
    y -= 15
    put(SUBJECT, "Helvetica-Bold")
    y -= 10
    for paragraph in BODY:
        for line in simpleSplit(paragraph, "Helvetica", 11, room):
            put(line)
        y -= 8
    y -= 22
    put(SIGNER, "Helvetica-Bold")
    put(CLINIC)
    c.save()


PART = str(Path(OUT).with_name(f".{Path(OUT).stem}.part{Path(OUT).suffix}"))
try:
    render(PART)
    os.replace(PART, OUT)
finally:
    Path(PART).unlink(missing_ok=True)
print(f"wrote {OUT}")
PYEOF
```

The canvas never wraps, so the script wraps paragraphs and fails rather than let text run off the page; real paragraph wrapping belongs in Platypus. `PAGE_SIZE = A4` gives A4.

#### Multi-page PDF (Platypus)

Headings and paragraphs that Platypus flows over numbered pages, for reports, policies, contracts and manuals; the title is also the PDF's title metadata.

```bash
"$(uv tool dir)/pipelex/bin/python" << 'PYEOF'
import os
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate

OUT = "<output_dir>/inputs/test_report.pdf"
if "<" in OUT or ">" in OUT:
    sys.exit(f"Refusing to run: OUT still holds a placeholder: {OUT}")
Path(OUT).parent.mkdir(parents=True, exist_ok=True)

# ==== CONTENT: all printed text; edit only this block ====
# Built-in fonts: characters outside Latin-1 print as black boxes.
PAGE_SIZE = letter  # or A4
SECTIONS_START_ON_NEW_PAGE = False
TITLE = "Building Condition Inspection Report"
DETAILS = [("Property", "Corran Quay Residences, 40 Tidewater Lane, Port Aldery"),
           ("Prepared for", "Corran Quay Owners' Association"),
           ("Inspected", "September 14, 2026, by Priya Ostrander, Halvard & Moss Building Surveyors")]
REFERENCE, PAGE_LABEL = "HM-2026-0388", "Page"
# Items are paragraphs or (subheading, paragraph) pairs.
SECTIONS = [
    ("Overview", [
        "We visually inspected the roof, elevations, garage and common parts of this block of 24 "
        "apartments, built in 1988.",
        "The building is in fair condition. The most serious findings are water entering at the north-east "
        "parapet and corroded railing brackets on six south balconies, which should not be used until an engineer "
        "has assessed them.",
    ]),
    ("Findings by area", [
        ("Roof and drainage: Fair", "The membrane has blistered near the north-east corner, where the parapet "
         "coping joints have opened. Three of the five outlets were partly blocked, and the corridor ceiling "
         "below the corner is damp."),
        ("Elevations and balconies: Poor", "The brickwork is sound, but the railing brackets on six south "
         "balconies are rusting where they enter the slab, and the concrete around two of them has cracked."),
        ("Structure: Good", "There is no sign of settlement or movement."),
        ("Fire safety: Fair", "The alarm panel showed no faults, but the third-floor fire door to the east "
         "stairwell no longer closes on its own."),
    ]),
    ("Recommendations", [
        ("Within one week", "Keep residents off the six balconies and commission a structural engineer."),
        ("Within one month", "Repair the closer of the third-floor fire door."),
        ("Before winter", "Repoint the parapet coping, repair the membrane, clear the outlets, then repair the "
         "stained ceiling."),
        ("Within a year", "Budget for renewing the roof membrane, which is near the end of its life."),
    ]),
]
# ==== END CONTENT ====


def style(name, font="Times-Roman", size=12, **extra):
    # Leading follows size, or an enlarged font's wrapped lines touch.
    return ParagraphStyle(name, fontName=font, fontSize=size, leading=size * 1.35, **extra)


TITLE_STYLE = style("title", "Helvetica-Bold", 22, spaceAfter=10)
# keepWithNext: no heading left alone at the foot of a page.
H1 = style("h1", "Helvetica-Bold", 16, spaceBefore=14, spaceAfter=6, keepWithNext=1)
H2 = style("h2", "Helvetica-Bold", 12.5, spaceBefore=8, spaceAfter=2, keepWithNext=1)
BODY = style("body", spaceAfter=7)


def para(text, style):
    # Paragraph parses markup: an unescaped "<" or "&" raises or loses text.
    return Paragraph(escape(text), style)


def footer(canvas, doc):
    canvas.setFont("Helvetica", 8.5)
    canvas.drawString(doc.leftMargin + 6, 40, f"{TITLE}, {REFERENCE}")
    canvas.drawRightString(doc.pagesize[0] - doc.rightMargin - 6, 40, f"{PAGE_LABEL} {canvas.getPageNumber()}")


def render(path):
    story = [para(TITLE, TITLE_STYLE)]
    story += [Paragraph(f"<b>{escape(k)}:</b> {escape(v)}", BODY) for k, v in DETAILS]
    for number, (heading, items) in enumerate(SECTIONS):
        if number and SECTIONS_START_ON_NEW_PAGE:
            story.append(PageBreak())
        story.append(para(heading, H1))
        for item in items:
            story += [para(item[0], H2), para(item[1], BODY)] if isinstance(item, tuple) else [para(item, BODY)]
    # invariant=1: byte-identical reruns.
    doc = SimpleDocTemplate(path, pagesize=PAGE_SIZE, title=TITLE, invariant=1)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


PART = str(Path(OUT).with_name(f".{Path(OUT).stem}.part{Path(OUT).suffix}"))
try:
    render(PART)
    os.replace(PART, OUT)
finally:
    Path(PART).unlink(missing_ok=True)
print(f"wrote {OUT}")
PYEOF
```

Add items to `SECTIONS` to lengthen it. Sections flow on; `SECTIONS_START_ON_NEW_PAGE = True` gives each a new page, `PAGE_SIZE = A4` an A4 page.

#### Table report (Platypus)

A titled table for price lists, schedules, rosters and any other grid of text; every cell wraps.

```bash
"$(uv tool dir)/pipelex/bin/python" << 'PYEOF'
import os
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4, landscape, letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table

OUT = "<output_dir>/inputs/test_table.pdf"
if "<" in OUT or ">" in OUT:
    sys.exit(f"Refusing to run: OUT still holds a placeholder: {OUT}")
Path(OUT).parent.mkdir(parents=True, exist_ok=True)

# ==== CONTENT: all printed text; edit only this block ====
# Built-in fonts: characters outside Latin-1 print as black boxes.
PAGE_SIZE = letter  # or A4; landscape(letter) when the columns cannot fit
HEADING = "Brackenwold Nursery"
TITLE = "Autumn price list 2026"
INFO = "Prices per plant in euros, VAT included, valid October 1 to November 30, 2026."
COLUMNS = ["Code", "Plant", "Pot size", "Price (€)"]
COL_WIDTHS = [58, 250, 70, 70]  # points, one per column; a word wider than its column breaks mid-word
RIGHT_ALIGNED = ["Price (€)"]  # headers of the columns to right-align
ROWS = [  # one value per column
    ("BW-1102", "Acer palmatum 'Copperwick' (Japanese maple)", "10 L", "42.00"),
    ("BW-1107", "Amelanchier lamarckii 'Harrow Mist' (snowy mespilus), multi-stemmed, 150 to 175 cm", "25 L", "68.50"),
    ("BW-1318", "Hydrangea paniculata 'Wintermoor' (panicle hydrangea)", "7.5 L", "24.00"),
    ("BW-1344", "Lavandula angustifolia 'Tollard Blue' (lavender), tray of six plugs for edging", "9 cm", "15.60"),
    ("BW-1402", "Malus domestica 'Farthing Russet' (dessert apple), two-year bush", "12 L", "36.00"),
    ("BW-1466", "Prunus laurocerasus (cherry laurel), hedging, 80 to 100 cm", "3 L", "11.25"),
    ("BW-1611", "Taxus baccata (yew), root-balled hedging, 60 to 80 cm", "Root ball", "14.80"),
    ("BW-1690", "Viburnum tinus 'Greyhollow' (laurustinus)", "5 L", "21.00"),
]
# ==== END CONTENT ====

NAVY, STRIPE, RULE = HexColor("#1F3B57"), HexColor("#EDF1F5"), HexColor("#B8C3CD")
# Cells are Paragraphs: they wrap, and ignore the table's FONT, TEXTCOLOR and ALIGN.
CELL = ParagraphStyle("cell", fontName="Helvetica", fontSize=9, leading=11.5)
HEAD = ParagraphStyle("head", CELL, fontName="Helvetica-Bold", textColor=white)
TEXT = ParagraphStyle("text", CELL, fontSize=10, leading=14, spaceBefore=4)
BIG = ParagraphStyle("big", TEXT, fontName="Helvetica-Bold", fontSize=15, leading=20, textColor=NAVY)
GRID = [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, STRIPE]),
        ("LINEBELOW", (0, 1), (-1, -1), 0.25, RULE), ("BOX", (0, 0), (-1, -1), 0.6, NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]


def right(style):
    return ParagraphStyle(style.name + "-right", style, alignment=TA_RIGHT)


def cell(text, style):
    # Paragraph parses markup: an unescaped "<" or "&" raises or loses text.
    return Paragraph(escape(str(text)), style)


def render(path):
    # invariant=1: byte-identical reruns.
    doc = SimpleDocTemplate(path, pagesize=PAGE_SIZE, title=TITLE, invariant=1)
    frame = doc.width - 12  # 6 pt frame padding each side: 456 pt on Letter
    # Platypus checks only heights: a table too wide runs off the page silently.
    if len(COL_WIDTHS) != len(COLUMNS) or sum(COL_WIDTHS) > frame:
        raise ValueError(f"Need {len(COLUMNS)} widths totalling at most {frame:.0f} pt")
    if not set(RIGHT_ALIGNED) <= set(COLUMNS):
        raise ValueError(f"RIGHT_ALIGNED names a column that COLUMNS lacks: {RIGHT_ALIGNED}")
    head = [right(HEAD) if h in RIGHT_ALIGNED else HEAD for h in COLUMNS]
    body = [right(CELL) if h in RIGHT_ALIGNED else CELL for h in COLUMNS]
    rows = [[cell(h, s) for h, s in zip(COLUMNS, head)]]
    for n, row in enumerate(ROWS, 1):
        # reportlab pads a short row with blanks, and zip() drops extra values.
        if len(row) != len(COLUMNS):
            raise ValueError(f"Row {n} {row!r} has {len(row)} values for {len(COLUMNS)} columns")
        rows.append([cell(v, s) for v, s in zip(row, body)])
    doc.build([cell(HEADING, BIG), Paragraph(f"<b>{escape(TITLE)}</b>", TEXT), cell(INFO, TEXT),
               Table(rows, colWidths=COL_WIDTHS, repeatRows=1, hAlign="LEFT", style=GRID, spaceBefore=10)])


PART = str(Path(OUT).with_name(f".{Path(OUT).stem}.part{Path(OUT).suffix}"))
try:
    render(PART)
    os.replace(PART, OUT)
finally:
    Path(PART).unlink(missing_ok=True)
print(f"wrote {OUT}")
PYEOF
```

A table too wide for the page runs off it silently, so the widths are checked against the 456 pt Letter frame, and a row with the wrong number of values is refused. Use `landscape(letter)` when the columns cannot fit, `A4` for A4.

### Word Documents (DOCX)

**If `example-skills:docx` skill is available:**
```
Use the /docx skill to create a Word document with the following content:
[Describe the document content, structure, and formatting]
Save to: <output_dir>/inputs/<filename>.docx
```

**If skill is NOT available**, create using Python (see [Python Execution Reference](../shared/python-execution.md)):
```bash
uv run --with python-docx python << 'PYEOF'
from docx import Document

doc = Document()
doc.add_heading('Test Document', 0)
doc.add_paragraph('This is synthetic test content for method testing.')
# Add more content as needed
doc.save('<output_dir>/inputs/test_document.docx')
PYEOF
```

### Spreadsheets (XLSX)

**If `example-skills:xlsx` skill is available:**
```
Use the /xlsx skill to create a spreadsheet with the following data:
[Describe columns, rows, and sample data]
Save to: <output_dir>/inputs/<filename>.xlsx
```

**If skill is NOT available**, create using Python (see [Python Execution Reference](../shared/python-execution.md)):
```bash
uv run --with openpyxl python << 'PYEOF'
from openpyxl import Workbook

wb = Workbook()
ws = wb.active
ws['A1'] = 'Column1'
ws['B1'] = 'Column2'
ws['A2'] = 'Value1'
ws['B2'] = 'Value2'
wb.save('<output_dir>/inputs/test_spreadsheet.xlsx')
PYEOF
```

---

**Fallback Strategy:**
1. For PDFs: use `reportlab` via pipelex's Python (`"$(uv tool dir)/pipelex/bin/python"`)
2. For DOCX/XLSX: use the `/docx` or `/xlsx` skill, or `uv run --with <package> python`
3. As last resort, ask user to provide test files

---

## Validate & Run

After assembling the inputs, confirm readiness:

> Inputs are ready. `inputs.json` has been saved with real values — no placeholders remain.

Then offer to run:

```bash
# Dry run with the prepared inputs (directory mode: the run loads the folder as its library,
# starts at the method's entry pipe and reads the folder's inputs.json)
mthds-agent run bundle <bundle-dir>/ --dry-run

# Full run (uses actual AI/extraction models)
mthds-agent run bundle <bundle-dir>/
```

A folder run starts at the pipe `--pipe` names, else at the method's entry pipe, as `/mthds-run` describes: when the inputs were prepared for a pipe named with `--pipe`, pass the same `--pipe` to the run.

A dry run executes on this machine: where runs execute on the hosted Pipelex API by default, it is refused with an error saying `--dry-run` only applies to a run on this machine, and adding `--local` fixes it.

---

## Native Concept Content Structures

### Text
```json
{"text": "The actual text content"}
```

### Number
```json
{"number": 42}
```

### YesNo
```json
{"yes_no": true}
```

### Date
```json
{"date": "2026-07-08", "time": null}
```

### Date with time
```json
{"date": "2026-07-08", "time": "15:40:00+02:00"}
```

### Time
```json
{"time": "15:40:00+02:00"}
```

### Image
```json
{
  "url": "inputs/image.jpg",
  "caption": "Optional description",
  "mime_type": "image/jpeg"
}
```

### Document
```json
{
  "url": "inputs/document.pdf",
  "mime_type": "application/pdf"
}
```

### Audio
```json
{
  "url": "inputs/recording.mp3",
  "mime_type": "audio/mpeg",
  "title": "Optional title",
  "duration_seconds": 754.2
}
```

### Document (Web Page)
```json
{
  "url": "https://example.com/article",
  "mime_type": "text/html"
}
```

### TextAndImages
```json
{
  "text": {"text": "Main text content"},
  "images": [
    {"url": "inputs/img1.png", "caption": "Figure 1"}
  ]
}
```

### Page
```json
{
  "text_and_images": {
    "text": {"text": "Page content..."},
    "images": []
  },
  "page_view": null
}
```

### JSON
```json
{"json_obj": {"key": "value", "nested": {"data": 123}}}
```

---

## Complete Examples

### Example 1: Template for a Haiku writer

**Method**: Haiku pipeline expecting `theme: Text`

```bash
mthds-agent inputs bundle mthds-wip/pipeline_01/bundle.mthds -L mthds-wip/pipeline_01/ --explicit
```

Save the `inputs` from the output directly to `mthds-wip/pipeline_01/inputs.json`.

### Example 2: Synthetic data for an image analysis pipeline

**Method**: Image analyzer expecting `image: Image` and `analysis_prompt: Text`

1. Get schema, identify needs: test photograph + instruction text
2. Generate image via `synthesize_image.mthds` with category `photograph`
3. Write analysis prompt text matching the method context
4. Assemble:
```json
{
  "image": {
    "concept": "native.Image",
    "content": {
      "url": "inputs/city_street.jpg",
      "mime_type": "image/jpeg"
    }
  },
  "analysis_prompt": {
    "concept": "native.Text",
    "content": {
      "text": "Analyze this street scene. Count visible people and describe the atmosphere."
    }
  }
}
```

### Example 3: User-provided invoice PDF

**Method**: Invoice processor expecting `invoice: Document` and `instructions: Text`

User says: "Use my file `~/documents/invoice_march.pdf`"

1. Get schema: needs `invoice` (Document) + `instructions` (Text)
2. Inventory: user provided `invoice_march.pdf` (PDF = Document type)
3. Match: `invoice_march.pdf` maps to `invoice` input (name similarity + type match)
4. Copy: `cp ~/documents/invoice_march.pdf <output_dir>/inputs/invoice.pdf`
5. Unfilled: `instructions` has no user file. Generate synthetic text: "Extract all line items, totals, and vendor information from this invoice."
6. Assemble:
```json
{
  "invoice": {
    "concept": "native.Document",
    "content": {
      "url": "inputs/invoice.pdf",
      "mime_type": "application/pdf"
    }
  },
  "instructions": {
    "concept": "native.Text",
    "content": {
      "text": "Extract all line items, totals, and vendor information from this invoice."
    }
  }
}
```

### Example 4: Folder of images for batch processing

**Method**: Batch image captioner expecting `images: Image[]`

User says: "Use the photos in `./product-photos/`"

1. Get schema: needs `images` (Image[])
2. Expand folder: `./product-photos/` contains `shoe.jpg`, `hat.png`, `bag.jpg`
3. Copy all to `<output_dir>/inputs/`
4. Assemble:
```json
{
  "images": {
    "concept": "native.Image",
    "content": [
      {"url": "inputs/shoe.jpg", "mime_type": "image/jpeg"},
      {"url": "inputs/hat.png", "mime_type": "image/png"},
      {"url": "inputs/bag.jpg", "mime_type": "image/jpeg"}
    ]
  }
}
```

---

## Reference

- [Error Handling](../shared/error-handling.md) — read when CLI returns an error to determine recovery
- [MTHDS Agent Guide](../shared/mthds-agent-guide.md) — read for CLI command syntax or output format details
- [MTHDS Language Reference](../shared/mthds-reference.md) — read for concept definitions and syntax
- [Native Content Types](../shared/native-content-types.md) — read for the full attribute reference of each native content type when assembling input JSON
