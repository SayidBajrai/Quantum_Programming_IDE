# Quanta Studio 1.3.0 — release notes

Ship date: December 2026

## Highlights

- Variational workflows: parameter panel, sweeps, COBYLA/SPSA, Pauli ⟨H⟩
- Dynamic circuits, readout mitigation, ZNE, T1/T2 and fake-backend noise
- Layer debugger (OpenQASM + Quanta), Q-sphere, entanglement metrics, transpile preview
- Circuit Builder round-trip, CCX/CP/RZZ/U, undo/redo, Python/LaTeX/SVG export
- Safer defaults (127.0.0.1, debugger off), simulation limits + worker timeout
- Offline Monaco, Dockerfile, `quantastudio` CLI, GitHub Actions CI, shareable `?code=` links

## Demo GIF

Capture a short loop covering: open `vqe_h2.qasm` → set H₂ Hamiltonian → Optimize → Run with noise + compare ideal. Place the file at `resources/demo.gif` and reference it from the README Screenshots section.

## Optional hardware

IBM Runtime and Braket remain opt-in. Install extras and set tokens; Aer stays the default backend.
