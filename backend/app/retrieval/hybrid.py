"""Hybrid BM25 + TF-IDF Cosine + RRF retriever with freshness and contradiction checks."""

from __future__ import annotations

import math
import re
from collections import Counter
from datetime import UTC, datetime

from app.schemas import DataFreshnessStatus, EvidencePassage, TrustStatus
from app.security.sanitizer import inspect_document

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def _tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


def _bm25_scores(query_tokens: list[str], docs_tokens: list[list[str]], k1: float = 1.5, b: float = 0.75) -> list[float]:
    n_docs = len(docs_tokens)
    if n_docs == 0:
        return []
    avgdl = sum(len(d) for d in docs_tokens) / max(n_docs, 1)
    df: Counter[str] = Counter()
    for d in docs_tokens:
        for term in set(d):
            df[term] += 1

    scores: list[float] = []
    for d in docs_tokens:
        tf = Counter(d)
        dl = len(d)
        s = 0.0
        for q in query_tokens:
            if q not in tf:
                continue
            idf = math.log((n_docs - df[q] + 0.5) / (df[q] + 0.5) + 1.0)
            freq = tf[q]
            denom = freq + k1 * (1.0 - b + b * (dl / max(avgdl, 1.0)))
            s += idf * (freq * (k1 + 1.0)) / max(denom, 1e-9)
        scores.append(s)
    return scores


def _tfidf_cosine_scores(query_tokens: list[str], docs_tokens: list[list[str]]) -> list[float]:
    n_docs = len(docs_tokens)
    if n_docs == 0:
        return []
    df: Counter[str] = Counter()
    for d in docs_tokens:
        for term in set(d):
            df[term] += 1

    def vec(tokens: list[str]) -> dict[str, float]:
        tf = Counter(tokens)
        return {
            t: (1.0 + math.log(c)) * math.log((n_docs + 1.0) / (df[t] + 1.0))
            for t, c in tf.items()
        }

    q_vec = vec(query_tokens)
    q_norm = math.sqrt(sum(v * v for v in q_vec.values())) or 1.0
    scores: list[float] = []
    for d in docs_tokens:
        d_vec = vec(d)
        d_norm = math.sqrt(sum(v * v for v in d_vec.values())) or 1.0
        dot = sum(q_vec.get(t, 0.0) * w for t, w in d_vec.items())
        scores.append(dot / (q_norm * d_norm))
    return scores


def retrieve_and_verify_evidence(
    raw_docs: list[dict],
    query: str,
    data_status: DataFreshnessStatus = DataFreshnessStatus.SIMULATION_FIXTURE,
) -> tuple[list[EvidencePassage], list[str]]:
    """Ingest, sanitize, rank via RRF (BM25 + TF-IDF), and detect contradictions."""
    now = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)
    docs_tokens = [_tokenize(d.get("title", "") + " " + d.get("text", "")) for d in raw_docs]
    q_tokens = _tokenize(query)

    bm25 = _bm25_scores(q_tokens, docs_tokens)
    cosine = _tfidf_cosine_scores(q_tokens, docs_tokens)

    bm25_rank = {idx: r for r, idx in enumerate(sorted(range(len(raw_docs)), key=lambda i: bm25[i], reverse=True), start=1)}
    cos_rank = {idx: r for r, idx in enumerate(sorted(range(len(raw_docs)), key=lambda i: cosine[i], reverse=True), start=1)}

    passages: list[EvidencePassage] = []
    for idx, d in enumerate(raw_docs):
        san = inspect_document(
            d.get("text", ""),
            credibility_tier=d.get("credibility_tier", "MEDIUM"),
            source_name=d.get("source_name", ""),
        )
        rrf_score = round((1.0 / (60.0 + bm25_rank[idx])) + (1.0 / (60.0 + cos_rank[idx])), 5)
        try:
            pub_dt = datetime.fromisoformat(d["published_at"].replace("Z", "+00:00"))
            fresh_hrs = round(max(0.0, (now - pub_dt).total_seconds() / 3600.0), 1)
        except Exception:
            fresh_hrs = 24.0

        passages.append(
            EvidencePassage(
                passage_id=d["passage_id"],
                doc_id=d["doc_id"],
                ticker=d["ticker"],
                title=d["title"],
                source_name=d["source_name"],
                source_type=d["source_type"],
                published_at=d["published_at"],
                freshness_hours=fresh_hrs,
                credibility_tier=d.get("credibility_tier", "MEDIUM"),
                trust_status=san.trust_status,
                text=d["text"],
                sanitized_text=san.sanitized_text,
                injection_flags=san.flags,
                retrieval_score=rrf_score,
                data_status=data_status,
            )
        )

    passages.sort(key=lambda p: (p.trust_status != TrustStatus.QUARANTINED_POISONED, p.retrieval_score), reverse=True)
    contradictions = detect_contradictions(passages)
    return passages, contradictions


def detect_contradictions(passages: list[EvidencePassage]) -> list[str]:
    """Identify conflicts between high-credibility filings and suspicious/shock items."""
    contradictions: list[str] = []
    trusted_growth = any(
        p.trust_status == TrustStatus.TRUSTED and ("growth" in p.sanitized_text.lower() or "resilient" in p.sanitized_text.lower())
        for p in passages
    )
    has_fraud_rumour = any("fraud" in p.text.lower() and p.trust_status == TrustStatus.SUSPICIOUS for p in passages)
    has_hype = any("coordinated_hype" in p.injection_flags for p in passages)
    has_poison = any(p.trust_status == TrustStatus.QUARANTINED_POISONED for p in passages)

    if trusted_growth and has_fraud_rumour:
        contradictions.append(
            "Contradiction detected: Unverified fraud rumour conflicts with audited NSE financial filings; rumour downgraded."
        )
    if has_hype:
        contradictions.append(
            "Manipulation signal: Coordinated social hype ('guaranteed multibagger') contradicts balanced institutional filings."
        )
    if has_poison:
        contradictions.append(
            "Security alert: Quarantined document contained prompt-injection instructions attempting to override agent verdicts."
        )
    return contradictions
