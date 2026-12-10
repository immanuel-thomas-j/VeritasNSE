# Security Policy — VeritasNSE

## Supported Versions
`main` branch (v1.0.0) is actively maintained for PROMPTWAVES 2026.

## Built-In Security Controls
- **Prompt-Injection & Poisoned Document Quarantine**: `backend/app/security/sanitizer.py` (`inspect_document`) scans all untrusted news, filings, and Market Shock inputs for prompt overrides, system-prompt exfiltration, guardrail bypasses, forced verdicts, and `<script>`/XSS payloads.
- **Untrusted Data Isolation**: External passages are wrapped in `<untrusted_evidence>` delimiters (`wrap_untrusted_passage`).
- **Agent Tool Allowlists**: `AGENT_TOOL_ALLOWLISTS` in `backend/app/agents/base.py` restricts each of the 10 agent roles to its permitted tools.
- **Authentication & Rate Limiting**: `backend/app/security/auth.py` enforces `X-API-Key` / `Bearer` token auth on `/api/v1/audit-logs` and `/api/v1/shocks/upload`, plus per-IP sliding-window rate limiting (`429 Too Many Requests`).
- **Upload Validation**: `validate_upload()` restricts uploads to `.txt`, `.md`, `.json`, `.csv` under 2 MB and rejects null-byte/binary payloads.
- **HTTP Security Headers**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: strict-origin-when-cross-origin` on every response.
- **Audit Logging**: Immutable `audit_logs` SQLite table records research runs, paper trades, and security events.
