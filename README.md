# Quanta Studio

**Quantum Programming IDE** — a local, browser-based workspace for writing, compiling, simulating, debugging, and drawing quantum programs in **OpenQASM 3** and **Quanta**.

Open [http://127.0.0.1:5010/home](http://127.0.0.1:5010/home) after starting the server. No cloud account and no quantum hardware are required. Simulation runs on your machine with Qiskit Aer.

**Version 1.2.1** · December 2026 · [Sayid Bajrai Abdul Nasir](https://github.com/SayidBajrai/Quantum_Programming_IDE)

## Table of contents

- [Screenshots](#screenshots)
- [What you can do](#what-you-can-do)
- [IDE shell](#ide-shell)
  - [Compiler activity bar](#compiler-activity-bar)
  - [Editor workspace](#editor-workspace)
  - [Keyboard shortcuts](#keyboard-shortcuts)
- [Home](#home)
- [Compiler](#compiler)
  - [Editing](#editing)
  - [Live circuit diagram](#live-circuit-diagram)
  - [Running a simulation](#running-a-simulation)
  - [Quantum Lab and Analyze](#quantum-lab-and-analyze)
  - [Quanta](#quanta)
- [Circuit Builder](#circuit-builder)
- [Languages](#languages)
  - [OpenQASM 3](#openqasm-3)
  - [Quanta](#quanta-1)
- [Simulation model](#simulation-model)
  - [Aer methods](#aer-methods)
  - [Noise](#noise)
  - [Metrics](#metrics)
- [Examples](#examples)
- [Files](#files)
- [Installation](#installation)
  - [Requirements](#requirements)
  - [Windows setup](#windows-setup)
  - [Manual setup](#manual-setup)
  - [Frontend (TypeScript)](#frontend-typescript)
  - [Tests](#tests)
  - [Standalone executable](#standalone-executable)
- [API reference](#api-reference)
  - [Pages](#pages)
  - [`POST /compile`](#post-compile)
  - [`POST /analyze`](#post-analyze)
  - [`POST /circuit-diagram`](#post-circuit-diagram)
  - [`POST /download-circuit`](#post-download-circuit)
  - [Quanta helpers](#quanta-helpers)
  - [Saved programs](#saved-programs)
  - [`POST /window-control`](#post-window-control)
- [Architecture](#architecture)
- [Repository layout](#repository-layout)
- [Dependencies](#dependencies)
- [Limitations](#limitations)
- [Research and teaching](#research-and-teaching)
- [Contributing](#contributing)
- [License](#license)
- [Citation](#citation)
- [Acknowledgments](#acknowledgments)
- [References](#references)
- [Version history](#version-history)
- [Contact](#contact)

## Screenshots

Captured from Quanta Studio 1.2.1 in the dark theme at a 1440×900 desktop viewport.

**Home.** The hero, quick-start destinations, environment strip, launch cards, and capabilities.

![Quanta Studio home page](resources/home.png)

**Compiler.** `bell.qasm` in the Monaco editor, with a live circuit diagram of the Bell pair.

![Quanta Studio compiler with the Bell circuit](resources/compiler.png)

**Simulation results.** The same Bell program after **Run**: metric cards, a histogram of `|00⟩` and `|11⟩`, and a counts table with Dirac notation.

![Quanta Studio simulation results for the Bell state](resources/results.png)

**Circuit Builder.** Gate palette open, Bell-pair template on the canvas, and generated QASM on the right.

![Quanta Studio circuit builder](resources/circuit.png)

## What you can do

| Workspace | What it is for |
|-----------|----------------|
| [Home](#home) (`/home`) | Start a session, open a curated example, or jump into the compiler or circuit builder |
| [Compiler](#compiler) (`/compiler`) | Edit OpenQASM 3 or Quanta, preview the circuit, simulate, debug, and inspect metrics |
| [Circuit Builder](#circuit-builder) (`/circuit`) | Drag gates onto a canvas and generate OpenQASM 3 as you go |

Everything shares the title bar, activity bar, status bar, and dark/light theme. The Compiler and Circuit Builder add a sidebar, while Home is a full-width dashboard.

## IDE shell

The activity bar is the narrow strip on the left. On Home it navigates between Home, Compiler, and Circuit Builder. On the Compiler and Circuit Builder, its top button collapses and expands the sidebar (`Ctrl+B`), and clicking the active panel button again also collapses it.

### Compiler activity bar

| Button | Opens |
|--------|--------|
| Workspace | Links to Home, the Quantum IDE, and the Circuit Builder |
| Explorer | Example gallery and saved programs, grouped into folders |
| Search | Find text in the active program (`Ctrl+Shift+F`) |
| Quantum Lab | Shots, seed, Aer method, transpiler level, noise, and circuit metrics |
| Reference | Links to OpenQASM, Qiskit, the feature tour, and the circuit builder, plus the shortcut list |
| Settings | Editor and workspace preferences stored in the browser |

The title bar has **File**, **Edit**, **View**, **Run**, and **Help** menus, a command field (`Ctrl+K` / `Ctrl+Shift+P`), quick open (`Ctrl+P`), the theme toggle, and window controls. On Windows, `start_app.bat` opens a chromeless app window: drag the title bar to move it, drag any edge or corner to resize, double-click the title bar to maximise (or restore when already maximised), and use the minimise, maximise, and close buttons. The page talks to the local server, which drives that window through the Win32 API. Those actions only apply to the app window whose title matches the page, and only for requests from `127.0.0.1`.

### Editor workspace

- **Tabs.** Each open program is a tab. A dot marks unsaved edits. Double-click empty tab-strip space to start a new program.
- **Command palette.** `Ctrl+Shift+P` or the title-bar search field. Run, debug, analyze, save, switch panels, export a PNG, or jump to another page.
- **Quick open.** `Ctrl+P` lists examples and saved programs.
- **Problems.** Monaco markers for the active buffer. `Ctrl+J` shows or hides the bottom panel.
- **Run log.** Recent run, debug, and analyze outcomes.
- **Status bar.** Workspace name, problem count, language, Aer method, shot count, cursor position, and version.
- **Toasts.** Short confirmations for save, run, and analyze.
- **Theme.** Dark and light. The choice is stored in `localStorage` and applied to the shell and to Monaco.

### Keyboard shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Enter` or `F5` | Run the active program |
| `Ctrl+Shift+Enter` | Debug a Quanta program (statevector `Print` output) |
| `Ctrl+S` | Save the active program. The first save asks for a name; later saves write that file |
| `Ctrl+Shift+S` | Save as |
| `Ctrl+N` | New program |
| `Ctrl+O` | Open a local `.qasm`, `.qasm3`, or `.qta` file |
| `Ctrl+P` | Quick open |
| `Ctrl+Shift+P` or `Ctrl+K` | Command palette |
| `Ctrl+B` | Toggle the sidebar |
| `Ctrl+J` | Toggle the bottom panel |
| `Ctrl+Shift+E` | Explorer |
| `Ctrl+Shift+F` | Search |
| `F1` | Command palette (shortcut reference lives in the Reference panel) |

On macOS the same chords use `Cmd` where Monaco binds `CtrlCmd`.

## Home

`/home` is the session start page.

- **Hero.** Opens the compiler, starts the feature tour (`START_HERE.qta` with debug on), or opens the circuit builder.
- **Quick start.** Six destinations: the guided tour, Bell state in OpenQASM 3, debug visualizers, Bloch sphere, structured QASM, and the visual circuit builder.
- **Environment.** A compact strip showing the language pair, AerSimulator backend, seven methods, 19 examples, and version.
- **Launch cards.** Bell state in OpenQASM 3, Quanta debug visualizers, and the visual builder.
- **Capabilities.** Editor, reproducible simulation, diagrams, debug visualizers, metrics, and the workspace flow.
- **Feature tour.** Each card deep-links into the compiler with an example, language, and tab already chosen.

## Compiler

`/compiler` is the programming surface.

### Editing

- Monaco Editor with separate OpenQASM 3 and Quanta grammars, themes, and error squiggles.
- Themes are loaded from [`config.json`](config.json) through `GET /config.json`. Each language has dark and light token colors. Edit that file to recolor the editor without changing application code.
- The language selector switches between **OpenQASM 3** and **Quanta**. New files take the matching extension (`.qasm` or `.qta`).
- Drag a `.qasm`, `.qasm3`, or `.qta` file onto the editor to open it in a tab.
- The right pane has **Circuit Diagram**, **Generated QASM** (Quanta), **Debug** (Quanta), and **Simulation Results**.

### Live circuit diagram

The diagram updates as you type. Standard gates, measurements, and user functions are color-coded to match the editor. If SVG rendering fails, the pane falls back to a text diagram. Scroll to zoom; hold the right mouse button to pan (double-click resets). **Export PNG** downloads a high-resolution Pillow rendering (`POST /download-circuit`). **Refresh** forces a redraw.

### Running a simulation

1. Open or write a program that measures qubits.
2. Set shots (1–100,000, default 1,024), an optional integer seed, an Aer method, a transpiler optimization level (0–3), and a noise probability (0–0.5). The same controls sit in the results toolbar and in **Quantum Lab**.
3. Click **Run**, or press `Ctrl+Enter`.

The results pane shows:

- Success or the compiler/simulator error
- Metric cards: qubits, depth, size, gate count, two-qubit gates, three-qubit gates, measurements, parameters
- A histogram of bitstrings
- A table of state, Dirac notation (`|00⟩`, `|11⟩`, …), count, and probability

A blank seed uses Aer’s nondeterministic sampling. The same seed, method, optimization level, and noise value reproduce a run. Unbound OpenQASM parameters are assigned `π/2` before transpilation so parameterized demos can still execute.

### Quantum Lab and Analyze

**Analyze** (`POST /analyze`) parses the program and returns metrics without shooting the circuit. The Quantum Lab sidebar shows qubits, depth, gate count, two-qubit count, and a chip for each operation name.

### Quanta

Quanta (`quanta-lang` 0.1.20 or newer) is a higher-level language that compiles to OpenQASM 3. Use double-quoted f-strings: `Print(f"{q}")`, not single quotes.

- **Generated QASM.** Flat output, structured output that keeps `gate` definitions, or a side-by-side compare. Compile statistics (flat versus structured size) come from `POST /compile-stats`.
- **Debug.** `Ctrl+Shift+Enter` runs the statevector simulator and returns `Print()` output (`POST /debug-prints`). A live-debug toggle reruns after you pause typing.
- **Visualizers.** Underlined debug blocks can be hovered or pinned:
  - `:prob` probability bars
  - `:summary` and `:sym` symbolic state
  - `:circuit` circuit trace
  - `:density` density-matrix heatmap
  - `:amplitudes` amplitude list
  - `:bloch` Bloch sphere (hover preview, click to pin a draggable window with θ/φ when they are nonzero)
  - fidelity blocks
- **Documentation.** Typing `///` above a `func` or `gate` inserts a documentation template. Untyped function parameters default to `var`. Hover and signature help read those comments and the built-in catalog (`QAdd`, `Print`, `Grover`, and the rest).
- **Function browser.** Explorer lists built-ins by category and user functions discovered in the buffer.

```quanta
qbit[2] q
bit[2] c

gate Bellgate(a, b) {
    H(a)
    CNot(a, b)
}

Bellgate(q[0], q[1])
Measure(q, c)
Print(c)
```

## Circuit Builder

`/circuit` is a visual editor that emits OpenQASM 3.

The activity bar has **Workspace**, **Gate Palette**, and **Reference**. The palette is searchable from the title bar (`Ctrl+K` filters gates and templates).

| Group | Gates |
|-------|--------|
| Single qubit | H, X, Y, Z, S, T, RX(θ), RY(θ), RZ(θ), M |
| Multi qubit | CX, CY, CZ, SWAP |
| Templates | Bell pair, GHZ (3), QFT (3) |

- Drop a gate on a qubit wire. Multi-qubit gates use the neighboring wires.
- Drag a placed gate to another column. Parameterized gates keep their angle when moved.
- Drag a gate into the red **DELETE** zone on the left to remove it.
- The tabs action row has **− Qubit** / **+ Qubit**, **Clear**, **Save**, and **Run**. Breadcrumbs sit above the canvas.
- Scroll the canvas to zoom; hold the right mouse button to pan (double-click resets the view).
- **Generated QASM Code** shows the OpenQASM 3 the canvas produced, in a read-only Monaco editor. Copy or download that source, or save it into `Saved/`.
- **Run** simulates the generated program and shows the same histogram, Dirac table, and counts as the compiler.

## Languages

### OpenQASM 3

Handled by `qiskit-qasm3-import`, with a direct circuit builder for constructs that path supports and a QASM 2 fallback for simpler programs.

- `qubit[n]` and `bit[n]` registers
- `include "stdgates.inc"`
- Standard gates: H, X, Y, Z, S, SDG, T, TDG, RX, RY, RZ, P, U, ID, CX, CY, CZ, CH, SWAP, CCX, CSWAP
- `measure q -> c` and indexed measurements
- `for` loops expanded by substituting the loop variable
- `if` / `else` recognized. Static circuit building cannot execute branches that depend on measured bits; the importer accepts the forms it supports (for example `if (c[0])` rather than `if (c[0] == 1)`)
- `gate` definitions, `input` parameters, aliases, and `while` in examples such as `openqasm3_features.qasm`, subject to the importer

```openqasm
OPENQASM 3;
include "stdgates.inc";
qubit[2] q;
bit[2] c;
h q[0];
cx q[0], q[1];
measure q -> c;
```

### Quanta

Registers (`qbit`, `bit`, `qint`), `gate` and `func`, `ctrl @` and `inv @`, classical `int` arithmetic, and algorithm macros such as `QFT`, `Grover`, and `QAdd`. The compiler calls `quanta.run()` for shot results and the statevector debugger for `Print` output.

## Simulation model

`compile_and_simulate()` in `backend/compiler/executor.py`:

1. Parse Quanta or OpenQASM 3 into a Qiskit `QuantumCircuit`.
2. Reject programs with no measurements.
3. Bind leftover parameters to `π/2`.
4. Build an `AerSimulator` with the chosen method and optional `seed_simulator`.
5. Attach a noise model when the noise probability is greater than zero.
6. Transpile at optimization level 0, 1, 2, or 3.
7. Return counts, qubit count, shots, circuit metrics, and backend metadata.

### Aer methods

`automatic`, `statevector`, `density_matrix`, `stabilizer`, `matrix_product_state`, `extended_stabilizer`, `tensor_network`.

An unknown method is rejected by `POST /compile` with HTTP 400.

### Noise

`noise_level` is the single-qubit depolarizing probability, clamped to `[0, 0.5]`. Zero disables the model.

| Channel | Probability |
|---------|----------------|
| One-qubit gates | `p` |
| Two-qubit gates | `min(3p, 0.5)` |
| Three-qubit gates | `min(4.5p, 0.5)` |
| Readout bit flip | `p` on each outcome |

This is a first-order NISQ-style model, not a device calibration.

### Metrics

`describe_circuit()` reports:

| Field | Meaning |
|-------|---------|
| `qubits`, `classical_bits` | Register sizes |
| `depth` | Qiskit circuit depth |
| `size` | Qiskit circuit size |
| `gate_count` | Operations excluding measure, reset, and barrier |
| `two_qubit_gates`, `three_qubit_gates` | Counts by arity |
| `measurements` | Measure operations |
| `parameters` | Unbound parameters before the simulator binds them |
| `gates` | Map of operation name to count |

## Examples

Nineteen programs ship in `frontend/static/Saved/` and appear in the Explorer gallery. Open one from Home, from quick open, or with a URL:

`/compiler?example=bell.qasm&lang=openqasm3`

`/compiler?example=START_HERE.qta&lang=quanta&tab=debug&debug=1`

| Category | OpenQASM 3 | Quanta |
|----------|------------|--------|
| Start | — | `START_HERE.qta` |
| Basics | `bell.qasm`, `superposition.qasm`, `ghz.qasm`, `phase_demo.qasm` | `Bell Quanta.qta`, `superposition.qta`, `ghz.qta`, `doc_gate.qta`, `ctrl_inv_demo.qta`, `structured_qasm.qta` |
| Algorithms | `teleportation.qasm` | `grover.qta`, `qft.qta` |
| Debug | — | `debug_formats.qta`, `bloch_sphere.qta`, `fidelity_demo.qta` |
| Arithmetic | — | `qint_arithmetic.qta` |
| Advanced | `openqasm3_features.qasm` | — |

`example1.qasm` is an extra file in the same folder. It is not one of the 19 gallery entries, but it is still listed with other saved programs.

## Files

Saved programs live in `frontend/static/Saved/` while you run from source. A PyInstaller build stores them in a `Saved` folder next to the executable, not in a temporary extract directory.

- **Save / Save as.** Writes `.qasm` or `.qta`. If the name exists, the API returns HTTP 409 unless `overwrite` is true.
- **Rename and delete.** Explorer actions with confirmation on delete.
- **Download.** Exports the buffer to your machine.
- **Open local file.** `Ctrl+O` or a drop. The file is copied into a new editor tab; it is not saved into `Saved/` until you save.

Path checks reject `..`, absolute paths, and empty names so file operations stay inside the Saved directory.

## Installation

### Requirements

| Tool | Needed for |
|------|------------|
| Python 3.10+ and pip | Backend, simulation, and packaging |
| **Node.js 18+** and npm | Compiling `frontend/src` TypeScript → `frontend/static/js` |
| Chrome, Edge, Firefox, or Safari | Browser UI when not using the desktop shell |
| Windows 10/11 | `setup.bat`, `start.bat`, `start_app.bat`, `compile.bat`, `compile_app.bat` |

On Linux or macOS, use the [manual setup](#manual-setup) steps. Tailwind CSS is vendored as `frontend/static/js/tailwind.min.js`. **Monaco Editor 0.45** loads from jsDelivr, so the editor needs network access the first time (or a warm browser cache). Application UI code is TypeScript only; generated `.js` files are gitignored and rebuilt on setup/start.

### Windows setup

```batch
setup.bat
start.bat
```

`setup.bat` creates `.venv`, installs `backend/requirements.txt`, runs `npm` install when needed, and builds the frontend from TypeScript. `start.bat` rebuilds the frontend if sources are missing or stale, then serves the app at [http://127.0.0.1:5010](http://127.0.0.1:5010).

`start_app.bat` is the desktop launcher. It builds the frontend if needed, starts the same server, opens a borderless app window, shows a splash screen, and stops the server when that window closes. A second launch focuses the existing window. It also registers a **Quanta Studio** shortcut in the Start menu and shows a notification-area icon for the running window, both using `resources/quanta.ico`.

### Manual setup

```bash
python -m venv .venv
```

```bash
# Windows
.venv\Scripts\activate

# Linux or macOS
source .venv/bin/activate
```

```bash
pip install -r backend/requirements.txt
npm install
python scripts/ensure_frontend.py --force
cd backend
python app.py
```

Flask listens on `0.0.0.0:5010` with the debugger enabled when you launch `app.py` directly. Importing the app also rebuilds stale frontend assets when Node.js is available.

### Frontend (TypeScript)

Edit sources under `frontend/src/`. Do not hand-edit generated files in `frontend/static/js/` (except the vendored `tailwind.min.js`).

| Command | Purpose |
|---------|---------|
| `python scripts/ensure_frontend.py` | Build only when outputs are missing or older than the TypeScript sources |
| `python scripts/ensure_frontend.py --force` | Always rebuild |
| `npm run build:ts` | esbuild compile (`frontend/src` → `frontend/static/js`) |
| `npm run watch:ts` | Rebuild on change (with source maps) |
| `npm run typecheck` | `tsc --noEmit` |

`setup.bat`, `start.bat`, `start_app.bat`, `compile.bat`, `compile_app.bat`, `testcase.bat`, and `backend/app.py` all call `scripts/ensure_frontend.py`. Classic `<script>` tags in the HTML templates still load `.js` from `frontend/static/js/`; that folder is produced by the build, not checked into git.

| Source (`frontend/src`) | Loaded on |
|-------------------------|-----------|
| `app.ts` | Home, Compiler, Circuit Builder |
| `ide-shell.ts` | Compiler |
| `circuit-builder.ts` | Circuit Builder |
| `circuit-viewport.ts` | Compiler, Circuit Builder |
| `window-controls.ts` | Home, Compiler, Circuit Builder |
| `quanta-intellisense.ts`, `quanta-doc-template.ts`, `quanta-snippets.ts`, `quanta-symbol-convert.ts` | Compiler (Quanta) |
| `debug-visualizers.ts`, `bloch-sphere.ts` | Compiler (debug) |
| `global.d.ts` | Ambient Monaco / `window` typings (not emitted) |

### Tests

From the repository root:

```batch
testcase.bat
```

The script builds the frontend if needed, starts Flask if it is not already up, runs `test case/test_api.py`, installs Playwright on the first run, runs `test case/test_ui.mjs`, and then stops a server it started. See [`test case/README.md`](test%20case/README.md) to run the stages separately.

### Standalone executable

Packaging runs a TypeScript frontend build first, then embeds the generated `frontend/static/js` into the executable. People who only run the `.exe` do **not** need Node.js.

**Desktop app (like `start_app.bat`):**

```batch
compile_app.bat
```

That builds `dist/QuantaStudio.exe`, which uses the same desktop shell as `start_app.bat` (`desktop/start_app.ps1`): splash screen, tray icon, Start menu shortcut, borderless WebView2 window, and a local Flask server started as `QuantaStudio.exe --server`. Ship `dist/config.json` and `dist/resources/quanta.ico` beside the exe. Requires the [Microsoft Edge WebView2 runtime](https://developer.microsoft.com/microsoft-edge/webview2/) on the target PC.

**Console server only:**

```batch
compile.bat
```

That installs PyInstaller if needed, builds the frontend, cleans the previous build, and runs `QuantumIDE.spec` with `resources/quanta.ico` embedded as the executable icon. The result is `dist/QuantumIDE.exe` (plus `dist/resources/quanta.ico` for shortcuts). Double-click the exe. The UI is at `http://127.0.0.1:5010`, and saved files sit beside the executable.

```batch
python scripts/ensure_frontend.py --force
pyinstaller QuantumIDE.spec
```

## API reference

All JSON endpoints accept and return `application/json` unless noted. Errors use `{"success": false, "error": "..."}` except `/check-quanta`, which uses `valid`.

### Pages

| Method | Path | Response |
|--------|------|----------|
| `GET` | `/` | Redirects to `/home` |
| `GET` | `/home` | Home dashboard |
| `GET` | `/compiler` | Compiler. Query: `example`, `lang` (`openqasm3` or `quanta`), `tab`, `debug=1` |
| `GET` | `/circuit` | Circuit builder |
| `GET` | `/config.json` | Monaco theme file. `404` with `{"error": "config.json not found"}` if it is missing |

### `POST /compile`

Compile and simulate.

```json
{
  "code": "OPENQASM 3; include \"stdgates.inc\"; qubit[1] q; bit[1] c; h q[0]; measure q -> c;",
  "shots": 1024,
  "language": "openqasm3",
  "seed": 7,
  "method": "automatic",
  "optimization_level": 1,
  "noise_level": 0.0
}
```

| Field | Required | Notes |
|-------|----------|--------|
| `code` | yes | OpenQASM 3 or Quanta source |
| `language` | no | `openqasm3` (default) or `quanta` |
| `shots` | no | Integer clamped to 1–100,000. Default 1,024. Bad values fall back to 1,024 |
| `seed` | no | Integer, or omit / `""` / `"null"` for a random run |
| `method` | no | One of the seven Aer methods. Default `automatic` |
| `optimization_level` | no | Integer 0–3. Default 1 |
| `noise_level` | no | Float 0–0.5. Default 0 |

```json
{
  "success": true,
  "counts": {"0": 498, "1": 526},
  "qubits": 1,
  "shots": 1024,
  "metrics": {
    "qubits": 1,
    "classical_bits": 1,
    "depth": 2,
    "size": 2,
    "gate_count": 1,
    "two_qubit_gates": 0,
    "three_qubit_gates": 0,
    "measurements": 1,
    "parameters": 0,
    "gates": {"h": 1, "measure": 1}
  },
  "backend": {
    "name": "AerSimulator",
    "kind": "local-simulator",
    "method": "automatic",
    "shots": 1024,
    "seed": 7,
    "optimization_level": 1,
    "noise_level": 0.0
  }
}
```

`400` is a compilation or validation error. `500` is a simulation or unexpected failure. Unexpected failures also include a `traceback` string.

### `POST /analyze`

Metrics only. Body: `{"code": "...", "language": "openqasm3"}`. Success: `{"success": true, "metrics": { ... }}`. The circuit is not executed.

### `POST /circuit-diagram`

Body: `{"code": "OPENQASM 3; ...", "language": "openqasm3"}`.

Success is either `{"success": true, "svg": "<svg>...</svg>"}` or `{"success": true, "text": "...", "format": "text"}`.

### `POST /download-circuit`

Body: `{"code": "...", "language": "openqasm3"}`.

Success is `image/png` with `Content-Disposition: attachment`. The filename includes the font that was used, for example `circuit_DejaVuSansMono.png` or `circuit_Consolas.png`. Rendering uses Pillow at 2× scale, `fold=-1` so the diagram is not wrapped, and a font fallback chain (DejaVu Sans Mono, Consolas, Courier New, Liberation Mono, Menlo, Courier).

### Quanta helpers

| Method | Path | Body | Success |
|--------|------|------|---------|
| `POST` | `/compile-to-qasm` | `code`, optional `keep_structure`, optional `include_both` | `qasm`, or `qasm_flat` and `qasm_structured` when `include_both` is true |
| `POST` | `/compile-stats` | `code` | `stats` comparing flat and structured compiles |
| `POST` | `/check-quanta` | `code` | `{"valid": true}` or `400` with `valid`, `error`, `line`, `column` |
| `POST` | `/debug-prints` | `code` | Structured statevector `Print` output for the visualizers |
| `GET` | `/list-functions` | Query `category` optional | `{success, functions}` built-in docs |
| `POST` | `/list-user-functions` | `source` | User `gate` / `func` docs parsed from `///` comments |
| `POST` | `/function-docs` | `name` optional, `source` optional | Hover documentation. Omit `name` for the full built-in set |
| `GET` | `/quanta-version` | — | Installed `quanta-lang` version |

### Saved programs

| Method | Path | Body | Notes |
|--------|------|------|--------|
| `GET` | `/saved-files` | — | `{success, files: [{filename, name}]}` |
| `POST` | `/save-file` | `filename`, `code`, `overwrite` | `409` and `exists: true` when the file is already there and `overwrite` is false |
| `POST` | `/check-file-exists` | `filename` | `{exists: true/false}` |
| `POST` | `/rename-file` | `oldFilename`, `newFilename` | Extension is preserved or inferred |
| `POST` | `/delete-file` | `filename` | Removes the file from Saved |

### `POST /window-control`

Local Windows app window only. Rejects any client other than `127.0.0.1` or `::1` with HTTP 403.

```json
{"action": "minimize", "title": "Quanta Studio - Quantum IDE"}
```

`action` is one of `state`, `minimize`, `maximize`, `restore`, `toggle-maximize`, `close`, `drag`, and `resize`. `drag` starts the native move loop, while `resize` takes a `direction` (`top`, `bottom`, `left`, `right`, `top-left`, `top-right`, `bottom-left`, `bottom-right`) and follows the mouse until the button is released. The server looks at the foreground window and acts only when its title equals `title` exactly, so a normal browser tab titled `… - Google Chrome` is left alone.

## Architecture

```
frontend/src/*.ts  ──esbuild──►  frontend/static/js/*.js
                                      │
browser (Home / Compiler / Circuit Builder)
    Monaco + compiled TypeScript modules
        │  REST
        ▼
Flask  backend/app.py
        │
        ├── compiler/parser.py        OpenQASM 3 and Quanta → QuantumCircuit
        ├── compiler/executor.py      compile, simulate, metrics, backend info
        ├── compiler/simulator.py     Aer, noise model, QASM 3 circuit build
        ├── compiler/quanta_helpers.py
        ├── compiler/debug_parser.py
        └── utils/window_control.py   Win32 move / resize / minimize / maximize / close
```

`scripts/ensure_frontend.py` keeps the compiled JS in sync whenever you set up, start, test, or package from source. OpenQASM 3 is not funneled through a lossy QASM 2 conversion first. `build_circuit_from_qasm3()` maps registers, expands `for` loops, records classical conditionals, and calls Qiskit gate methods. If that construction fails, the simulator tries `convert_qasm3_to_qasm2()` and `QuantumCircuit.from_qasm_str()`. Quanta prefers `quanta.run()` and then the Qiskit parser for metrics.

Custom exceptions:

- `CompilationError` — syntax, semantic errors, missing parser, bad language
- `SimulationError` — no measurements, Aer failures, empty counts

## Repository layout

```
Quantum_Programming_IDE/
├── backend/
│   ├── app.py                     # Flask app; rebuilds stale frontend on import
│   ├── requirements.txt
│   ├── compiler/
│   │   ├── parser.py
│   │   ├── executor.py
│   │   ├── simulator.py
│   │   ├── quanta_helpers.py
│   │   ├── debug_parser.py
│   │   └── validator.py
│   └── utils/
│       ├── errors.py
│       └── window_control.py
├── frontend/
│   ├── src/                       # TypeScript sources (edit these)
│   │   ├── app.ts
│   │   ├── ide-shell.ts
│   │   ├── circuit-builder.ts
│   │   ├── circuit-viewport.ts
│   │   ├── window-controls.ts
│   │   ├── quanta-intellisense.ts
│   │   ├── quanta-doc-template.ts
│   │   ├── quanta-snippets.ts
│   │   ├── quanta-symbol-convert.ts
│   │   ├── debug-visualizers.ts
│   │   ├── bloch-sphere.ts
│   │   └── global.d.ts
│   ├── templates/
│   │   ├── home.html
│   │   ├── compiler.html
│   │   ├── circuit.html
│   │   └── index.html
│   └── static/
│       ├── css/
│       │   ├── styles.css
│       │   └── ide.css
│       ├── js/                    # generated at build/start (gitignored except tailwind)
│       │   └── tailwind.min.js
│       ├── Saved/                 # examples and user programs
│       ├── favicon.ico
│       └── favicon.svg
├── resources/
│   ├── quanta.ico
│   └── *.png
├── config.json
├── package.json                   # TypeScript / esbuild toolchain
├── package-lock.json
├── tsconfig.json
├── scripts/
│   ├── build-ts.mjs               # esbuild: frontend/src → static/js
│   ├── ensure_frontend.py         # rebuild when TS is missing or stale
│   └── build-frontend.bat
├── desktop/
│   ├── quanta_studio.py
│   └── start_app.ps1
├── setup.bat / start.bat / start_app.bat / stop.bat
├── testcase.bat / compile.bat / compile_app.bat
├── QuantaStudio.spec / QuantumIDE.spec
├── test case/
└── README.md
```

## Dependencies

| Package | Role |
|---------|------|
| Flask 3 | HTTP API and pages |
| Qiskit ≥ 1 | Circuits and transpiler |
| Qiskit Aer ≥ 0.14 | Local simulator and noise models |
| qiskit-qasm3-import ≥ 0.6 | OpenQASM 3 parser |
| quanta-lang ≥ 0.1.20 | Quanta compiler and `quanta.run()` |
| NumPy ≥ 1.24 | Numeric support for Qiskit |
| Matplotlib ≥ 3.7 | Diagram rendering |
| Pillow ≥ 10 | PNG export |
| pylatexenc | Gate text drawing |
| PyInstaller | Optional `QuantumIDE.exe` / `QuantaStudio.exe` |
| Node.js 18+, TypeScript, esbuild | Build `frontend/src` into browser scripts |

Frontend runtime: vendored Tailwind, Monaco from jsDelivr, and application scripts compiled from TypeScript. Packaged `.exe` builds embed that compiled output, so binary users do not need Node.js.

## Limitations

- **Hardware.** Aer only. There is no IBM Quantum, Braket, or other device backend.
- **Conditionals.** Branches that depend on measurement results are not executed as dynamic circuits during static OpenQASM construction. The Qiskit importer handles the classical `if` forms it supports.
- **Circuit builder targets.** Multi-qubit gates attach to adjacent wires. You cannot pick an arbitrary target qubit from the palette.
- **Parameters in the builder.** RX, RY, and RZ keep an angle when dragged. Editing that angle after placement is limited.
- **Noise model.** One global probability, not a per-qubit calibration.
- **Window controls.** Moving and resizing by dragging the chrome, plus the minimise, maximise, and close buttons, work only in the Windows desktop launcher. A normal browser tab does not move or resize itself through `/window-control`.
- **Monaco.** Requires the CDN (or a cached copy). The rest of the UI is local once the TypeScript frontend has been built.
- **Node.js for source builds.** Cloning and running from source needs Node.js 18+ so `ensure_frontend.py` can compile the UI. Packaged executables already include the compiled scripts.
- **Scale.** The builder and the statevector debugger are for teaching and small algorithms, not for circuits with dozens of qubits.

## Research and teaching

The workspace is aimed at courses and early prototyping:

- Write a Bell, GHZ, teleportation, Grover, or QFT program and compare the histogram with the expected distribution.
- Turn on a seed and show that a second run matches.
- Raise the noise probability and watch the Bell correlations decay.
- Use **Analyze** to talk about depth and two-qubit gate count before any shots.
- Use Quanta debug formats to show a Bloch vector, a density matrix, or a symbolic state without leaving the editor.
- Build the same Bell pair from the palette and from source, and compare the generated OpenQASM.

## Contributing

Useful contributions:

- More OpenQASM 3 constructs in the direct circuit builder
- Richer circuit-builder editing (arbitrary controls, parameter popovers)
- Additional Quanta examples and tour cards
- Frontend TypeScript improvements under `frontend/src/` (run `npm run typecheck` and `npm run build:ts`)
- Tests in `test case/` for new API fields
- Documentation corrections against the running UI

Keep changes covered by `testcase.bat` when they touch parsing, simulation, or the pages. Change TypeScript sources, not generated `frontend/static/js/*.js` files.

## License

MIT License.

## Citation

```bibtex
@software{Quantum_Programming_IDE,
  title = {Quanta Studio: Quantum Programming IDE},
  author = {Sayid Bajrai Abdul Nasir},
  year = {2026},
  url = {https://github.com/SayidBajrai/Quantum_Programming_IDE},
  version = {1.2.1}
}
```

## Acknowledgments

- **Qiskit and Qiskit Aer** for circuit construction, transpilation, and simulation
- **OpenQASM 3** contributors for the language and `qiskit-qasm3-import`
- **quanta-lang** for the Quanta compiler used by the debug and QASM panes
- **Monaco Editor** for the editing surface

## References

1. Cross, A. W., Bishop, L. S., Smolin, J. A., and Gambetta, J. M. *OpenQASM 3: A broader and deeper quantum assembly language.* arXiv:2104.14722, 2021. <https://arxiv.org/abs/2104.14722>
2. IBM Quantum. *OpenQASM 3 language reference.* <https://openqasm.com/>
3. Qiskit documentation. <https://docs.quantum.ibm.com/>
4. Nation, P. D., Treinish, M., Gambetta, J. M., et al. *Dynamic circuits on IBM Quantum hardware.* arXiv:2107.03545, 2021. <https://arxiv.org/abs/2107.03545>
5. Temme, K., Bravyi, S., and Gambetta, J. M. *Error mitigation for short-depth quantum circuits.* Physical Review Letters 119, 180509, 2017. <https://arxiv.org/abs/1612.02058>

## Version history

- **v1.2.1** (2026-12-08): Desktop packaging, circuit workspace polish, and TypeScript frontend
  - Frontend application scripts moved to `frontend/src/*.ts`; esbuild + `scripts/ensure_frontend.py` generate `frontend/static/js` on setup/start/test/package
  - Compiled app JS is gitignored (vendored `tailwind.min.js` remains); Node.js 18+ required for source builds, not for packaged `.exe` users
  - `compile_app.bat` builds `QuantaStudio.exe` with the same WebView2 shell as `start_app.bat` (splash, tray, Start menu shortcut, borderless window); shared launcher in `desktop/start_app.ps1`
  - App icon `resources/quanta.ico` for the exe, Start menu, tray, and favicon; dark theme surfaces use `#151515` / `#202020` / `#252525`
  - Circuit diagram and circuit builder: scroll-wheel zoom and right-button pan
  - Circuit Builder moves qubit / clear controls into the tabs action row and places breadcrumbs above the canvas
  - README screenshots refreshed for the 1.2.1 dark UI

- **v1.2.0** (2026-12-07): Quanta Studio IDE shell and reproducible simulation
  - Unified workspace on Home, Compiler, and Circuit Builder: title bar, activity bar, sidebar panels, editor tabs, command palette, quick open, problems, run log, and status bar
  - Activity bar order puts Workspace first. Circuit Builder adds Gate Palette and Reference. The sidebar toggle sits at the top of the activity bar (`Ctrl+B`)
  - Quantum Lab: seed, seven Aer methods, transpiler levels 0–3, and a depolarizing plus readout noise model
  - `POST /analyze` for metrics without a run. Compile responses include `metrics` and `backend`
  - Desktop launcher `start_app.bat` and `POST /window-control` for the Windows app window, with title-bar dragging, live edge resizing, and double-click maximise/restore
  - Home dashboard, feature tour, and 19-example gallery

- **v1.1.6** (2026-06-07): Full Quanta 0.1.16 IDE integration batch
  - Structured debug API with visualizers for `:prob`, `:summary`, `:circuit`, `:density`, `:amplitudes`, `:sym`, and fidelity
  - Density-matrix heatmap previews, live debounced debug, compile-stats panel
  - Function browser, user `///` docs in autocomplete, f-string format snippets
  - Example gallery, circuit-builder Bell / GHZ / QFT templates, structured QASM diagrams
  - Endpoints: `/list-user-functions`, `/quanta-version`, `/compile-stats`

- **v1.1.5** (2026-06-07): Quanta debug Bloch spheres, `///` doc tooling, and IntelliSense
  - Pinnable Bloch sphere for `:bloch` output, with θ/φ arcs and a symbolic ket
  - `///` templates above `func` and `gate`
  - Hover formatting, signature help, and quanta-lang 0.1.16 structured QASM compare

- **v1.1.4** (2026-06-06): Tabbed right panel and automated tests
  - Circuit Diagram / Generated QASM and Simulation Results tabs
  - `test case/` API tests, Playwright UI tests, and `testcase.bat`

- **v1.1.3** (2026-01-21): Circuit builder dragging and themes
  - Independent control and target dragging for multi-qubit gates
  - Delete zone, dark/light mode on Home and Circuit Builder

- **v1.1.2** (2026-01-18): High-resolution circuit PNG export with Pillow

- **v1.1.1** (2026-01-17): `config.json` Monaco themes and Quanta error messages

- **v1.1.0** (2026-01-17): Visual circuit builder at `/circuit`

- **v1.0.3** (2026-01-16): Home page, dedicated compiler page, PNG diagrams

- **v1.0.2** (2026-01-16): Syntax highlighting and color-matched circuit diagrams

- **v1.0.1** (2026-01-15): Monaco editor, resizable panes, Dirac notation column

- **v1.0.0** (2026-01-13): First release. Compile, simulate, visualize, PyInstaller build, local Tailwind, Saved directory

## Contact

- Issues and source: <https://github.com/SayidBajrai/Quantum_Programming_IDE>
- Research inquiries: sayidbajrai@gmail.com

---

**Version**: 1.2.1
**Last updated**: 2026-12-08
