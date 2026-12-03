# Synthetic WASM Localization Diet Benchmark

A self-contained, clean-room Python 3 simulation demonstrating the payload reduction achieved when migrating a multi-language Rust/WASM frontend from **static compile-time macro embedding** (all 9 languages baked into `.wasm`) to a **hybrid localization strategy** (2 primary locales embedded + 7 compact JSON locales lazy-fetched on demand).

> **Methodology Note:** Dictionaries in this script are **synthetically generated** (4,000 keys × 9 languages with realistic key namespacing and UTF-8 value lengths) to make the size delta 100% reproducible without exposing any proprietary translation strings.

## Run

```bash
python3 simulate_locale_diet.py
```

Zero external packages required (Python 3 standard library only).
