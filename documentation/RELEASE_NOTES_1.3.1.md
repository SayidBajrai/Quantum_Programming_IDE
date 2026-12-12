# Quanta Studio 1.3.1 — release notes

Ship date: December 2026

## Highlights

- **Sharp IDE chrome.** Global zero border-radius across the shell, Monaco panels, cards, menus, and builder chrome for a consistent squared visual language.
- **Circuit Builder Import / Export overhaul.** One **Import** file picker and one **Export** dropdown replace the old QASM-only / Python-SVG-LaTeX button trio.
- **Import formats:** OpenQASM 3 (`.qasm` / `.qasm3`), Quanta (`.qta`), Qiskit Python (`.py`), Canvas JSON (`.json`).
- **Export formats:** OpenQASM 3, Qiskit Python, Canvas JSON, SVG diagram, LaTeX (quantikz), text diagram.
- **README refresh.** New 1440×900 dark-theme screenshots for Home, Compiler, Simulation Results, and Circuit Builder; docs bumped to 1.3.1.

## Circuit Builder I/O

| Direction | Formats |
|-----------|---------|
| Import onto canvas | `qasm`, `python`, `json`, `quanta` |
| Export from canvas | `qasm`, `python`, `json`, `svg`, `latex`, `text` |
| Export-only (not re-importable) | `svg`, `latex`, `text` |

Backend entry points:

- `POST /builder/parse` — accepts `code`, optional `format`, `filename`, `language`; routes through `parse_circuit_to_builder()`.
- `POST /builder/export` — accepts `format` in `{qasm,python,json,svg,latex,text}` plus `code` and/or builder `state`.

Qiskit Python import is a safe regex/AST-free walker of `qc.*(...)` calls (no `exec`). JSON import expects `{ "qubits": n, "gates": [...] }`.

## Visual polish

- `styles.css` forces `border-radius: 0` on all elements.
- `ide.css` radius tokens and component rules set to `0`.
- Templates drop Tailwind `rounded-*` utilities on IDE chrome.

## Docs and versioning

- `README.md` rewritten for 1.3.1 with updated `resources/*.png` screenshots.
- Version badges: Home title bar / env strip / status bars, Compiler status, Circuit Builder status, `pyproject.toml`, `ide-shell.ts`.
- This file: `documentation/RELEASE_NOTES_1.3.1.md`.

## Unchanged from 1.3.0

Variational lab, noise / mitigation / ZNE, layer debugger + Q-sphere, transpile preview, Docker / `quantastudio` CLI / CI, shareable links, and optional IBM/Braket hooks remain as shipped in 1.3.0.
