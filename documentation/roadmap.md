# Quanta Studio Roadmap

Product and research roadmap for closing the gap between a teaching-oriented local IDE and a research-grade variational / noise-aware quantum workspace. Items are grouped into milestones; order within a milestone is roughly priority.

**Current baseline:** v1.3.1 (OpenQASM 3 + Quanta, Aer simulation, variational lab, noise/mitigation, layer debugger, Circuit Builder multi-format Import/Export, sharp IDE chrome).

---

## Milestone 1 — Variational workflows

*Biggest product gap. Unlocks VQE/QAOA demos and the research narrative.*

### 1.1 Parameter panel and sweeps

- Stop silently binding unbound parameters to π/2.
- Add a parameter panel with sliders for free parameters (`θ`, `φ`, …).
- Support parameter sweeps: plot outcome probability (or ⟨H⟩) against θ.
- Optional optimizer loop using SciPy **COBYLA** or **SPSA**, with iteration history in the UI.

### 1.2 Expectation values (not counts only)

- Pauli-string expectation values from the statevector.
- Hamiltonian ⟨H⟩ evaluation (statevector exact + shot-based estimate with error bars).
- Built-in minimal demos: **VQE for H₂**, **Ising**, **MaxCut / QAOA** as showcase examples.

### 1.3 Shot noise and ideal-vs-noisy comparison

- Confidence intervals on histogram bars (shot-noise aware).
- Ideal-vs-noisy comparison view with **total variation distance** and **fidelity**.

**Exit criteria:** A user can load an H₂/MaxCut example, tune or optimize θ, and see ⟨H⟩ + uncertainty without leaving the IDE.

---

## Milestone 2 — Cited capabilities that are still missing

*README/references already point at Temme (mitigation) and Nation (dynamic circuits); implement them.*

### 2.1 Dynamic circuits

- Move beyond static-conditional / deferred-measurement limitations.
- Mid-circuit measurement with feed-forward via Aer `if_test` (e.g. teleportation with real corrections).

### 2.2 Error mitigation toggles

- Readout-error mitigation.
- Zero-noise extrapolation (ZNE).
- Side-by-side raw vs mitigated results.

### 2.3 Richer noise models

- Amplitude and phase damping from **T1/T2**.
- Per-gate and per-qubit error rates.
- Import noise from Qiskit **fake backends**.

**Exit criteria:** Teleportation (or similar) runs with real feed-forward; mitigation and T1/T2 noise are first-class UI toggles with comparable plots.

---

## Milestone 3 — Deeper visualization and debugging

*Bring Quanta-grade insight to OpenQASM and add research-friendly state diagnostics.*

### 3.1 Step-through debugger (OpenQASM + Quanta)

- Slider over circuit layers / time steps.
- Live updates: statevector, Bloch spheres, density matrix.
- Extend debug/visualizers beyond Quanta-only paths.

### 3.2 Entanglement and global state views

- **Q-sphere** visualization.
- Entanglement metrics: entanglement entropy; concurrence for two qubits.

### 3.3 Transpile transparency

- Show transpiled circuit beside the original.
- Coupling-map selector.
- Surface depth and two-qubit gate count vs optimization level / routing.

**Exit criteria:** OpenQASM programs can be stepped layer-by-layer; users can compare pre/post-transpile depth on a chosen coupling map.

---

## Milestone 4 — Circuit Builder maturity

*Make the canvas a real editor, not a one-way QASM generator.*

### 4.1 Round-trip editing

- Parse QASM back onto the canvas (bidirectional flow).

### 4.2 Editing UX and gate set

- Arbitrary control and target qubits.
- Parameter popover for RX / RY / RZ.
- Undo / redo.
- Additional gates: **CCX**, **CP**, **RZZ**, **U**, custom gate blocks.

### 4.3 Export formats

- Export to Qiskit Python.
- Export to LaTeX (**quantikz**).
- Export to SVG.

**Exit criteria:** Edit QASM ↔ canvas without loss for supported gates; export at least Python and SVG from the same circuit.

---

## Milestone 5 — Robustness and security

*Worth fixing soon; several items are safety / DoS risks today.*

### 5.1 Safe defaults for the Flask app

- Bind to **127.0.0.1** by default (not `0.0.0.0`).
- Turn the Werkzeug debugger **off** by default when running `app.py` (remote code execution risk on shared networks).

### 5.2 Simulation resource limits

- Enforce a qubit / circuit-size cap on `/compile` (and related endpoints).
- Run simulations in a **worker process** with timeout and memory limit.
- Return a clear, structured error when limits are hit (avoid hanging or crashing the server on ~30-qubit statevector jobs).

### 5.3 Offline editor assets

- Vendor **Monaco** locally instead of loading from jsDelivr so the IDE works fully offline.

**Exit criteria:** Default local launch is not network-exposed with debug on; oversized jobs fail fast with a clear message; offline load works without CDN.

---

## Milestone 6 — Reach and polish

*Discovery, packaging, and optional hardware without weakening the “no hardware needed” story.*

### 6.1 Cross-platform packaging

- **Dockerfile** for reproducible Linux/macOS/Windows container runs.
- `pip install quantastudio` entry point.
- Cross-platform desktop shell (**pywebview** or **Tauri**) to replace Windows-only setup/shell assumptions.

### 6.2 CI and releases

- Replace / complement `.bat`-only CI with **GitHub Actions** on Linux (`pytest`).
- Publish **QuantaStudio.exe** (and later cross-platform builds) under GitHub **Releases** (currently empty).

### 6.3 Discovery and sharing

- Demo GIF at the top of the README.
- Shareable program links (code encoded in the URL).

### 6.4 Optional hardware backends

- Settings toggle for **IBM Runtime** and **Braket**.
- Keep **Aer** as the default so the local / no-hardware story stays intact.

**Exit criteria:** Linux CI green on PRs; at least one Release artifact; README GIF + shareable link demo; hardware backends optional and off by default.

---

## Suggested sequencing

| Phase | Focus | Rationale |
|-------|--------|-----------|
| **Now** | Milestone 5 (security + `/compile` limits) | Unblocks safe demos and shared-machine use |
| **Next** | Milestone 1 (parameters, ⟨H⟩, VQE/QAOA demos) | Highest research/teaching impact |
| **Then** | Milestone 2 (dynamic circuits, mitigation, rich noise) | Delivers on cited references |
| **Parallel** | Milestone 3–4 (debugger, Builder round-trip) | UX depth once variational core exists |
| **Ongoing** | Milestone 6 (Docker, CI, Releases, GIF) | Reach without blocking core science features |

---

## Non-goals (for this roadmap horizon)

- Replacing Aer as the default simulator.
- Full cloud multi-user IDE hosting.
- Complete OpenQASM 3 language coverage beyond what simulation and Builder need.

---

## Tracking

Use GitHub Issues / milestones labeled `m1-variational` … `m6-reach` when breaking work down. Prefer vertical slices (e.g. “parameter panel + sweep plot for one θ”) over large horizontal refactors.
