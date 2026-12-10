# Accessibility Statement (WCAG 2.2 AA) — VeritasNSE

VeritasNSE targets **WCAG 2.2 Level AA** across all 11 routes (`/`, `/dashboard`, `/research`, `/debate`, `/evidence`, `/forecasts`, `/portfolio`, `/risk`, `/shock`, `/history`, `/sources`).

See also [docs/ACCESSIBILITY.md](docs/ACCESSIBILITY.md).

## Key Accessibility Features
- **Semantic Landmarks & Skip Link**: `<header>`, `<nav>`, `<main id="main-content">`, `<footer role="contentinfo">`, and `.skip-link`.
- **Animated Accessibility Modal (`#a11y-panel`)**: High Contrast Mode, Reduced Motion (`prefers-reduced-motion`), Wide Text Spacing, and Text Size Scale (`16px` / `18px` / `20px`).
- **10 Indian Languages + Voice Read-Aloud**: `en-IN`, `hi-IN`, `ta-IN`, `te-IN`, `kn-IN`, `ml-IN`, `mr-IN`, `bn-IN`, `gu-IN`, and `pa-IN` via `speechSynthesis`.
- **Automated Verification**: `backend/tests/test_accessibility_compliance.py` and `frontend/tests/e2e.spec.ts` (`@axe-core/playwright`).
