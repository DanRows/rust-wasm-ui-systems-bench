#!/usr/bin/env python3
"""
Clean-room synthetic benchmark comparing static all-locale embedding vs.
hybrid lazy-fetched JSON localization for Rust/WASM frontends.

Generates 9 synthetic locales x 4,000 keys (UTF-8 realistic multi-script lengths)
and measures raw, zlib/gzip-compressed initial download bytes under both strategies.
"""

import gzip
import json
from typing import Dict


KEY_COUNT = 4000
LOCALES = {
    "en": ("English", 1.0),
    "es": ("Spanish", 1.12),
    "pt": ("Portuguese", 1.10),
    "fr": ("French", 1.16),
    "de": ("German", 1.22),
    "it": ("Italian", 1.14),
    "zh": ("Chinese", 0.95),  # fewer chars, multi-byte UTF-8
    "ar": ("Arabic", 1.30),   # multi-byte UTF-8
    "ja": ("Japanese", 1.05), # multi-byte UTF-8
}

PRIMARY_EMBEDDED = {"en", "es"}


def generate_synthetic_locale(code: str, length_factor: float) -> Dict[str, str]:
    """Generate deterministic synthetic i18n key-value pairs with realistic UTF-8 byte density."""
    domains = ["auth", "market", "settlement", "compliance", "wallet", "spatial", "common", "alerts"]
    table: Dict[str, str] = {}
    sample_utf8_suffix = {
        "zh": "资产结算状态确认",
        "ar": "تأكيد حالة التسوية المالية",
        "ja": "資産決済ステータスの確認",
    }.get(code, "settlement state verification label")

    base_len = int(28 * length_factor)
    for i in range(KEY_COUNT):
        domain = domains[i % len(domains)]
        key = f"{domain}.section_{i // 50}.item_{i:04d}"
        if i % 10 == 0:
            val = f"{code}:{sample_utf8_suffix} {{amount}} {{asset}} #{i}"
        else:
            pad = ("x" * max(8, base_len))[:base_len]
            val = f"[{code}] {domain} {pad} {i}"
        table[key] = val
    return table


def gzip_size(data: bytes) -> int:
    return len(gzip.compress(data, compresslevel=9))


def main() -> None:
    all_locales = {code: generate_synthetic_locale(code, factor) for code, (_, factor) in LOCALES.items()}

    # Strategy A: All 9 locales statically baked into initial WASM data section
    static_blob = json.dumps(all_locales, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    static_raw = len(static_blob)
    static_gz = gzip_size(static_blob)

    # Strategy B: Only 2 primary locales embedded; remaining 7 fetched lazily on language switch
    embedded_locales = {c: v for c, v in all_locales.items() if c in PRIMARY_EMBEDDED}
    embedded_blob = json.dumps(embedded_locales, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    hybrid_raw = len(embedded_blob)
    hybrid_gz = gzip_size(embedded_blob)

    lazy_sizes = {}
    for code, data in all_locales.items():
        if code not in PRIMARY_EMBEDDED:
            b = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            lazy_sizes[code] = (len(b), gzip_size(b))

    raw_reduction_pct = ((static_raw - hybrid_raw) / static_raw) * 100.0
    gz_reduction_pct = ((static_gz - hybrid_gz) / static_gz) * 100.0

    print(f"Synthetic Dataset: {len(LOCALES)} locales x {KEY_COUNT:,} keys each\n")
    print("| Strategy | Initial Raw Payload | Initial Gzip (lvl 9) | Raw Reduction | Gzip Reduction |")
    print("|---|---:|---:|---:|---:|")
    print(f"| Static Embed (All 9 Locales) | {static_raw / 1024:.1f} KiB | {static_gz / 1024:.1f} KiB | — | — |")
    print(
        f"| Hybrid (2 Embedded + 7 Lazy JSON) | {hybrid_raw / 1024:.1f} KiB | {hybrid_gz / 1024:.1f} KiB | "
        f"-{raw_reduction_pct:.1f}% | -{gz_reduction_pct:.1f}% |"
    )

    avg_lazy_gz = sum(gz for _, gz in lazy_sizes.values()) / len(lazy_sizes)
    print(f"\nAverage on-demand lazy locale fetch (gzipped): {avg_lazy_gz / 1024:.1f} KiB")

    # Verify architectural invariants
    assert raw_reduction_pct > 70.0, f"Expected >70% raw payload reduction, got {raw_reduction_pct:.1f}%"
    assert gz_reduction_pct > 65.0, f"Expected >65% compressed reduction, got {gz_reduction_pct:.1f}%"
    print("All synthetic WASM diet assertions passed.")


if __name__ == "__main__":
    main()
