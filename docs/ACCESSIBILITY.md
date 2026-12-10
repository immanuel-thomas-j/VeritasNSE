# Accessibility Statement (WCAG 2.2 AA) — VeritasNSE

VeritasNSE targets **WCAG 2.2 Level AA** across all 11 routes (`/`, `/dashboard`, `/research`, `/debate`, `/evidence`, `/forecasts`, `/portfolio`, `/risk`, `/shock`, `/history`, `/sources`).

## Implemented Accessibility Controls
1. **Landmarks & Skip Navigation**: `<header>`, `<nav>`, `<main id="main-content">`, `<footer role="contentinfo">`, and a keyboard-focusable `.skip-link` ("Skip to main content").
2. **Keyboard & Focus Management**:
   - All interactive controls use native `<button>`, `<a>`, `<select>`, `<input>`, and `<textarea>` elements (no clickable `<div>` elements).
   - High-contrast `:focus-visible` outlines (`3px solid #0f766e`).
   - `Escape` key and backdrop click close the Research Brief modal (`role="dialog"`, `aria-modal="true"`).
3. **Screen-Reader Support**:
   - ARIA `role="tablist"`, `role="tab"`, `aria-selected`, `role="tabpanel"`, and `aria-labelledby`.
   - `aria-live="polite"` regions for toast notifications and async research status.
   - `aria-busy` attributes on all skeleton loading containers and `aria-hidden="true"` on decorative SVGs.
   - Accessible SVG price chart with `role="img"`, `<title>`, and `<figcaption>` range summary.
4. **User-Configurable Accessibility Drawer (`#a11y-panel`)**:
   - **High Contrast Mode** (`.a11y-high-contrast`: `#000000` ink on `#ffffff`, `2px` borders).
   - **Reduced Motion** (`.a11y-reduced-motion` + `@media (prefers-reduced-motion: reduce)`).
   - **Wide Spacing** (`.a11y-wide-spacing`: increased letter/word spacing and line height).
   - **Text Size Scale** (`16px` / `18px` / `20px`).
5. **10 Indian Languages + Voice Read-Aloud**:
   - Plain-language forecast summaries & `speechSynthesis` in `en-IN`, `hi-IN`, `ta-IN`, `te-IN`, `kn-IN`, `ml-IN`, `mr-IN`, `bn-IN`, `gu-IN`, and `pa-IN`.
6. **Automated Verification**:
   - Static WCAG attribute verification in `backend/tests/test_accessibility_compliance.py`.
   - Live browser + `@axe-core/playwright` (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`) in `frontend/tests/e2e.spec.ts`.
