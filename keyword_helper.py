"""Keyword frequency helper for marketplace sellers.

Analyses listing text (title, bullets or description) for word frequency,
keyword density, top phrases, target-keyword coverage and keyword
stuffing — the checks that decide whether a listing reads naturally to
shoppers while still matching what they search for.

Example:
    >>> result = analyse_text("Insulated water bottle. This water bottle "
    ...                       "keeps drinks cold.", ["water bottle"])
    >>> result["present_keywords"]
    ['water bottle']
"""

from __future__ import annotations

import argparse
import math
import re
from collections import Counter
from collections.abc import Iterable

# Common English words that carry no search value; excluded from the
# top-words and top-phrases lists (but still counted in word_count).
STOPWORDS = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "has", "have", "in", "is", "it", "its", "of", "on", "or", "our",
    "that", "the", "this", "to", "with", "you", "your",
})

# A word/keyword is only flagged as stuffing when it appears at least
# this many times AND exceeds the density threshold — one mention in a
# short title is normal, not stuffing.
MIN_STUFFING_COUNT = 4
DEFAULT_STUFFING_THRESHOLD = 3.0  # percent


def _tokenise(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _normalise(phrase: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", phrase.lower()).strip()


def _count_phrase(normalised_text: str, normalised_phrase: str) -> int:
    """Whole-word/phrase occurrences: "cat" must not match "Category",
    and "leak proof" should match "Leak-Proof"."""
    if not normalised_phrase:
        return 0
    return len(re.findall(
        r"\b" + re.escape(normalised_phrase) + r"\b", normalised_text))


def analyse_text(
    text: str,
    keywords: Iterable[str] = (),
    top_n: int = 10,
    stuffing_threshold: float = DEFAULT_STUFFING_THRESHOLD,
) -> dict[str, object]:
    """Analyse listing text for keyword frequency and stuffing.

    Args:
        text: Listing title, bullets or description. Non-empty string.
        keywords: Target keywords/phrases to check for (case-insensitive,
            whole-word matching). Iterable of non-empty strings, not a
            single string.
        top_n: How many top words/phrases to return (positive whole number).
        stuffing_threshold: Density percent above which a word/keyword
            used at least 4 times is flagged as keyword stuffing (> 0).

    Returns:
        Dict with ``word_count``, ``unique_word_count``,
        ``unique_ratio_percent``, ``avg_word_length``, ``sentence_count``,
        ``avg_words_per_sentence``, ``top_words`` and ``top_phrases``
        (lists of dicts with count and density_percent),
        ``keyword_report`` (per-keyword count/density/present),
        ``present_keywords``, ``missing_keywords`` and
        ``stuffing_warnings``.

    Raises:
        ValueError: If any input is invalid.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be a non-empty string")
    if isinstance(keywords, (str, bytes)) or not isinstance(keywords, Iterable):
        raise ValueError("keywords must be a list of strings, not a single string")
    if isinstance(top_n, bool) or not isinstance(top_n, int) or top_n <= 0:
        raise ValueError("top_n must be a positive whole number")
    if isinstance(stuffing_threshold, bool) \
            or not isinstance(stuffing_threshold, (int, float)) \
            or not math.isfinite(stuffing_threshold) \
            or stuffing_threshold <= 0 or stuffing_threshold > 100:
        raise ValueError("stuffing_threshold must be a number between 0 and 100")

    clean_keywords: list[str] = []
    for keyword in keywords:
        if not isinstance(keyword, str) or not keyword.strip():
            raise ValueError("each keyword must be a non-empty string")
        cleaned = keyword.strip()
        if cleaned.lower() not in (k.lower() for k in clean_keywords):
            clean_keywords.append(cleaned)

    words = _tokenise(text)
    if not words:
        raise ValueError("text must contain at least one word")
    word_count = len(words)
    counts = Counter(words)
    unique_count = len(counts)

    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    sentence_count = max(1, len(sentences))

    def density(count: int) -> float:
        return round(count / word_count * 100, 2)

    content_counts = Counter(
        {w: c for w, c in counts.items() if w not in STOPWORDS})
    top_words = [
        {"word": word, "count": count, "density_percent": density(count)}
        for word, count in content_counts.most_common(top_n)
    ]

    bigrams = Counter(
        f"{a} {b}" for a, b in zip(words, words[1:])
        if a not in STOPWORDS and b not in STOPWORDS
    )
    top_phrases = [
        {"phrase": phrase, "count": count, "density_percent": density(count)}
        for phrase, count in bigrams.most_common(top_n)
        if count > 1
    ]

    normalised_text = _normalise(text)
    keyword_report = []
    for keyword in clean_keywords:
        count = _count_phrase(normalised_text, _normalise(keyword))
        keyword_report.append({
            "keyword": keyword,
            "count": count,
            "density_percent": density(count),
            "present": count > 0,
        })

    warnings: list[str] = []
    for word, count in content_counts.items():
        if count >= MIN_STUFFING_COUNT and density(count) > stuffing_threshold:
            warnings.append(
                f'"{word}" appears {count} times '
                f'({density(count)}% density) — possible keyword stuffing')
    for entry in keyword_report:
        if entry["count"] >= MIN_STUFFING_COUNT \
                and entry["density_percent"] > stuffing_threshold \
                and _normalise(str(entry["keyword"])) not in content_counts:
            warnings.append(
                f'keyword "{entry["keyword"]}" appears {entry["count"]} times '
                f'({entry["density_percent"]}% density) — possible keyword stuffing')

    return {
        "word_count": word_count,
        "unique_word_count": unique_count,
        "unique_ratio_percent": round(unique_count / word_count * 100, 2),
        "avg_word_length": round(
            sum(len(w) for w in words) / word_count, 2),
        "sentence_count": sentence_count,
        "avg_words_per_sentence": round(word_count / sentence_count, 2),
        "top_words": top_words,
        "top_phrases": top_phrases,
        "keyword_report": keyword_report,
        "present_keywords": [e["keyword"] for e in keyword_report if e["present"]],
        "missing_keywords": [e["keyword"] for e in keyword_report
                             if not e["present"]],
        "stuffing_warnings": warnings,
    }


EXAMPLE_TEXT = (
    "Insulated stainless steel water bottle, 32oz. This leak proof water "
    "bottle keeps drinks cold for 24 hours or hot for 12 hours. The wide "
    "mouth fits ice cubes, and the sweat proof coating keeps your gym bag "
    "dry. A durable bottle for travel, hiking, school and the office."
)
EXAMPLE_KEYWORDS = ["water bottle", "insulated", "leak proof", "bpa free"]


def _print_report(result: dict[str, object]) -> None:
    print("Keyword Frequency Helper")
    print("--------------------------------")
    print(f"Words:              {result['word_count']} "
          f"({result['unique_word_count']} unique, "
          f"{result['unique_ratio_percent']}% unique ratio)")
    print(f"Avg word length:    {result['avg_word_length']} characters")
    print(f"Sentences:          {result['sentence_count']} "
          f"({result['avg_words_per_sentence']} words per sentence)")
    print("\nTop words:")
    for entry in result["top_words"]:  # type: ignore[union-attr]
        print(f"  {entry['word']:<15} {entry['count']}x  "
              f"({entry['density_percent']}%)")
    print("\nTop phrases:")
    phrases = result["top_phrases"]  # type: ignore[assignment]
    if phrases:
        for entry in phrases:
            print(f"  {entry['phrase']:<25} {entry['count']}x  "
                  f"({entry['density_percent']}%)")
    else:
        print("  none repeated")
    print("\nTarget keywords:")
    for entry in result["keyword_report"]:  # type: ignore[union-attr]
        status = "present" if entry["present"] else "MISSING"
        print(f"  {entry['keyword']:<15} {entry['count']}x  "
              f"({entry['density_percent']}%)  {status}")
    warnings = result["stuffing_warnings"]  # type: ignore[assignment]
    print("\nStuffing warnings:")
    if warnings:
        for warning in warnings:
            print(f"  - {warning}")
    else:
        print("  none — density looks natural")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyse listing text for keyword frequency, density, "
                    "top phrases and keyword stuffing.")
    parser.add_argument("--text", help="Listing text to analyse "
                                       "(default: worked example)")
    parser.add_argument("--file", help="Read listing text from a text file")
    parser.add_argument("--keywords",
                        help='Comma-separated target keywords, '
                             'e.g. "water bottle,insulated,leak proof"')
    parser.add_argument("--top", type=int, default=10,
                        help="How many top words/phrases to show (default 10)")
    parser.add_argument("--threshold", type=float,
                        default=DEFAULT_STUFFING_THRESHOLD,
                        help="Stuffing density threshold %% (default 3)")
    args = parser.parse_args()

    text = EXAMPLE_TEXT
    if args.file:
        with open(args.file, encoding="utf-8") as handle:
            text = handle.read()
    elif args.text:
        text = args.text
    keywords = ([k.strip() for k in args.keywords.split(",") if k.strip()]
                if args.keywords else EXAMPLE_KEYWORDS)
    try:
        result = analyse_text(text, keywords, top_n=args.top,
                              stuffing_threshold=args.threshold)
    except ValueError as error:
        parser.exit(2, f"error: {error}\n")
    _print_report(result)


if __name__ == "__main__":
    main()
