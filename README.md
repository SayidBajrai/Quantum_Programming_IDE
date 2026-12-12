# Quanta Studio

**Quantum Programming IDE** — a local, browser-based workspace for writing, compiling, simulating, debugging, and drawing quantum programs in **OpenQASM 3** and **Quanta**.

Open [http://127.0.0.1:5010/home](http://127.0.0.1:5010/home) after starting the server. No cloud account and no quantum hardware are required by default. Simulation runs on your machine with Qiskit Aer.

**Version 1.3.1** · December 2026 · [Sayid Bajrai Abdul Nasir](https://github.com/SayidBajrai/Quantum_Programming_IDE)

Product roadmap (remaining / future work): [`documentation/roadmap.md`](documentation/roadmap.md) · Release notes: [`documentation/RELEASE_NOTES_1.3.1.md`](documentation/RELEASE_NOTES_1.3.1.md) · Prior: [`documentation/RELEASE_NOTES_1.3.0.md`](documentation/RELEASE_NOTES_1.3.0.md)

## Table of contents

- [What’s new in 1.3.1](#whats-new-in-131)
- [Screenshots](#screenshots)
- [What you can do](#what-you-can-do)
- [IDE shell](#ide-shell)
- [Home](#home)
- [Compiler](#compiler)
  - [Editing](#editing)
  - [Live circuit diagram](#live-circuit-diagram)
  - [Running a simulation](#running-a-simulation)
  - [Parameters, expectation values, and optimizers](#parameters-expectation-values-and-optimizers)
  - [Noise, mitigation, and ideal-vs-noisy](#noise-mitigation-and-ideal-vs-noisy)
  - [Step debugger, Q-sphere, and transpile preview](#step-debugger-q-sphere-and-transpile-preview)
  - [Quantum Lab and Analyze](#quantum-lab-and-analyze)
  - [Quanta](#quanta)
  - [Shareable program links](#shareable-program-links)
- [Circuit Builder](#circuit-builder)
  - [Gate palette and canvas](#gate-palette-and-canvas)
  - [Import and export](#import-and-export)
  - [Run from the builder](#run-from-the-builder)
- [Languages](#languages)
- [Simulation model](#simulation-model)
- [Examples](#examples)
- [Files](#files)
- [Installation](#installation)
  - [Requirements](#requirements)
  - [Windows setup](#windows-setup)
  - [Manual setup](#manual-setup)
  - [Docker](#docker)
  - [pip entry point](#pip-entry-point)
  - [Frontend (TypeScript)](#frontend-typescript)
  - [Tests and CI](#tests-and-ci)
  - [Standalone executable](#standalone-executable)
  - [Desktop shell notes](#desktop-shell-notes)
- [API reference](#api-reference)
- [Architecture](#architecture)
- [Repository layout](#repository-layout)
- [Dependencies](#dependencies)
- [Limitations](#limitations)
- [Roadmap](#roadmap)
- [Research and teaching](#research-and-teaching)
- [Contributing](#contributing)
- [License](#license)
- [Citation](#citation)
- [Acknowledgments](#acknowledgments)
- [References](#references)
- [Version history](#version-history)
- [Contact](#contact)

## What’s new in 1.3.1

1.3.1 is a polish and Circuit Builder I/O release on top of the 1.3.0 research stack.

| Area | Change |
|------|--------|
| Visual language | Sharp corners everywhere — radius tokens and a global `border-radius: 0` override so IDE chrome, cards, menus, and builder controls share one squared look |
| Circuit Builder toolbar | Single **Import** (file picker) and **Export** (dropdown) replace the previous QASM import + Python / SVG / LaTeX buttons |
| Import formats | OpenQASM 3, Quanta (`.qta`), Qiskit Python (`.py`), Canvas JSON |
| Export formats | OpenQASM 3, Qiskit Python, Canvas JSON, SVG, LaTeX (quantikz), text diagram |
| Docs | Full README rewrite, new dark-theme screenshots, `RELEASE_NOTES_1.3.1.md`, version badges at **1.3.1** |

Everything from 1.3.0 still applies: variational ⟨H⟩ / sweeps / COBYLA·SPSA, noise + mitigation + ZNE, OpenQASM+Quanta layer debugger, Q-sphere, transpile preview, Docker / `quantastudio` CLI / CI, shareable links, and optional hardware hooks.

## Screenshots

Captured from Quanta Studio **1.3.1** in the dark theme at a **1440×900** desktop viewport. Assets live under [`resources/`](resources/). A short demo GIF for variational workflows can still be placed at `resources/demo.gif` (see release notes).

**Home.** Hero, quick-start destinations, environment strip (version **1.3.1**), launch cards, and capabilities — sharp IDE chrome throughout.

![Quanta Studio home page](resources/home.png)

**Compiler.** `bell.qasm` in the Monaco editor with a live circuit diagram of the Bell pair (H → CX → measure).

![Quanta Studio compiler with the Bell circuit](resources/compiler.png)

**Simulation results.** The same Bell program after **Run**: metric cards (qubits, depth, gates, 2Q gates, size, shots), a histogram of `|00⟩` and `|11⟩`, and a counts table with Dirac notation.

![Quanta Studio simulation results for the Bell state](resources/results.png)

**Circuit Builder.** Gate palette open, Bell-pair template on the canvas, unified **Import** / **Export** toolbar actions, and generated OpenQASM 3 on the right.

![Quanta Studio circuit builder](resources/circuit.png)

## What you can do

| Workspace | What it is for |
|-----------|----------------|
| [Home](#home) (`/home`) | Start a session, open a curated example, or jump into the compiler or circuit builder |
| [Compiler](#compiler) (`/compiler`) | Edit OpenQASM 3 or Quanta, preview the circuit, simulate, debug, optimize ⟨H⟩, and inspect metrics |
| [Circuit Builder](#circuit-builder) (`/circuit`) | Drag gates onto a canvas, round-trip multiple formats, and export QASM / Python / JSON / SVG / LaTeX / text |

Everything shares the title bar, activity bar, status bar, and dark/light theme. The Compiler and Circuit Builder add a sidebar, while Home is a full-width dashboard.

## IDE shell

The activity bar is the narrow strip on the left. On Home it navigates between Home, Compiler, and Circuit Builder. On the Compiler and Circuit Builder, its top button collapses and expands the sidebar (`Ctrl+B`), and clicking the active panel button again also collapses it.

### Compiler activity bar

| Button | Opens |
|--------|--------|
| Workspace | Links to Home, the Quantum IDE, and the Circuit Builder |
| Explorer | Example gallery and saved programs, grouped into folders |
| Search | Find text in the active program (`Ctrl+Shift+F`) |
| Quantum Lab | Shots, seed, Aer method, transpiler level, noise (incl. T1/T2), parameters, ⟨H⟩ / sweep / optimize, step debugger, transpile preview, mitigation toggles, optional hardware backend |
| Reference | Links to OpenQASM, Qiskit, the feature tour, and the circuit builder, plus the shortcut list |
| Settings | Editor and workspace preferences stored in the browser |

The title bar has **File**, **Edit**, **View**, **Run**, and **Help** menus, a command field (`Ctrl+K` / `Ctrl+Shift+P`), quick open (`Ctrl+P`), the theme toggle, and window controls. On Windows, `start_app.bat` opens a chromeless app window: drag the title bar to move it, drag any edge or corner to resize, double-click the title bar to maximise (or restore when already maximised), and use the minimise, maximise, and close buttons. The page talks to the local server, which drives that window through the Win32 API. Those actions only apply to the app window whose title matches the page, and only for requests from `127.0.0.1`.

### Editor workspace

- **Tabs.** Each open program is a tab. A dot marks unsaved edits. Double-click empty tab-strip space to start a new program.
- **Command palette.** `Ctrl+Shift+P` or the title-bar search field. Run, debug, analyze, save, switch panels, export a PNG, or jump to another page.
- **Quick open.** `Ctrl+P` lists examples and saved programs.
- **Problems.** Monaco markers for the active buffer. `Ctrl+J` shows or hides the bottom panel.
- **Run log.** Recent run, debug, and analyze outcomes.
- **Status bar.** Workspace name, problem count, language, Aer method, shot count, cursor position, and version (**v1.3.1**).
- **Toasts.** Short confirmations for save, run, and analyze.
- **Theme.** Dark and light. The choice is stored in `localStorage` and applied to the shell and to Monaco.
- **Corners.** IDE surfaces use sharp corners (no rounded pills or cards) for a consistent squared chrome.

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
- **Quick start.** Destinations including the guided tour, Bell state, debug visualizers, Bloch sphere, structured QASM, and the visual circuit builder.
- **Environment.** Language pair, AerSimulator backend, seven methods, built-in examples, and version **1.3.1**.
- **Launch cards.** Bell state in OpenQASM 3, Quanta debug visualizers, and the visual builder.
- **Capabilities.** Editor, reproducible simulation, diagrams, debug visualizers, metrics, and the workspace flow.
- **Feature tour.** Each card deep-links into the compiler with an example, language, and tab already chosen.

## Compiler

`/compiler` is the programming surface.

### Editing

- Monaco Editor with separate OpenQASM 3 and Quanta grammars, themes, and error squiggles. **Monaco is vendored locally** under `frontend/static/vendor/monaco/` (copied from `monaco-editor` on `npm install` / `ensure_frontend.py`), so the IDE works offline without jsDelivr.
- Themes are loaded from [`config.json`](config.json) through `GET /config.json`.
- The language selector switches between **OpenQASM 3** and **Quanta**. New files take the matching extension (`.qasm` or `.qta`).
- Drag a `.qasm`, `.qasm3`, or `.qta` file onto the editor to open it in a tab.
- The right pane has **Circuit Diagram**, **Generated QASM** (Quanta), **Debug** (Quanta), and **Simulation Results**.

### Live circuit diagram

The diagram updates as you type. Standard gates, measurements, and user functions are color-coded to match the editor. If SVG rendering fails, the pane falls back to a text diagram. Scroll to zoom; hold the right mouse button to pan (double-click resets). **Export PNG** downloads a high-resolution Pillow rendering (`POST /download-circuit`). **Refresh** forces a redraw. Diagram rendering may temporarily bind unbound parameters to π/2 so the figure can draw; **simulation never does that silently**.

### Running a simulation

1. Open or write a program that measures qubits.
2. Set shots (1–100,000, default 1,024), an optional integer seed, an Aer method, a transpiler optimization level (0–3), and noise options in the results toolbar or **Quantum Lab**.
3. If the circuit has free parameters (`input float …` / Qiskit `Parameter`), set them in the **Parameters** panel. Unbound parameters produce a clear error instead of a silent π/2 bind.
4. Click **Run**, or press `Ctrl+Enter`.

The results pane shows:

- Success or the compiler/simulator error (including structured resource-limit codes)
- Metric cards: qubits, depth, size, gate count, two-qubit gates, three-qubit gates, measurements, parameters
- A histogram of bitstrings with **shot-noise Wilson confidence whiskers**
- A table of state, Dirac notation, count, probability, and CI ranges
- Optional ideal↔noisy comparison (total variation distance, classical fidelity), raw vs mitigated counts, and ZNE summary

A blank seed uses Aer’s nondeterministic sampling. The same seed, method, optimization level, noise configuration, and parameter values reproduce a run.

Simulations run in a **worker process** with timeout and memory soft-limit (override with `QUANTAS_WORKER_TIMEOUT`, `QUANTAS_WORKER_MEMORY_MB`, or `QUANTAS_DISABLE_WORKER=1`). Oversized circuits fail fast: default interactive cap is **24 qubits** / **10,000** instructions (`QUANTAS_MAX_QUBITS` for offline batch jobs).

### Parameters, expectation values, and optimizers

Quantum Lab → **Parameters** / **Expectation / VQE**:

| Control | Behavior |
|---------|----------|
| Parameter sliders | Bind free parameters by name; values are sent on Run and variational jobs |
| Hamiltonian field | JSON list `[{"pauli":"ZZ","coeff":1}]`, sparse forms like `Z0`, or `1.0 * ZZ + 0.5 * XI` |
| Demo chips | **H₂**, **Ising**, **MaxCut** insert starter Hamiltonians |
| **⟨H⟩** | Exact statevector expectation + shot estimate with stderr / 95% CI |
| **Sweep** | Plot ⟨H⟩ or outcome probability vs one θ |
| **Optimize** | SciPy **COBYLA** or built-in **SPSA**, with iteration history |

Built-in demos: `vqe_h2.qasm`, `ising_vqe.qasm`, `qaoa_maxcut.qasm`. API: `POST /variational` with `action` = `list_parameters` | `expect` | `sweep` | `optimize`.

### Noise, mitigation, and ideal-vs-noisy

Beyond the global depolarizing `p` slider:

- **T1 / T2** (µs) → amplitude / phase damping via Aer `thermal_relaxation_error`
- Per-channel overrides: 1Q error, 2Q error, readout error
- **Fake backend** noise import (Qiskit fake provider aliases when installed)
- **Readout-error mitigation** (inverse calibration / product bit-flip model) with raw vs mitigated side-by-side
- **Zero-noise extrapolation** (linear fit over locally folded noise scales)
- **Ideal vs noisy** comparison when noise is on: TV distance and classical fidelity of count distributions

Dynamic circuits: mid-circuit measurement with classical feed-forward is supported when the Qiskit OpenQASM 3 importer builds `if` / Aer-compatible control flow. See `teleportation.qasm` and `teleportation_dynamic.qasm`.

### Step debugger, Q-sphere, and transpile preview

| Feature | Where | Notes |
|---------|--------|------|
| Layer slider | Quantum Lab → Step debugger | Works for **OpenQASM and Quanta** (not Quanta-only). Live statevector amplitudes, Bloch vectors, density matrix (≤4 qubits), Q-sphere points |
| Entanglement | Same response `metrics` | Von Neumann entropy on qubit 0; Wootters concurrence for 2-qubit pure states |
| Transpile preview | Quantum Lab | Original vs transpiled depth / 2Q count; coupling-map selector (`fully_connected`, `linear_*`, `ring_4`, `ibm_manila`, …) |

API: `POST /debug-step`, `POST /transpile-preview`, `GET /coupling-maps`.

### Quantum Lab and Analyze

**Analyze** (`POST /analyze`) parses the program and returns metrics without shooting the circuit. The Quantum Lab sidebar shows qubits, depth, gate count, two-qubit count, and a chip for each operation name, plus all of the research controls above.

Optional **hardware backend** selector lists Aer (default), IBM Runtime, and Braket. Cloud backends stay off unless extras and credentials are present (`GET /hardware-backends`).

### Quanta

Quanta (`quanta-lang` 0.1.20 or newer) is a higher-level language that compiles to OpenQASM 3. Use double-quoted f-strings: `Print(f"{q}")`, not single quotes.

- **Generated QASM.** Flat output, structured output that keeps `gate` definitions, or a side-by-side compare. Compile statistics (flat versus structured size) come from `POST /compile-stats`.
- **Debug.** `Ctrl+Shift+Enter` runs the statevector simulator and returns `Print()` output (`POST /debug-prints`). A live-debug toggle reruns after you pause typing.
- **Visualizers.** Underlined debug blocks can be hovered or pinned: `:prob`, `:summary` / `:sym`, `:circuit`, `:density`, `:amplitudes`, `:bloch`, fidelity blocks.
- **Documentation.** Typing `///` above a `func` or `gate` inserts a documentation template.
- **Function browser.** Explorer lists built-ins by category and user functions discovered in the buffer.

### Shareable program links

Open `/compiler?code=<base64url>&lang=openqasm3` to load a program from the URL. From the browser console (or a future command-palette action), `buildShareableLink()` returns a link that embeds the current buffer. Keep payloads modest; very large programs belong in Saved files instead.

Example deep links:

`/compiler?example=vqe_h2.qasm&lang=openqasm3`

`/compiler?example=START_HERE.qta&lang=quanta&tab=debug&debug=1`

## Circuit Builder

`/circuit` is a visual editor that emits OpenQASM 3 and can **round-trip** several formats back onto the canvas.

The activity bar has **Workspace**, **Gate Palette**, and **Reference**. The palette is searchable from the title bar (`Ctrl+K` filters gates and templates).

### Gate palette and canvas

| Group | Gates |
|-------|--------|
| Single qubit | H, X, Y, Z, S, T, RX(θ), RY(θ), RZ(θ), U(θ,φ,λ), M |
| Multi qubit | CX, CY, CZ, SWAP, CP(θ), RZZ(θ), CCX |
| Templates | Bell pair, GHZ (3), QFT (3) |

- Drop a gate on a qubit wire. Multi-qubit gates use neighboring wires; control and target can be dragged independently for CX-style gates.
- Parameterized gates open a **parameter popover** (RX / RY / RZ / U / CP / RZZ).
- **Undo / Redo** (`Ctrl+Z` / `Ctrl+Y`) with a short history stack.
- Scroll the canvas to zoom; hold the right mouse button to pan.
- **− Qubit / + Qubit** resize the register; **Clear** empties the canvas.

### Import and export

Toolbar actions in 1.3.1:

| Control | Behavior |
|---------|----------|
| **Import** | Opens a file picker (`.qasm`, `.qasm3`, `.qta`, `.py`, `.json`; diagram-only extensions are accepted but rejected with a clear error) |
| **Export** | Dropdown menu: OpenQASM 3, Qiskit Python, Canvas JSON, SVG diagram, LaTeX (quantikz), Text diagram |

| Format | Import | Export | Notes |
|--------|:------:|:------:|-------|
| OpenQASM 3 | ✓ | ✓ | Primary interchange; also produced live in the right pane |
| Quanta (`.qta`) | ✓ | — | Parsed through the Quanta → circuit path |
| Qiskit Python | ✓ | ✓ | Import walks `qc.*(...)` safely (no `exec`); export is a generated script |
| Canvas JSON | ✓ | ✓ | `{ "qubits": n, "gates": [...] }` — lossless for builder state |
| SVG | — | ✓ | Diagram-only |
| LaTeX / quantikz | — | ✓ | Diagram-only |
| Text diagram | — | ✓ | Qiskit text drawer (`fold=-1`) |

API:

- `POST /builder/parse` — body: `code`, optional `format`, `filename`, `language` → `{ qubits, gates }`
- `POST /builder/export` — body: `format`, plus `code` and/or builder `state`

Detection order for import: explicit `format` → filename extension → content heuristics (JSON braces, `QuantumCircuit` / `qc.`, `OPENQASM`, Quanta `fn` forms).

### Run from the builder

**Run** simulates the generated program with the same results UI as the compiler (histogram, Dirac table, metrics).

## Languages

### OpenQASM 3

Handled by `qiskit-qasm3-import`, with a direct circuit builder for constructs that path supports and a QASM 2 fallback for simpler programs.

- `qubit[n]` and `bit[n]` registers
- `include "stdgates.inc"`
- Standard gates including H, X, Y, Z, S, SDG, T, TDG, RX, RY, RZ, P, U, ID, CX, CY, CZ, CH, SWAP, CCX, CSWAP, CP, RZZ
- `measure q -> c` and indexed measurements
- `for` loops expanded by substituting the loop variable
- `if` / else for dynamic circuits when the importer + Aer accept the form (prefer `if (c[0])` style)
- `input` parameters for variational demos
- `gate` definitions, aliases, and `while` in examples such as `openqasm3_features.qasm`, subject to the importer

### Quanta

Registers (`qbit`, `bit`, `qint`), `gate` and `func`, `ctrl @` and `inv @`, classical `int` arithmetic, and algorithm macros such as `QFT`, `Grover`, and `QAdd`. The compiler calls `quanta.run()` for shot results and the statevector debugger for `Print` output. Layer stepping also works after Quanta→circuit parse.

## Simulation model

`compile_and_simulate()` in `backend/compiler/executor.py`:

1. Parse Quanta or OpenQASM 3 into a Qiskit `QuantumCircuit`.
2. Enforce qubit / size caps.
3. Reject programs with no measurements.
4. Bind parameters from the request (error if still unbound).
5. Optionally run an ideal reference shot when compare-ideal is requested.
6. Build an `AerSimulator` with the chosen method, seed, and noise model (depolarizing, T1/T2, fake backend, …).
7. Transpile at optimization level 0–3.
8. Optionally mitigate readout and/or run ZNE.
9. Return counts, confidence intervals, metrics, backend metadata, and comparison payloads.

### Aer methods

`automatic`, `statevector`, `density_matrix`, `stabilizer`, `matrix_product_state`, `extended_stabilizer`, `tensor_network`.

An unknown method is rejected by `POST /compile` with HTTP 400.

### Noise

| Mode | Behavior |
|------|----------|
| `noise_level = p` | 1Q depolarizing `p`, 2Q `min(3p, 0.5)`, 3Q higher, readout bit-flip `p` |
| T1 / T2 | Thermal relaxation on 1Q/2Q gates |
| Overrides | `one_qubit_error`, `two_qubit_error`, `readout_error`, `per_qubit` |
| Fake backend | `NoiseModel.from_backend` when the alias imports cleanly |

### Metrics

`describe_circuit()` reports qubits, classical bits, depth, size, gate_count, two-/three-qubit counts, measurements, parameters, and a per-op gate map.

## Examples

Programs ship in `frontend/static/Saved/` and appear in the Explorer gallery. Open one from Home, from quick open, or with a URL:

`/compiler?example=bell.qasm&lang=openqasm3`

`/compiler?example=vqe_h2.qasm&lang=openqasm3`

| Category | OpenQASM 3 | Quanta |
|----------|------------|--------|
| Start | — | `START_HERE.qta` |
| Basics | `bell.qasm`, `superposition.qasm`, `ghz.qasm`, `phase_demo.qasm` | `Bell Quanta.qta`, `superposition.qta`, `ghz.qta`, `doc_gate.qta`, `ctrl_inv_demo.qta`, `structured_qasm.qta` |
| Algorithms | `teleportation.qasm`, `teleportation_dynamic.qasm` | `grover.qta`, `qft.qta` |
| Variational | `vqe_h2.qasm`, `ising_vqe.qasm`, `qaoa_maxcut.qasm` | — |
| Debug | — | `debug_formats.qta`, `bloch_sphere.qta`, `fidelity_demo.qta` |
| Arithmetic | — | `qint_arithmetic.qta` |
| Advanced | `openqasm3_features.qasm` | — |

## Files

Saved programs live in `frontend/static/Saved/` while you run from source. A PyInstaller build stores them in a `Saved` folder next to the executable.

- **Save / Save as.** Writes `.qasm` or `.qta`. If the name exists, the API returns HTTP 409 unless `overwrite` is true.
- **Rename and delete.** Explorer actions with confirmation on delete.
- **Download.** Exports the buffer to your machine.
- **Open local file.** `Ctrl+O` or a drop. The file is copied into a new editor tab; it is not saved into `Saved/` until you save.
- **Builder Import.** Copies a chosen circuit file onto the canvas via `/builder/parse` without writing into `Saved/` unless you save afterward.

Path checks reject `..`, absolute paths, and empty names so file operations stay inside the Saved directory.

## Installation

### Requirements

| Tool | Needed for |
|------|------------|
| Python 3.10+ and pip | Backend, simulation, and packaging |
| **Node.js 18+** and npm | Compiling TypeScript and vendoring Monaco |
| Chrome, Edge, Firefox, or Safari | Browser UI when not using the desktop shell |
| Windows 10/11 | `setup.bat`, `start.bat`, `start_app.bat`, `compile.bat`, `compile_app.bat` |

On Linux or macOS, use the [manual setup](#manual-setup) or [Docker](#docker) steps.

### Windows setup

```batch
setup.bat
start.bat
```

`setup.bat` creates `.venv`, installs `backend/requirements.txt`, runs `npm` install when needed, vendors Monaco, and builds the frontend from TypeScript. `start.bat` rebuilds the frontend if sources are missing or stale, then serves the app at [http://127.0.0.1:5010](http://127.0.0.1:5010).

`start_app.bat` is the desktop launcher (WebView2 + Win32 chrome).

### Manual setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r backend/requirements.txt
npm install
python scripts/ensure_frontend.py --force
cd backend
python app.py
```

Defaults (safe): host **`127.0.0.1`**, Werkzeug debugger **off**. Override with:

| Variable | Default | Meaning |
|----------|---------|---------|
| `QUANTAS_HOST` | `127.0.0.1` | Bind address (`0.0.0.0` only when you intentionally expose the port) |
| `QUANTAS_PORT` | `5010` | HTTP port |
| `QUANTAS_DEBUG` | off | Set `1`/`true` to enable the Werkzeug debugger |
| `QUANTAS_DISABLE_WORKER` | off | Run simulations in-process (debugging / some frozen builds) |
| `QUANTAS_WORKER_TIMEOUT` | `60` | Seconds before a job is killed |
| `QUANTAS_WORKER_MEMORY_MB` | `2048` | Soft RSS/AS limit where `resource` exists |

### Docker

```bash
docker build -t quantastudio .
docker run --rm -p 5010:5010 quantastudio
```

The image sets `QUANTAS_HOST=0.0.0.0` so port publishing works; prefer binding only on localhost on the host side.

### pip entry point

From the repository root (editable):

```bash
pip install -e .
quantastudio
```

This launches the same Flask app via `quanta_studio_entry.py`.

### Frontend (TypeScript)

Edit sources under `frontend/src/`. Do not hand-edit generated files in `frontend/static/js/` (except vendored `tailwind.min.js`).

| Command | Purpose |
|---------|---------|
| `python scripts/ensure_frontend.py` | Build when stale; also vendor Monaco if missing |
| `python scripts/ensure_frontend.py --force` | Always rebuild |
| `npm run build:ts` | esbuild compile |
| `npm run vendor:monaco` | Copy Monaco AMD build into `frontend/static/vendor/monaco` |
| `npm run watch:ts` | Rebuild on change |
| `npm run typecheck` | `tsc --noEmit` |

| Source (`frontend/src`) | Loaded on |
|-------------------------|-----------|
| `app.ts` | Home, Compiler, Circuit Builder |
| `research-lab.ts` | Compiler (parameters, ⟨H⟩, sweep, optimize, step debug, transpile) |
| `ide-shell.ts` | Compiler |
| `circuit-builder.ts` | Circuit Builder (incl. Import / Export menus) |
| `circuit-viewport.ts` | Compiler, Circuit Builder |
| `window-controls.ts` | Home, Compiler, Circuit Builder |
| `quanta-*.ts`, `debug-visualizers.ts`, `bloch-sphere.ts` | Compiler (Quanta / debug) |

### Tests and CI

```batch
testcase.bat
```

Or unit tests only:

```bash
cd "test case"
python test_api.py
```

GitHub Actions (`.github/workflows/ci.yml`) runs on Linux: install deps, build frontend, pytest/unittest for compiler + roadmap suites, then a short live-server API pass with `QUANTAS_DISABLE_WORKER=1`.

### Standalone executable

Packaging runs a TypeScript frontend build first (and should vendor Monaco into the bundle), then embeds assets.

```batch
compile_app.bat   # dist/QuantaStudio.exe
compile.bat       # dist/QuantumIDE.exe (console server)
```

Publish Windows builds under GitHub **Releases** when cutting a version. Cross-platform desktop shells (pywebview / Tauri) are noted as follow-ups; the current polished path remains the Windows WebView2 launcher plus browser / Docker elsewhere.

### Desktop shell notes

- **Windows:** `start_app.bat` / `QuantaStudio.exe` — primary desktop experience.
- **Linux / macOS:** use the browser against `python app.py` or Docker. A full pywebview/Tauri rewrite is deferred; see the roadmap.

## API reference

All JSON endpoints accept and return `application/json` unless noted. Errors use `{"success": false, "error": "..."}` except `/check-quanta`, which uses `valid`. Resource limits may return HTTP **413** with a `code` field (`max_qubits`, `timeout`, …).

### Pages

| Method | Path | Response |
|--------|------|----------|
| `GET` | `/` | Redirects to `/home` |
| `GET` | `/home` | Home dashboard |
| `GET` | `/compiler` | Compiler. Query: `example`, `lang`, `tab`, `debug=1`, `code` (base64url share) |
| `GET` | `/circuit` | Circuit builder |
| `GET` | `/config.json` | Monaco theme file |

### `POST /compile`

```json
{
  "code": "…",
  "shots": 1024,
  "language": "openqasm3",
  "seed": 7,
  "method": "automatic",
  "optimization_level": 1,
  "noise_level": 0.0,
  "parameters": {"theta": 1.57},
  "noise_options": {"t1": 50, "t2": 30},
  "mitigate_readout": false,
  "zne": false,
  "compare_ideal": false,
  "hardware_backend": "aer"
}
```

Success includes `counts`, `qubits`, `shots`, `metrics`, `backend`, `confidence_intervals`, optional `comparison`, `raw_counts` / `mitigated_counts`, `zne`, and `free_parameters`.

### Variational, debug, transpile, builder

| Method | Path | Body highlights | Success |
|--------|------|-----------------|---------|
| `POST` | `/variational` | `action`, `parameters`, `hamiltonian`, `sweep`, `optimize` | Expectation, sweep points, or optimize history |
| `POST` | `/debug-step` | `code`, `step`, `parameters` | Statevector, Bloch, Q-sphere, density, entanglement metrics |
| `POST` | `/transpile-preview` | `coupling_map`, `optimization_level` | Original vs transpiled metrics + text diagram |
| `GET` | `/coupling-maps` | — | Preset coupling maps |
| `GET` | `/fake-backends` | — | Available fake-backend aliases |
| `GET` | `/hardware-backends` | — | Aer / IBM / Braket availability |
| `POST` | `/builder/parse` | `code`, optional `format`, `filename`, `language` | Canvas `{qubits, gates}` for QASM / Quanta / Python / JSON |
| `POST` | `/builder/export` | `format`: `qasm` \| `python` \| `json` \| `svg` \| `latex` \| `text`; `code` and/or `state` | Exported text |

### Existing endpoints

`POST /analyze`, `/circuit-diagram`, `/download-circuit`, Quanta helpers (`/compile-to-qasm`, `/compile-stats`, `/check-quanta`, `/debug-prints`, `/list-functions`, …), Saved-file CRUD, and `POST /window-control` behave as in 1.2.x / 1.3.0 (see prior docs). `/circuit-diagram` also returns `free_parameters` when present.

## Architecture

```
frontend/src/*.ts  ──esbuild──►  frontend/static/js/*.js
monaco-editor ──vendor──► frontend/static/vendor/monaco/vs
                                      │
browser (Home / Compiler / Circuit Builder)
        │  REST
        ▼
Flask  backend/app.py  (127.0.0.1, debug off by default)
        │
        ├── worker.py                 subprocess timeout / memory fence
        ├── compiler/executor.py      compile + simulate + mitigation
        ├── compiler/simulator.py     Aer + noise + parameter binding
        ├── compiler/variational.py   ⟨H⟩, sweeps, COBYLA/SPSA
        ├── compiler/debug_step.py    layer debugger / Q-sphere
        ├── compiler/mitigation.py    readout + ZNE
        ├── compiler/noise_models.py  T1/T2, fake backends
        ├── compiler/transpile_info.py
        ├── compiler/circuit_io.py    multi-format builder I/O + exports
        ├── compiler/hardware.py      optional IBM / Braket
        ├── compiler/limits.py / stats_utils.py
        └── utils/window_control.py
```

Custom exceptions: `CompilationError`, `SimulationError`, `ResourceLimitError` (subclass of `SimulationError`).

## Repository layout

```
Quantum_Programming_IDE/
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   ├── compiler/          # parser, executor, simulator, variational, circuit_io, …
│   └── utils/
├── frontend/
│   ├── src/               # TypeScript (includes research-lab.ts, circuit-builder.ts)
│   ├── templates/
│   └── static/            # css, generated js, Saved/, vendor/monaco/
├── documentation/
│   ├── roadmap.md
│   ├── RELEASE_NOTES_1.3.0.md
│   └── RELEASE_NOTES_1.3.1.md
├── .github/workflows/ci.yml
├── Dockerfile
├── pyproject.toml
├── quanta_studio_entry.py
├── scripts/               # build-ts, ensure_frontend, vendor_monaco
├── desktop/
├── resources/             # README screenshots + app icon
└── test case/
```

## Dependencies

| Package | Role |
|---------|------|
| Flask 3 | HTTP API and pages |
| Qiskit ≥ 1 | Circuits and transpiler |
| Qiskit Aer ≥ 0.14 | Local simulator and noise models |
| qiskit-qasm3-import ≥ 0.6 | OpenQASM 3 parser |
| quanta-lang ≥ 0.1.20 | Quanta compiler |
| NumPy / SciPy | Numerics and COBYLA |
| Matplotlib / Pillow / pylatexenc | Diagrams and PNG export |
| monaco-editor (npm) | Offline editor assets |
| Optional | `qiskit-ibm-runtime`, `amazon-braket-sdk`, `qiskit-braket-provider` |

## Limitations

- **Hardware.** Aer is the default. IBM Runtime and Braket are optional toggles that require extra packages and credentials; they are not fully productized end-to-end in every environment.
- **Conditionals.** Dynamic `if` feed-forward works when the importer + Aer accept the circuit; not every OpenQASM 3 classical expression is supported.
- **Builder fidelity.** Round-trip covers the supported gate set; exotic custom gates may land as comments / approximate placements. CCX control wires are simplified on the canvas. Qiskit Python import supports straightforward `qc.gate(...)` scripts, not arbitrary Python.
- **Export-only formats.** SVG, LaTeX, and text diagrams cannot be re-imported onto the canvas.
- **ZNE.** Uses local unitary folding and a linear extrapolator — a teaching/research approximation, not a full mitigation stack.
- **Worker memory limits.** Soft `RLIMIT_AS` applies on POSIX; Windows relies primarily on timeout.
- **Desktop shell.** Cross-platform pywebview/Tauri replacement for `start_app.bat` is deferred; use browser or Docker on non-Windows hosts.
- **Demo GIF.** Placeholder guidance only until `resources/demo.gif` is captured.
- **Scale.** Interactive caps (~24 qubits) protect the IDE process; raise env vars for offline experiments only.

## Roadmap

Authoritative backlog: [`documentation/roadmap.md`](documentation/roadmap.md).

Shipped in **1.3.0** relative to that document: Milestone 5 (security, limits, offline Monaco); Milestone 1 (parameters, ⟨H⟩, sweeps, optimizers, demos, CIs, ideal-vs-noisy); Milestone 2 (dynamic-circuit demos, mitigation, richer noise); Milestone 3 (layer debugger for OpenQASM+Quanta, Q-sphere, entanglement, transpile preview); Milestone 4 (QASM↔canvas, expanded gates, undo/redo, exports); Milestone 6 (Docker, pip entry, GitHub Actions, shareable links, optional hardware hooks, release notes).

**1.3.1** adds UI polish (sharp chrome) and expands Milestone 4 I/O (multi-format Import / Export). Deferred polish: GitHub Release binary automation, README demo GIF asset, full cross-platform desktop shell rewrite, deeper hardware UX.

## Research and teaching

- Load `vqe_h2.qasm`, insert the H₂ Hamiltonian, sweep or optimize θ, and read ⟨H⟩ with uncertainty without leaving the IDE.
- Enable noise + ideal comparison to show TV distance on a Bell pair.
- Step an OpenQASM circuit layer-by-layer and watch concurrence build on a Bell state.
- Compare transpile depth on a linear coupling map vs fully connected.
- Import Builder QASM or Qiskit Python, edit on the canvas, export Python / LaTeX / SVG / JSON for a homework hand-in.

## Contributing

Useful contributions:

- Hardening hardware backend UX and auth flows
- Richer Builder custom-gate blocks and lossless round-trip for more OpenQASM / Python forms
- Capture `resources/demo.gif` and expand Home tour cards for VQE/QAOA
- Frontend TypeScript improvements (`npm run typecheck`, `npm run build:ts`)
- Tests in `test case/` for new API fields and builder import formats

Keep changes covered by `testcase.bat` / CI when they touch parsing, simulation, or the pages. Edit TypeScript sources, not generated `frontend/static/js/*.js` files.

## License

MIT License.

## Citation

```bibtex
@software{Quantum_Programming_IDE,
  title = {Quanta Studio: Quantum Programming IDE},
  author = {Sayid Bajrai Abdul Nasir},
  year = {2026},
  url = {https://github.com/SayidBajrai/Quantum_Programming_IDE},
  version = {1.3.1}
}
```

## Acknowledgments

- **Qiskit and Qiskit Aer** for circuit construction, transpilation, and simulation
- **OpenQASM 3** contributors for the language and `qiskit-qasm3-import`
- **quanta-lang** for the Quanta compiler used by the debug and QASM panes
- **Monaco Editor** for the editing surface
- **SciPy** for COBYLA in the variational loop

## References

1. Cross, A. W., Bishop, L. S., Smolin, J. A., and Gambetta, J. M. *OpenQASM 3: A broader and deeper quantum assembly language.* arXiv:2104.14722, 2021. <https://arxiv.org/abs/2104.14722>
2. IBM Quantum. *OpenQASM 3 language reference.* <https://openqasm.com/>
3. Qiskit documentation. <https://docs.quantum.ibm.com/>
4. Nation, P. D., Treinish, M., Gambetta, J. M., et al. *Dynamic circuits on IBM Quantum hardware.* arXiv:2107.03545, 2021. <https://arxiv.org/abs/2107.03545>
5. Temme, K., Bravyi, S., and Gambetta, J. M. *Error mitigation for short-depth quantum circuits.* Physical Review Letters 119, 180509, 2017. <https://arxiv.org/abs/1612.02058>

## Version history

- **v1.3.1** (2026-12-09): UI polish and Circuit Builder multi-format I/O
  - Sharp-corner IDE chrome (global zero border-radius)
  - Unified **Import** file picker and **Export** dropdown on the Circuit Builder
  - Import: OpenQASM 3, Quanta, Qiskit Python, Canvas JSON
  - Export: OpenQASM 3, Qiskit Python, Canvas JSON, SVG, LaTeX (quantikz), text diagram
  - README rewrite with refreshed 1440×900 dark-theme screenshots; `RELEASE_NOTES_1.3.1.md`

- **v1.3.0** (2026-12-09): Roadmap milestones 1–6 vertical slice
  - Parameter panel (no silent π/2 bind), sweeps, COBYLA/SPSA, Pauli ⟨H⟩, VQE/Ising/QAOA demos
  - Shot-noise CIs; ideal-vs-noisy TV distance / fidelity; readout mitigation; ZNE; T1/T2 and fake-backend noise
  - OpenQASM+Quanta layer debugger, Q-sphere, entanglement metrics, transpile transparency
  - Circuit Builder round-trip, CCX/CP/RZZ/U, undo/redo, Python/LaTeX/SVG export
  - Bind `127.0.0.1`, debugger off by default; worker timeout/memory; qubit caps; offline Monaco
  - Dockerfile, `quantastudio` CLI, GitHub Actions CI, shareable `?code=` links, optional hardware hooks
  - README and `documentation/roadmap.md` / release notes

- **v1.2.1** (2026-12-08): Desktop packaging, circuit workspace polish, and TypeScript frontend
- **v1.2.0** (2026-12-07): Quanta Studio IDE shell and reproducible simulation
- **v1.1.6**–**v1.0.0**: See git history for earlier Quanta debug, builder, and IDE milestones

## Contact

- Issues and source: <https://github.com/SayidBajrai/Quantum_Programming_IDE>
- Research inquiries: sayidbajrai@gmail.com

---

**Version**: 1.3.1  
**Last updated**: 2026-12-09
