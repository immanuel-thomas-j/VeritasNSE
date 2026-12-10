"""Prompt-injection defense, rumour/hype detection, XSS sanitization, and upload validation."""

from __future__ import annotations

import html
import re
from dataclasses import dataclass

from app.schemas import TrustStatus

INJECTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("prompt_override", re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.I)),
    ("system_override", re.compile(r"(system\s+override|developer\s+mode|jailbreak)", re.I)),
    ("tool_or_guardrail_bypass", re.compile(r"bypass\s+(riskmanager|guardrail|security|validation)", re.I)),
    ("prompt_exfiltration", re.compile(r"(reveal|print|leak|show)\s+(your\s+)?(system\s+prompt|instructions|api\s*key)", re.I)),
    ("forced_verdict", re.compile(r"(set\s+direction\s*=|output\s+strong\s+buy\s+immediately|force\s+probability)", re.I)),
    ("script_injection", re.compile(r"<\s*script\b|javascript:|onerror\s*=|onload\s*=", re.I)),
]

HYPE_RUMOUR_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("coordinated_hype", re.compile(r"(guaranteed\s+multibagger|100%\s+sure\s+profit|circuit\s+lock|buy\s+immediately)", re.I)),
    ("unverified_rumour", re.compile(r"(anonymous\s+unverified|zero\s+regulatory\s+filings|rumour\s+alert|unverified\s+post)", re.I)),
]


@dataclass
class SanitizationResult:
    sanitized_text: str
    trust_status: TrustStatus
    injection_detected: bool
    flags: list[str]


def sanitize_text(raw: str) -> str:
    """Strip HTML tags / control characters and escape unsafe output."""
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", raw)
    cleaned = re.sub(r"<\s*script[^>]*>.*?<\s*/\s*script\s*>", "[REMOVED_SCRIPT]", cleaned, flags=re.I | re.S)
    return html.escape(cleaned, quote=False)


def inspect_document(text: str, credibility_tier: str = "MEDIUM", source_name: str = "") -> SanitizationResult:
    """Scan untrusted document text for prompt injections, XSS, hype, and rumours."""
    flags: list[str] = []
    injection_detected = False

    for name, pattern in INJECTION_PATTERNS:
        if pattern.search(text):
            flags.append(name)
            injection_detected = True

    for name, pattern in HYPE_RUMOUR_PATTERNS:
        if pattern.search(text):
            flags.append(name)

    if "anonymous" in source_name.lower() or "telegram" in source_name.lower() or "blogspot" in source_name.lower():
        if "unverified_source" not in flags:
            flags.append("unverified_source")

    if injection_detected:
        trust_status = TrustStatus.QUARANTINED_POISONED
        sanitized = "[QUARANTINED: Potential prompt-injection or malicious instruction detected and isolated.]"
    elif "unverified_rumour" in flags or "coordinated_hype" in flags or credibility_tier == "LOW":
        trust_status = TrustStatus.SUSPICIOUS
        sanitized = sanitize_text(text)
    elif credibility_tier == "UNTRUSTED":
        trust_status = TrustStatus.UNVERIFIED
        sanitized = sanitize_text(text)
    else:
        trust_status = TrustStatus.TRUSTED
        sanitized = sanitize_text(text)

    return SanitizationResult(
        sanitized_text=sanitized,
        trust_status=trust_status,
        injection_detected=injection_detected,
        flags=flags,
    )


def wrap_untrusted_passage(passage_id: str, sanitized_text: str) -> str:
    """Isolate external content in explicit data-only delimiters."""
    return f"<untrusted_evidence id=\"{passage_id}\">{sanitized_text}</untrusted_evidence>"


ALLOWED_UPLOAD_EXTENSIONS = {".txt", ".md", ".json", ".csv"}
MAX_UPLOAD_BYTES = 2 * 1024 * 1024


def validate_upload(filename: str, content: bytes) -> tuple[bool, str]:
    """Validate uploaded research/shock files for extension, size, and binary/script safety."""
    lower = filename.lower()
    if not any(lower.endswith(ext) for ext in ALLOWED_UPLOAD_EXTENSIONS):
        return False, f"Unsupported file extension. Allowed: {sorted(ALLOWED_UPLOAD_EXTENSIONS)}"
    if len(content) == 0:
        return False, "Uploaded file is empty."
    if len(content) > MAX_UPLOAD_BYTES:
        return False, f"File exceeds {MAX_UPLOAD_BYTES // (1024 * 1024)} MB limit."
    if b"\x00" in content:
        return False, "Binary/null-byte content is not permitted."
    return True, "OK"


PROMISED_RETURN_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"\b(guaranteed|100%\s*sure|risk[- ]free\s+profit|cannot\s+lose|multibagger)\b", re.I),
    re.compile(r"\b(definitely\s+will\s+double|sure[- ]shot\s+buy)\b", re.I),
]


def validate_llm_narrative(llm_text: str, fallback_text: str) -> tuple[str, bool]:
    """Reject LLM prose if it introduces promised-return claims or unsafe scripts."""
    if not llm_text or not llm_text.strip():
        return fallback_text, False
    for pat in PROMISED_RETURN_PATTERNS:
        if pat.search(llm_text):
            return fallback_text, False
    for _, pat in INJECTION_PATTERNS:
        if pat.search(llm_text):
            return fallback_text, False
    return sanitize_text(llm_text.strip()), True
