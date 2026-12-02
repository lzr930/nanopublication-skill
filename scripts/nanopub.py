"""Nanopublication extraction from a parsed scientific PDF.

Each output item is a small, falsifiable assertion with:
- a subject / controlled predicate / object,
- the minimal source sentence and its page/bbox anchor,
- provenance back to the paper and section,
- a confidence basis and explicit quality flags.

The extractor is deliberately conservative. It never turns a whole abstract
into one "claim"; if a sentence cannot yield a subject and relation, it records
the limitation instead of inventing structure.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from collections import Counter
from typing import Any, Dict, Iterable, List, Optional, Tuple

RELATION_PATTERNS: List[Tuple[str, str]] = [
    ("outperforms", r"\b(?:outperform(?:s|ed)?|better than|faster than|slower than|superior to|surpass(?:es|ed)?)\b"),
    ("associated_with", r"\b(?:associat(?:ed|ion)|correlat(?:ed|ion)|related to|predict(?:s|ed|ive)?)\b"),
    ("causes", r"\b(?:caus(?:e|es|ed|al)|lead(?:s|ing)? to|result(?:s|ed)? in)\b"),
    ("improves", r"\b(?:improv(?:e|es|ed|ement)|increase(?:s|d)?|higher|gain(?:s|ed)?|boost(?:s|ed)?)\b"),
    ("reduces", r"\b(?:reduc(?:e|es|ed|tion)|decreas(?:e|es|ed)|lower|drop(?:s|ped)?|mitigat(?:e|es|ed))\b"),
    ("achieves", r"\b(?:achiev(?:e|es|ed)|attain(?:s|ed)?|reach(?:es|ed)?)\b"),
    ("enables", r"\b(?:enabl(?:e|es|ed)|allow(?:s|ed)?|support(?:s|ed)?|facilitat(?:e|es|ed))\b"),
    ("requires", r"\b(?:requir(?:e|es|ed)|depend(?:s|ed)? on|need(?:s|ed)?)\b"),
    ("uses", r"\b(?:us(?:e|es|ed|ing)|employ(?:s|ed|ing)?|leverag(?:e|es|ed)|based on)\b"),
    ("defines", r"\b(?:defin(?:e|es|ed)|refer(?:s|red)? to|is called|we call)\b"),
    ("measures", r"\b(?:measur(?:e|es|ed)|quantif(?:y|ies|ied)|estimate(?:s|d)?)\b"),
    ("introduces", r"\b(?:introduc(?:e|es|ed)|propos(?:e|es)|present(?:s|ed)?|describ(?:e|es|ed))\b"),
    ("reports", r"\b(?:report(?:s|ed)?|find(?:s|ings)?|show(?:s|n)?|demonstrat(?:e|es|ed)|observ(?:e|es|ed)|suggest(?:s|ed)?|indicat(?:e|es|ed))\b"),
]

NUMERIC = re.compile(
    r"\b\d+(?:\.\d+)?\s*%(?![A-Za-z])"
    r"|\b\d+(?:\.\d+)?\s*(?:mg|kg|ml|mL|mm|cm|ms|MHz|kHz|GHz|MPa|kPa|°C|Hz|times|pages?|articles?|seconds?|minutes?|hours?|s|x)(?![A-Za-z])"
    r"|\b\d+\.\d+\b|\bp\s*[<=>]\s*0?\.\d+|\bn\s*=\s*\d+",
    re.I,
)

ROLE_PATTERNS = [
    ("abstract", r"^abstract$"),
    ("introduction", r"introduction|background|引言"),
    ("related", r"related work|literature review"),
    ("method", r"method|methodology|approach|materials and methods|experimental|方法"),
    ("results", r"result|evaluation|experiment|结果"),
    ("discussion", r"discussion|讨论"),
    ("conclusion", r"conclusion|concluding|summary|结论"),
    ("references", r"reference|bibliography|参考文献"),
]

STOP_SUBJECTS = {"we", "our", "this", "this study", "this paper", "the study", "the paper", "it", "they", "results", "findings"}
ABBREV = re.compile(r"\b(?:e\.g|i\.e|et al|Fig|Figs|Eq|Eqs|Dr|Prof|vs|etc|Sec|Ref)\.$", re.I)


def load_json(path: str, default: Any = None) -> Any:
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return default


def write_json(path: str, obj: Any) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)


def clean(text: Any) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def norm(text: str) -> str:
    return re.sub(r"\W+", "", clean(text).lower())[:240]


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def split_sentences(text: str) -> List[str]:
    text = clean(text)
    if not text:
        return []
    protected: List[str] = []

    def hold(m: re.Match) -> str:
        protected.append(m.group(0))
        return f"__ABBR{len(protected) - 1}__"

    text = ABBREV.sub(hold, text)
    parts = re.split(r"(?<=[.!?。！？])\s+(?=[A-Z0-9(\[\u4e00-\u9fff])", text)
    out: List[str] = []
    for part in parts:
        for i, value in enumerate(protected):
            part = part.replace(f"__ABBR{i}__", value)
        part = clean(part)
        if part:
            out.append(part)
    return out


def split_clauses(sentence: str) -> List[str]:
    """Split only semicolons and explicit contrast/conjunction clauses that each
    carry their own claim cue. This avoids splitting 'between A and B'."""
    sentence = clean(sentence)
    if len(sentence) < 70:
        return [sentence]
    if ";" in sentence:
        parts = [clean(x) for x in sentence.split(";") if clean(x)]
        if len(parts) > 1 and all(len(x) >= 25 for x in parts):
            return parts
    parts = re.split(r"\s+(?:whereas|while|but)\s+", sentence, flags=re.I)
    if len(parts) == 2 and all(len(x) >= 30 and find_relation(x)[0] for x in parts):
        return [clean(x) for x in parts]
    return [sentence]


def section_role(title: str) -> str:
    low = clean(title).lower()
    for role, pattern in ROLE_PATTERNS:
        if re.search(pattern, low, re.I):
            return role
    return "other"


def build_segments(document: Dict[str, Any]) -> List[Dict[str, Any]]:
    sections = {s.get("id"): s for s in document.get("sections", [])}
    out: List[Dict[str, Any]] = []
    for index, block in enumerate(document.get("blocks", [])):
        text = clean(block.get("text"))
        btype = block.get("type", "paragraph")
        if not text or btype in ("heading", "reference", "formula", "title", "authors", "affiliation", "caption"):
            continue
        if btype not in ("paragraph", "abstract", "other"):
            continue
        sid = block.get("section_id") or ""
        sec = sections.get(sid, {})
        out.append({
            "seg_id": f"S{len(out) + 1:03d}",
            "block_id": block.get("id"),
            "type": btype,
            "text": text,
            "page": block.get("page"),
            "bbox": block.get("bbox"),
            "section_id": sid,
            "section_title": sec.get("title", ""),
            "section_path": sec.get("path", ""),
            "role": section_role(sec.get("title", "")),
            "order": block.get("reading_order", index),
        })
    return out


def find_relation(text: str) -> Tuple[Optional[str], Optional[re.Match]]:
    """Pick the earliest relation cue, not the first pattern in table order.

    A later clause must not outrank the main verb merely because its relation
    happens to sit higher in RELATION_PATTERNS.
    """
    best: Optional[Tuple[str, re.Match]] = None
    for canonical, pattern in RELATION_PATTERNS:
        m = re.search(pattern, text, re.I)
        if m and (best is None or m.start() < best[1].start()):
            best = (canonical, m)
    return best if best else (None, None)


def main_clause(text: str) -> str:
    """Remove sentence-initial framing so the relation is read from the main clause."""
    text = clean(text)
    text = re.sub(r"^\d+(?=[A-Z])", "", text)
    text = re.sub(r"\([^()]*\)", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"^(?:In this work|In this paper|In this section|In the former task|In the latter task|Here)\s*,?\s+", "", text, flags=re.I)
    m = re.match(r"^(?:In|For|On|During|After|Before|Within|Across|Under|With|Without|Similar to|Unlike|Compared with|As|By)\b[^,]{0,55},\s*", text, flags=re.I)
    if m and len(m.group(0).split()) <= 9:
        text = text[m.end():]
    text = re.sub(r"^(?:While|Although|Though|Whereas)\b[^,]{0,160},\s*", "", text, flags=re.I)
    text = re.sub(r"^(?:However|Moreover|Furthermore|Additionally|Therefore|Thus|Hence|In contrast|By contrast|Specifically|Finally|First|Second|Third),?\s+", "", text, flags=re.I)
    return text.strip()


def strip_framing(text: str) -> str:
    patterns = [
        r"^(?:we|our (?:study|results?|findings?)|this (?:study|paper)|the (?:study|paper)|results?|findings?)\s+(?:find|finds|show|shows|demonstrate|demonstrates|report|reports|observe|observes|suggest|suggests|indicate|indicates|reveal|reveals|confirm|confirms)\s+(?:that\s+)?",
        r"^it (?:was|is) (?:found|shown|observed|suggested|reported)\s+that\s+",
        r"^(?:together|collectively),?\s+",
    ]
    for pattern in patterns:
        text = re.sub(pattern, "", text, flags=re.I).strip()
    return text


def clean_entity(text: str, max_len: int = 180) -> str:
    text = clean(text)
    text = re.sub(r"^[,;:.\-–—\s]+|[,;:.\-–—\s]+$", "", text)
    text = re.sub(r"^(?:that|the|a|an|to|of|in|on|for|with|by|from|as|proposed|new|present)\s+", "", text, flags=re.I)
    text = re.sub(r"^(?:in|for|on|during|after|before|within|across|under|with|without|similar to|unlike|compared with|as|by)\s+(?:the|this|these|our|a|an)\s+", "", text, flags=re.I)
    text = re.sub(r"^(?:successfully|significantly|also|only|often|typically|further|still)\s+", "", text, flags=re.I)
    text = re.sub(r"\s+(?:this|it|they)$", "", text, flags=re.I)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_len:
        text = text[:max_len].rsplit(" ", 1)[0]
    return text


def guess_entity_type(label: str) -> str:
    low = label.lower()
    if re.search(r"\b(?:method|model|algorithm|framework|pipeline|parser|classifier|network|approach|system)\b", low):
        return "method"
    if re.search(r"\b(?:dataset|corpus|sample|participants?|patients?|images?|articles?|records?)\b", low):
        return "data"
    if re.search(r"\b(?:accuracy|precision|recall|f1|error|score|rate|mean|median|percentage|performance|latency|time)\b", low):
        return "metric"
    if re.search(r"\b(?:increase|decrease|improvement|reduction|effect|association|relationship)\b", low):
        return "finding"
    return "concept"


def numeric_value(text: str) -> Optional[str]:
    m = NUMERIC.search(text)
    return m.group(0) if m else None


def conditions_for(text: str) -> List[str]:
    out: List[str] = []
    for m in re.finditer(r"\b(?:when|under|with|for|among|in|on|compared with|compared to|after|before|during)\b[^,.;]{3,90}", text, re.I):
        value = clean(m.group(0))
        if 5 <= len(value) <= 100 and value.lower() not in (x.lower() for x in out):
            out.append(value)
    return out[:3]


def direct_evidence(role: str) -> bool:
    return role in ("abstract", "results", "conclusion")


def make_assertion(sentence: str, seg: Dict[str, Any], paper: Dict[str, Any], ordinal: int) -> Optional[Dict[str, Any]]:
    sentence = clean(sentence)
    if len(sentence) < 35 or sentence.endswith("?"):
        return None
    if re.match(r"^(?:figure|table|fig\.|tab\.)\s*\d+", sentence, re.I):
        return None
    if re.search(r"\b(?:future work|we believe|we hope|might|may|could|would|should|it is possible)\b", sentence, re.I) and not NUMERIC.search(sentence):
        # Keep it only as a low-confidence claim if it still has a relation.
        pass

    core = main_clause(strip_framing(sentence))
    relation, match = find_relation(core)
    if not relation or not match:
        return None

    subject_raw = core[:match.start()].strip(" ,;:")
    object_raw = core[match.end():].strip(" ,;:")
    subject = clean_entity(subject_raw)
    obj = clean_entity(object_raw)
    obj = re.sub(r"^(?:off|down|up|out)\s+", "", obj, flags=re.I)
    obj = re.split(r"\s+(?:and therefore|and thus|and may|and can|but|whereas|while)\s+", obj, maxsplit=1, flags=re.I)[0].strip(" ,;:")
    if relation in ("introduces", "reports", "uses") and re.match(r"^(?:section|fig(?:ure)?|table|eq(?:uation)?)\b", obj, re.I):
        return None
    flags: List[str] = []
    negation = bool(re.search(r"\b(?:does not|did not|is not|was not|not|no|never|without)\b", subject_raw, re.I)) or bool(
        re.match(r"^(?:no|not|never|without)\b", object_raw, re.I)
    )

    if relation == "associated_with":
        subject = re.sub(r"\s+(?:is|are|was|were)\s+associated\s+with\s+.*$", "", subject, flags=re.I).strip()
    subject = re.sub(r"\s+(?:also|however|thus|therefore|hence|been|being)\s*$", "", subject, flags=re.I).strip()
    subject = re.sub(r"\s+(?:is|are|was|were|does|do|did|has|have|had|can|could|may|might|will|would|should)\s*(?:not)?\s*$", "", subject, flags=re.I).strip()
    subject = re.sub(r"\s+(?:can|could|may|might|will|would|should|is|are|was|were|has|have|had)\s+(?:be\s+)?\w+(?:ed|en|ing)?(?:\s+\w+ly)?\s*$", "", subject, flags=re.I).strip()
    if re.search(r"\bwe\b", subject, re.I):
        before = re.split(r",?\s+we\b", subject, maxsplit=1, flags=re.I)[0].strip(" ,;:")
        if before and len(before.split()) <= 4 and before.lower() not in ("this work", "this paper", "this study", "the study", "the paper", "our work"):
            subject = before
        else:
            subject = "study"
    subject = clean_entity(subject)

    if subject.lower() == "code" and re.search(r"\b(?:available|github)\b", obj, re.I):
        return None
    if not subject or subject.lower() in STOP_SUBJECTS:
        subject = "study"
        flags.append("generic_subject")
    if len(subject) > 150:
        subject = subject[-140:].lstrip(" ,;:")
        flags.append("long_subject")
    if not obj:
        obj = "unspecified outcome"
        flags.append("object_missing")
    if len(obj) > 240:
        obj = obj[:230].rsplit(" ", 1)[0]
        flags.append("long_object")

    rel = relation
    polarity = "negative" if (rel == "reduces" or negation) else ("positive" if rel in ("improves", "increases", "achieves", "outperforms", "enables") else "neutral")
    conditions = conditions_for(sentence)
    if re.match(r"^(?:when|under|for|with|in|on|after|before|during)\b", obj, re.I):
        flags.append("object_is_condition")
        if obj not in conditions:
            conditions.insert(0, obj)
        if rel == "uses" and re.match(r"^in\s+", obj, re.I):
            obj = re.sub(r"^in\s+", "", obj, flags=re.I)
        else:
            m_value = re.search(r"\bwith\s+([^,;]{3,90}?\d+(?:\.\d+)?\s*%)", sentence, re.I)
            obj = clean_entity(m_value.group(1)) if m_value else "outcome"
    evidence_type = "direct" if direct_evidence(seg.get("role", "")) else "indirect"
    if evidence_type == "indirect":
        flags.append("indirect_evidence")
    if rel == "reports":
        flags.append("weak_relation")
    if negation:
        flags.append("negation")
    if not NUMERIC.search(sentence):
        flags.append("no_numeric_value")
    if re.search(r"\b(?:all|always|never|any|every)\b", sentence, re.I) and not conditions:
        flags.append("overbroad")
    if re.search(r"\b(?:future work|we believe|we hope|might|may|could|would|should)\b", sentence, re.I):
        flags.append("tentative_language")
    if len(sentence) > 360:
        flags.append("long_claim")

    base = 0.45
    basis = ["explicit_relation"]
    if rel not in ("reports", "introduces"):
        base += 0.12
    if NUMERIC.search(sentence):
        base += 0.15
        basis.append("numeric_value")
    if evidence_type == "direct":
        base += 0.10
        basis.append("direct_section")
    if subject != "study":
        base += 0.05
        basis.append("specific_subject")
    if obj and obj != "unspecified outcome":
        base += 0.03
    for f in ("generic_subject", "object_missing", "object_is_condition", "weak_relation", "overbroad", "tentative_language"):
        if f in flags:
            base -= 0.08
    confidence = round(max(0.20, min(0.95, base)), 2)

    statement = sentence
    np_id = "np:" + sha1(f"{paper.get('sha256','')}\n{norm(statement)}")[:16]
    assertion = {
        "id": np_id,
        "ordinal": ordinal,
        "statement": statement,
        "assertion": {
            "subject": {"label": subject, "entity_type": guess_entity_type(subject)},
            "predicate": rel,
            "object": {"label": obj, "entity_type": guess_entity_type(obj), "value": numeric_value(obj) or numeric_value(sentence)},
            "conditions": conditions,
            "polarity": polarity,
            "relation_type": rel,
        },
        "evidence": {
            "quote": sentence,
            "page": seg.get("page"),
            "bbox": seg.get("bbox"),
            "block_id": seg.get("block_id"),
            "seg_id": seg.get("seg_id"),
            "section_id": seg.get("section_id"),
            "section_title": seg.get("section_title"),
            "section_role": seg.get("role"),
            "evidence_type": evidence_type,
            "minimal_span": True,
        },
        "provenance": {
            "paper": paper,
            "source_file": paper.get("source_file"),
            "source_sha256": paper.get("sha256"),
            "section": {
                "id": seg.get("section_id"),
                "title": seg.get("section_title"),
                "path": seg.get("section_path"),
                "role": seg.get("role"),
            },
            "parser": "pdfdoc/1.0",
            "skill_version": "nanopub-skill/1.0",
        },
        "confidence": {"score": confidence, "basis": basis, "flags": flags},
        "quality_flags": flags,
    }
    return assertion


def extract_year(text: str) -> str:
    """Choose a publication-like year, not a dataset year such as WMT 2014."""
    years = [(m.start(), m.group(0)) for m in re.finditer(r"\b(?:19|20)\d{2}\b", text)]
    if not years:
        return ""
    scored = []
    for pos, year in years:
        ctx = text[max(0, pos - 55): pos + 55].lower()
        score = 0
        if re.search(r"conference|proceedings|nips|neurips|iclr|icml|acl|emnlp|cvpr|aaai|published|copyright|journal|transactions", ctx):
            score += 4
        if re.search(r"arxiv", ctx):
            score += 1
        if re.search(r"wmt|dataset|benchmark|task|corpus|test set|training set", ctx):
            score -= 2
        scored.append((score, pos, year))
    best = max(scored, key=lambda x: (x[0], -x[1]))
    return best[2]


def paper_metadata(document: Dict[str, Any], case: Dict[str, Any]) -> Dict[str, Any]:
    meta = document.get("metadata", {}) or {}
    blocks = document.get("blocks", []) or []
    title = clean(meta.get("title") or "")
    if not title:
        for b in blocks:
            if b.get("type") == "title":
                title = clean(b.get("text"))
                break
    # Many PDFs put the first author into the document title.
    m = re.match(r"^(.*?)\s+([A-Z][\w'’.-]+\s+[A-Z][\w'’.-]+)\s*[∗†‡*]+$", title)
    title_author = ""
    if m:
        title, title_author = clean(m.group(1)), clean(m.group(2))
    title = title or clean(case.get("title") or "") or "Untitled paper"

    authors = clean(meta.get("author") or "")
    if not authors:
        for b in blocks:
            if b.get("type") == "authors":
                authors = clean(b.get("text"))
                break
    if not authors:
        found: List[str] = []
        if title_author:
            found.append(re.sub(r"[∗†‡*]", "", title_author).strip())
        for b in blocks:
            if b.get("page") != 1:
                continue
            t = clean(b.get("text"))
            if re.match(r"^[A-Z][\w'’.-]+(?:\s+[A-Z][\w'’.-]+){1,3}\s*[∗†‡*]+$", t):
                name = re.sub(r"[∗†‡*]", "", t).strip()
                if name and name not in found:
                    found.append(name)
        authors = ", ".join(found)

    first_blocks = [clean(b.get("text")) for b in blocks if b.get("page") in (1, 2)]
    first_text = " ".join(first_blocks)
    year = ""
    candidates = re.findall(r"\b(?:19|20)\d{2}\b", first_text)
    if candidates:
        # Prefer the earliest publication-like year on the first pages; arXiv
        # stamps and PDF creation dates are often later than the paper itself.
        year = extract_year(first_text)
    if not year:
        m = re.search(r"\b(19|20)\d{2}\b", str(meta.get("creationDate", "")) + " " + title + " " + clean(case.get("year", "")))
        if m:
            year = m.group(0)
    doi = ""
    for value in (first_text, clean(meta.get("subject")), title):
        m = re.search(r"\b10\.\d{4,9}/[-._;()/:A-Za-z0-9]+\b", value)
        if m:
            doi = m.group(0).rstrip(".,;")
            break
    venue = clean(meta.get("subject") or "")
    if venue.lower() in ("unspecified", "unknown"):
        venue = ""
    return {
        "title": title,
        "authors": authors,
        "year": year,
        "doi": doi,
        "venue": venue,
        "source_file": document.get("source", ""),
        "sha256": document.get("sha256", ""),
        "pages": document.get("page_count", 0),
    }


def extract(document: Dict[str, Any], case: Dict[str, Any]) -> Dict[str, Any]:
    paper = paper_metadata(document, case)
    segments = build_segments(document)
    candidates: List[Tuple[float, str, Dict[str, Any]]] = []
    seen: set = set()
    section_weight = {"abstract": 4.0, "results": 5.0, "conclusion": 5.0, "discussion": 4.0, "method": 2.2, "introduction": 1.3, "other": 1.0}

    for seg in segments:
        for sent in split_sentences(seg.get("text", "")):
            for clause in split_clauses(sent):
                if len(clause) < 40:
                    continue
                core = strip_framing(clause)
                relation, _ = find_relation(core)
                if not relation:
                    continue
                low = clause.lower()
                if re.search(r"\b(?:we (?:introduce|present|describe) (?:the|a|this) (?:paper|section|article))\b", low):
                    continue
                score = section_weight.get(seg.get("role", "other"), 1.0)
                if NUMERIC.search(clause):
                    score += 2.0
                if relation not in ("reports", "introduces"):
                    score += 1.2
                if re.search(r"\b(?:we|our)\b", low):
                    score += 0.3
                if len(clause) <= 320:
                    score += 0.5
                key = norm(clause)
                if key in seen:
                    continue
                seen.add(key)
                candidates.append((score, clause, seg))

    candidates.sort(key=lambda x: (-x[0], x[2].get("order", 0)))
    assertions: List[Dict[str, Any]] = []
    duplicate_statements = 0
    for score, clause, seg in candidates:
        item = make_assertion(clause, seg, paper, len(assertions) + 1)
        if not item:
            continue
        if any(norm(item["statement"]) == norm(a["statement"]) for a in assertions):
            duplicate_statements += 1
            continue
        assertions.append(item)
        if len(assertions) >= 32:
            break

    # Re-number after filtering so ordinals are contiguous.
    for i, a in enumerate(assertions, 1):
        a["ordinal"] = i

    quotes = [a["evidence"]["quote"] for a in assertions]
    text_all = " ".join(s.get("text", "") for s in segments)
    quote_ok = sum(1 for q in quotes if q and q in text_all)
    source_fields = {k: bool(paper.get(k)) for k in ("title", "authors", "year", "doi", "sha256")}
    source_score = round(sum(source_fields.values()) / len(source_fields), 3)
    relation_counts = Counter(a["assertion"]["relation_type"] for a in assertions)
    flag_counts = Counter(f for a in assertions for f in a.get("quality_flags", []))
    mean_conf = round(sum(a["confidence"]["score"] for a in assertions) / max(1, len(assertions)), 3)

    if not segments:
        status = "failed"
    elif not assertions:
        status = "partial"
    elif len(assertions) < 3 or source_score < 0.6:
        status = "partial"
    else:
        status = "success"

    qa = {
        "assertion_count": len(assertions),
        "assertions_with_evidence": sum(1 for a in assertions if a["evidence"].get("page") is not None and a["evidence"].get("bbox")),
        "evidence_coverage": round(sum(1 for a in assertions if a["evidence"].get("quote")) / max(1, len(assertions)), 3),
        "quote_fidelity": round(quote_ok / max(1, len(quotes)), 3),
        "source_completeness": source_score,
        "source_fields": source_fields,
        "mean_confidence": mean_conf,
        "relation_distribution": dict(sorted(relation_counts.items())),
        "flag_counts": dict(sorted(flag_counts.items())),
        "duplicates_removed": duplicate_statements,
        "warnings": [],
    }
    if not paper["authors"]:
        qa["warnings"].append("authors not reported")
    if not paper["year"]:
        qa["warnings"].append("year not reported")
    if not paper["doi"]:
        qa["warnings"].append("DOI not reported")
    if len(assertions) < 3:
        qa["warnings"].append("fewer than three assertions extracted")
    if qa["quote_fidelity"] < 1.0:
        qa["warnings"].append("one or more evidence quotes are not verbatim substrings")

    uncertainty = []
    for field, present in source_fields.items():
        if not present:
            uncertainty.append({"code": f"missing_{field}", "message": f"{field} was not found in the PDF metadata or first page", "severity": "warning"})
    if len(assertions) < 3:
        uncertainty.append({"code": "low_assertion_count", "message": "the parsed text did not yield enough explicit claims", "severity": "warning"})
    for a in assertions:
        if "generic_subject" in a["quality_flags"]:
            uncertainty.append({"code": "generic_subject", "message": f"{a['id']} uses 'study' as a generic subject", "severity": "info"})
        if "indirect_evidence" in a["quality_flags"]:
            uncertainty.append({"code": "indirect_evidence", "message": f"{a['id']} comes from an introduction/discussion section", "severity": "info"})

    return {
        "case_id": case.get("case_id", ""),
        "status": status,
        "paper": paper,
        "source": {"file": paper["source_file"], "sha256": paper["sha256"], "pages": paper["pages"]},
        "nanopublications": assertions,
        "assertions": assertions,
        "evidence": [a["evidence"] for a in assertions],
        "sources": [paper],
        "qa": qa,
        "uncertainty": uncertainty,
        "relation_vocabulary": {name: pattern for name, pattern in RELATION_PATTERNS},
    }


def markdown(result: Dict[str, Any]) -> str:
    paper = result.get("paper", {})
    lines = [f"# Nanopublications: {paper.get('title') or 'Untitled paper'}", ""]
    lines += [
        f"- Authors: {paper.get('authors') or 'not reported'}",
        f"- Year: {paper.get('year') or 'not reported'}",
        f"- DOI: {paper.get('doi') or 'not reported'}",
        f"- Source SHA-256: `{paper.get('sha256') or ''}`",
        f"- Status: `{result.get('status')}`",
        f"- Assertions: `{len(result.get('assertions', []))}`",
        "",
        "## Assertions",
        "",
    ]
    for a in result.get("assertions", []):
        asrt = a["assertion"]
        ev = a["evidence"]
        lines.append(f"### {a['id']} · {asrt['subject']['label']} — {asrt['predicate']} → {asrt['object']['label']}")
        lines.append("")
        lines.append(a["statement"])
        lines.append("")
        lines.append(f"- Evidence: p.{ev.get('page')} bbox={ev.get('bbox')} section=`{ev.get('section_title')}`")
        lines.append(f"- Evidence type: `{ev.get('evidence_type')}`; confidence: `{a['confidence']['score']}`")
        if asrt.get("conditions"):
            lines.append(f"- Conditions: {'; '.join(asrt['conditions'])}")
        if a.get("quality_flags"):
            lines.append(f"- Flags: {', '.join(a['quality_flags'])}")
        lines.append("")
    return "\n".join(lines)


def jsonld(result: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "@context": {
            "np": "https://w3id.org/np/",
            "prov": "http://www.w3.org/ns/prov#",
            "sci": "https://example.org/sci/",
            "subject": "sci:subject",
            "predicate": "sci:predicate",
            "object": "sci:object",
            "evidence": "sci:evidence",
            "page": "sci:page",
            "bbox": "sci:bbox",
            "quote": "sci:quote",
            "source": "prov:wasDerivedFrom",
            "confidence": "sci:confidence",
        },
        "@id": "paper:" + (result.get("paper", {}).get("sha256") or "")[:16],
        "paper": result.get("paper"),
        "nanopublications": result.get("nanopublications", []),
    }


ALIASES = {
    "case_id": ["case_id", "id"],
    "status": ["status", "运行状态"],
    "paper": ["paper", "paper_card", "source_metadata", "论文"],
    "source": ["source", "source_info"],
    "assertions": ["assertions", "claims", "statements", "科研断言", "断言"],
    "nanopublications": ["nanopublications", "nanopubs", "nanopublication", "structured_result", "结构化结果"],
    "evidence": ["evidence", "证据"],
    "sources": ["sources", "provenance", "来源"],
    "qa": ["qa", "quality", "质量检查"],
    "uncertainty": ["uncertainty", "uncertainties", "不确定性"],
    "nanopub_markdown": ["nanopub_markdown", "notes", "markdown"],
    "jsonld": ["jsonld", "json_ld", "linked_data"],
}


def resolve_contract(result: Dict[str, Any], case: Dict[str, Any]) -> Dict[str, Any]:
    raw = case.get("output_contract") or case.get("contract") or case.get("output")
    fields: List[str] = []
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, str):
                fields.append(item)
            elif isinstance(item, dict):
                name = item.get("name") or item.get("key") or item.get("field")
                if name:
                    fields.append(str(name))
    elif isinstance(raw, dict):
        nested = raw.get("fields")
        if isinstance(nested, list):
            for item in nested:
                if isinstance(item, str):
                    fields.append(item)
                elif isinstance(item, dict):
                    name = item.get("name") or item.get("key") or item.get("field")
                    if name:
                        fields.append(str(name))
        elif isinstance(nested, dict):
            fields = [str(k) for k in nested.keys()]
        else:
            fields = [str(k) for k in raw.keys() if k not in ("description", "notes")]

    unresolved: List[str] = []
    for original in fields:
        key = re.sub(r"\s+", "_", original.strip().lower())
        canonical = None
        for name, aliases in ALIASES.items():
            if key == name or key in {re.sub(r"\s+", "_", a.lower()) for a in aliases}:
                canonical = name
                break
        if canonical and canonical in result:
            result[original] = result[canonical]
        elif original in result:
            continue
        else:
            result[original] = None
            unresolved.append(original)
    result["_contract_resolution"] = {"fields": fields, "unresolved": unresolved}
    return result
