"""Automated WCAG 2.2 AA accessibility and regional language verification tests."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def test_wcag_landmarks_aria_and_skip_link_present():
    app_tsx = (ROOT / "frontend" / "src" / "App.tsx").read_text(encoding="utf-8")
    styles_css = (ROOT / "frontend" / "src" / "styles.css").read_text(encoding="utf-8")
    index_html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")

    assert 'lang="en"' in index_html
    assert 'className="skip-link"' in app_tsx
    assert 'id="main-content"' in app_tsx
    assert 'role="tablist"' in app_tsx
    assert 'role="tab"' in app_tsx
    assert 'aria-live="polite"' in app_tsx
    assert 'role="dialog"' in app_tsx
    assert 'aria-modal="true"' in app_tsx
    assert 'aria-controls="a11y-panel"' in app_tsx
    assert ":focus-visible" in styles_css
    assert "prefers-reduced-motion" in styles_css
    assert ".a11y-high-contrast" in styles_css


def test_all_10_indian_regional_languages_configured():
    app_tsx = (ROOT / "frontend" / "src" / "App.tsx").read_text(encoding="utf-8")
    for locale in ["en-IN", "hi-IN", "ta-IN", "te-IN", "kn-IN", "ml-IN", "mr-IN", "bn-IN", "gu-IN", "pa-IN"]:
        assert locale in app_tsx, f"Missing regional speech locale {locale}"
