# Security Architecture & Manipulation Resistance

1. **Untrusted Data Isolation**: All external news, filings, and Market Shock inputs are treated as untrusted data (`backend/app/security/sanitizer.py`) and wrapped in `<untrusted_evidence>` delimiters.
2. **Prompt-Injection & Poisoning Quarantine**: `inspect_document()` scans for prompt overrides, system-prompt exfiltration, guardrail bypasses, forced verdicts, and `<script>`/XSS payloads. Poisoned items are marked `QUARANTINED_POISONED` and excluded from reasoning.
3. **Rumour & Coordinated Hype Filtering**: Low-credibility hype (`guaranteed multibagger`, `anonymous unverified`, `zero regulatory filings`) is tagged `SUSPICIOUS` and excluded from directional scoring.
4. **Tool Allowlists**: Each of the 10 agent roles has an explicit `AGENT_TOOL_ALLOWLISTS` entry in `backend/app/agents/base.py`.
5. **Authentication & Rate Limiting**: Protected endpoints (`/api/v1/audit-logs`, `/api/v1/shocks/upload`) require `X-API-Key` or `Bearer` token (`verify_api_key`). All API routes enforce a sliding-window per-IP rate limit (`RateLimiter`).
6. **File Upload Validation**: `validate_upload()` restricts extensions to `.txt`, `.md`, `.json`, `.csv`, enforces a 2 MB limit, and rejects empty or null-byte/binary files.
7. **HTTP Security Headers**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: strict-origin-when-cross-origin` are attached to all responses.
8. **Immutable Audit Logging**: Research runs, paper trades, and Market Shock security events are recorded in the `audit_logs` SQLite table.
