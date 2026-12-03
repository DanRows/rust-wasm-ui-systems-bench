# Rust / WebAssembly UI Systems — Benchmarks & Architectural Playbooks

[![CI](https://github.com/DanRows/rust-wasm-ui-systems-bench/actions/workflows/ci.yml/badge.svg)](https://github.com/DanRows/rust-wasm-ui-systems-bench/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Clean-room architectural specifications and reproducible synthetic benchmarks for building **strict-CSP, zero-JS-framework, high-density web applications** compiled from **Rust to WebAssembly (WASM)**.

> **Clean-Room Notice:** These specifications and synthetic payload benchmarks distill engineering lessons from **Titan V3** (a type-safe reactive UI framework built for **Fission Engine**). No proprietary component libraries, business routes, or production source code are included.

---

## Optimization & Security Pipeline

Institutional financial frontends built in Rust + WASM face three production bottlenecks: bloated `.wasm` payloads from compile-time macro embeddings, Content Security Policy (CSP) relaxation forced by JS `eval` bridges, and runtime UI panics or broken RTL/accessibility semantics.

```mermaid
flowchart LR
    SRC["Typed Rust UI Primitives\nZero-Tailwind · Zero unwrap()"] --> PROFILES["Cargo WASM Release Profile\nopt-level = 's' · fat LTO\ncodegen-units = 1"]
    I18N["Hybrid Localization\n2 Primary Locales Embedded\n7 Locales Lazy-Fetched JSON"] --> PROFILES
    PROFILES --> OPT["wasm-opt + Brotli\nMinimal Initial Payload"]
    OPT --> CSP["Strict CSP Runtime\nNo 'unsafe-eval'\nZero document.eval Bridges"]
    CSP --> A11Y["WCAG 2.1 AA + Logical CSS\nFocusTrap · Full RTL Support"]
```

---

## Contents

### Architectural Specifications (`specs/`)
- [`strict-csp-wasm.md`](specs/strict-csp-wasm.md) — Eliminating `'unsafe-eval'` from WASM + WebGL web apps, replacing dynamic JS eval bridges with typed static JS modules, and configuring hardened CSP response headers.
- [`typed-layout-and-a11y.md`](specs/typed-layout-and-a11y.md) — Designing a Zero-Tailwind compile-time typed layout engine, logical-CSS RTL localization across 9 scripts, and panic-free WCAG 2.1 AA focus-trapping overlays.

### Synthetic Benchmarks (`benchmarks/`)
- [`benchmarks/wasm-diet/`](benchmarks/wasm-diet/README.md) — Synthetic benchmark comparing statically embedded multi-language macro dictionaries vs. hybrid lazy-fetched JSON locales across 9 languages × 4,000 keys.

---

## Quick Verification (Synthetic Locale Diet Benchmark)

Requires Python 3.9+ (standard library only, zero external dependencies):

```bash
python3 benchmarks/wasm-diet/simulate_locale_diet.py
```

---

## License

MIT — see [`LICENSE`](LICENSE).
