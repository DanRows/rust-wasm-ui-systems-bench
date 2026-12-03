# Blueprint: Strict Content Security Policy (No `'unsafe-eval'`) for Rust/WASM Apps

## Problem Statement

Many Rust/WASM frontend frameworks ship convenience APIs (such as `eval(js_string)`) to interact with browser APIs, QR scanners, WebGL canvases, or wallet adapters. In production, invoking `eval` or `new Function(...)` from WASM forces reverse proxies to add `'unsafe-eval'` to `script-src`—creating an XSS amplification surface unacceptable in financial applications.

Furthermore, `'wasm-unsafe-eval'` is standard and safe for compiling WebAssembly modules in modern browsers, whereas `'unsafe-eval'` permits arbitrary JavaScript string execution and must be eliminated completely.

---

## Architectural Rules

### 1. Zero `eval()` Bridges in Rust Components
- **Forbidden:** Constructing JavaScript snippets inside Rust strings and passing them to a runtime evaluator.
- **Required:** Move every browser capability (camera QR scanning, wallet-standard event listeners, WebGL/map lifecycle hooks, clipboard access) into **static, audited ES modules** served under `'self'` and bound via `wasm-bindgen` / `web-sys` typed FFI.

### 2. CSP Directive Matrix

| Directive | Recommended Policy | Rationale |
|---|---|---|
| `default-src` | `'self'` | Fail-closed baseline for all resource types. |
| `script-src` | `'self' 'wasm-unsafe-eval'` | Allows WASM instantiation without enabling JS `eval()` or inline `<script>`. |
| `style-src` | `'self' 'unsafe-inline'` *(or nonce)* | Supports scoped reactive style injection only if required; prefer static CSS files + custom properties. |
| `connect-src` | `'self' https://<rpc-gateway> wss://<ws-host>` | Explicit allowlist for API, WebSocket, and RPC origins. |
| `worker-src` | `'self' blob:` | Required by WebGL / vector-map tile workers without weakening `script-src`. |
| `img-src` | `'self' data: blob: https://<tile-cdn>` | Supports local assets, blob previews (KYC/document blobs), and map tiles without wildcard `*`. |
| `object-src` | `'none'` | Blocks legacy plugin execution surfaces. |
| `frame-ancestors` | `'none'` | Prevents clickjacking across institutional dashboards. |

### 3. Pre-WASM Routing & Auth Isolation
- Ensure public static assets and pre-WASM shell scripts do not leak authenticated route state or embed inline event handlers (`onclick="..."`), preserving strict CSP compatibility on first paint.
- When integrating third-party standards like Solana Actions / Blinks, isolate CORS headers (`Access-Control-Allow-Origin: *` without credentials) strictly to public action routes rather than relaxing global API CORS policies.

---

## Verification Checklist

1. `grep` CI gate rejects any occurrence of dynamic JS `eval` wrappers in Rust frontend crates.
2. Proxy/gateway CSP configurations are asserted in CI to contain `'wasm-unsafe-eval'` and **never** `'unsafe-eval'`.
3. Browser console verification confirms zero CSP violation reports across WebGL maps, camera bridges, wallet adapters, and lazy-fetched i18n JSON payloads.
