# Keyword Frequency Helper

![Python](https://img.shields.io/badge/Python-3-blue)
![Dependencies](https://img.shields.io/badge/dependencies-none-green)
![Tests](https://img.shields.io/badge/tests-pytest-orange)

**See your listing the way the search algorithm does.** A small, dependency-free Python tool that analyses Amazon/Walmart/eBay listing text for word frequency, keyword density, top phrases, missing target keywords and keyword stuffing.

## The problem

Sellers either miss the keywords shoppers actually search for, or repeat them so often the listing reads like spam and risks suppression. This helper shows exactly how often each word and phrase appears, which target keywords are missing, and when density crosses into stuffing — before you publish.

## Features

- Word count, unique-word ratio, average word length and sentence stats
- **Top words** with count and density % (stopwords like "the/and/for" excluded)
- **Top phrases** (repeated two-word combinations shoppers search for)
- Target-keyword report: present/missing with whole-word matching ("cat" does not count inside "Category"; "leak proof" matches "Leak-Proof")
- **Keyword-stuffing warnings** when a word/keyword is used 4+ times above a configurable density threshold (default 3%)
- Command-line flags for your own text, a text file, keywords, list size and threshold
- Invalid inputs rejected with a clear error, not a traceback

## Example

```bash
python keyword_helper.py
```

```text
Keyword Frequency Helper
--------------------------------
Words:              48 (37 unique, 77.08% unique ratio)
Avg word length:    4.46 characters
Sentences:          4 (12.0 words per sentence)

Top words:
  bottle          3x  (6.25%)
  water           2x  (4.17%)
  proof           2x  (4.17%)
  keeps           2x  (4.17%)
  hours           2x  (4.17%)
  insulated       1x  (2.08%)
  stainless       1x  (2.08%)
  steel           1x  (2.08%)
  32oz            1x  (2.08%)
  leak            1x  (2.08%)

Top phrases:
  water bottle              2x  (4.17%)

Target keywords:
  water bottle    2x  (4.17%)  present
  insulated       1x  (2.08%)  present
  leak proof      1x  (2.08%)  present
  bpa free        0x  (0.0%)  MISSING

Stuffing warnings:
  none — density looks natural
```

Reading it: the listing covers its main keywords naturally, but **"bpa free" is missing** — add it to a bullet if it is true for the product. No stuffing warnings, so the text reads naturally.

## How to run

Requires Python 3. No packages to install.

With your own listing text and keywords:

```bash
python keyword_helper.py --text "Your listing bullets here..." --keywords "water bottle,insulated,leak proof"
```

Or analyse a text file:

```bash
python keyword_helper.py --file listing.txt --keywords "water bottle,insulated" --top 15 --threshold 2.5
```

In code:

```python
from keyword_helper import analyse_text

result = analyse_text("Insulated water bottle...", ["water bottle", "bpa free"])
print(result["missing_keywords"])      # ['bpa free']
print(result["stuffing_warnings"])     # [] when density is natural
```

## How to test

```bash
pip install pytest
python -m pytest -q
```

20 tests cover frequency/density maths, bigram phrases, stopword exclusion, whole-word and hyphen matching, stuffing thresholds, readability stats and input validation.

## Who it helps

Marketplace sellers and VAs writing or auditing listing titles, bullets and descriptions who want keyword coverage without stuffing — especially before launching on Amazon, Walmart, eBay or TikTok Shop.

## Roadmap

- [ ] CSV batch mode for analysing many listings at once
- [ ] Competitor listing comparison
- [x] Web version in the [Ecom Tools Hub](https://ecombytafo-dev.github.io/ecom-tools-hub/#keywords) (tool 7, Keyword Frequency Checker)

## Author

Built by **Tafazul Khan**, Founder of **Ecom by Tafo** — Walmart, Amazon, eBay, Shopify and TikTok Shop marketplace specialist.
[LinkedIn](https://www.linkedin.com/in/tafazul) · [X](https://x.com/EcomByTafo) · [GitHub](https://github.com/ecombytafo-dev)

If this tool saved you time, a star helps other sellers find it. ⭐

## License

MIT — see [LICENSE](LICENSE).
