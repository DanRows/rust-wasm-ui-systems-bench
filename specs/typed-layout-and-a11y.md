# Specification: Compile-Time Typed Layout, Logical-CSS RTL, and Panic-Free Accessibility in WASM

## 1. The Zero-Tailwind Typed Layout Philosophy

Utility-class string concatenation (`"flex flex-col gap-4 p-6 ..."`) defeats Rust's strongest advantage: **compile-time verification**.

Instead of untyped string tokens, a typed Rust UI system expresses layout, spacing, typography, and intent as algebraic types (`enum` / `struct`):

- **Exhaustive Variants:** Spacing, radii, elevation, and semantic colors map to finite design-system enums rather than arbitrary hex codes or ad-hoc inline pixels.
- **Responsive Value Abstraction:** Breakpoint-aware properties (`Responsive<T>`) resolve cleanly to CSS variables or layout rules without duplicating JSX/RSX trees.
- **CI UI-Debt Guardrails:** Automated static checks fail builds when raw hex literals or unapproved inline styles leak into application pages outside the design-system layer.

---

## 2. Logical CSS for 9-Language Parity & RTL

Supporting both Left-to-Right (LTR) scripts and Right-to-Left (RTL) scripts (e.g., Arabic) without maintaining separate stylesheets requires strict adherence to **CSS Logical Properties**:

| Physical Property (Avoid) | Logical Property (Enforce) | Benefit |
|---|---|---|
| `margin-left` / `margin-right` | `margin-inline-start` / `margin-inline-end` | Automatic mirroring when `dir="rtl"` is active on `<html>`. |
| `padding-left` / `padding-right` | `padding-inline-start` / `padding-inline-end` | Consistent alignment in tables, badges, and drawers. |
| `left` / `right` | `inset-inline-start` / `inset-inline-end` | Correct positioning for modals, tooltips, and floating menus. |
| `text-align: left` | `text-align: start` | Natural reading flow across all 9 locales. |

### Localization Integrity Guardrail
Automated parity checks validate **100% key parity** across all language files and verify that every dynamic interpolation placeholder (e.g., `{amount}`, `{asset}`) survives translation identically—preventing runtime formatting errors in WASM.

---

## 3. Panic-Free WCAG 2.1 AA Overlays in WebAssembly

In Rust compiled to WASM (`panic = "abort"`), a single `.unwrap()` or `.expect()` inside a DOM event handler or 3D/WebGL render loop **terminates the entire browser WASM instance**, freezing the UI permanently until page reload.

### Mandatory Defensive Patterns
1. **Zero Panics in UI & WebGL Crates:**
   Enforce `#![deny(clippy::unwrap_used)]` / static checks across design-system overlays and WebGL rendering modules; propagate failures via `Option` / `Result` or render an isolated `ErrorBoundary` fallback.
2. **Deterministic `FocusTrap` for Modals & Drawers:**
   - Generate unique per-instance IDs for `aria-labelledby` / `aria-describedby` to avoid collisions when nested overlays mount.
   - Capture `document.activeElement` before opening, cycle `Tab` / `Shift+Tab` strictly across focusable descendants, handle `Escape` cleanly, and restore focus to the trigger element on unmount.
3. **Resilient Real-Time Transports:**
   - WebSocket clients use bounded exponential backoff with jitter rather than tight reconnect loops.
   - Media hardware hooks (such as webcam QR scanners) explicitly stop all `MediaStreamTrack` handles on component drop/unmount.
