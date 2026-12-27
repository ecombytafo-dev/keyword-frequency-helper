from keyword_helper import analyse_text

EXAMPLE = (
    "Insulated stainless steel water bottle, 32oz. This leak proof water "
    "bottle keeps drinks cold for 24 hours or hot for 12 hours. The wide "
    "mouth fits ice cubes, and the sweat proof coating keeps your gym bag "
    "dry. A durable bottle for travel, hiking, school and the office."
)


def test_example_counts():
    r = analyse_text(EXAMPLE, ["water bottle", "insulated", "bpa free"])
    assert r["word_count"] == 48
    assert r["unique_word_count"] == 37
    assert r["present_keywords"] == ["water bottle", "insulated"]
    assert r["missing_keywords"] == ["bpa free"]
    assert r["stuffing_warnings"] == []


def test_top_word_and_density():
    r = analyse_text(EXAMPLE)
    assert r["top_words"][0] == {
        "word": "bottle", "count": 3, "density_percent": 6.25}


def test_top_phrase_bigram():
    r = analyse_text(EXAMPLE)
    assert r["top_phrases"][0]["phrase"] == "water bottle"
    assert r["top_phrases"][0]["count"] == 2


def test_stopwords_excluded_from_top_words():
    r = analyse_text("the bottle and the cap for the bottle")
    words = [e["word"] for e in r["top_words"]]
    assert "the" not in words and "and" not in words
    assert words[0] == "bottle"


def test_whole_word_matching_not_substring():
    r = analyse_text("Category organizer box", ["cat"])
    assert r["missing_keywords"] == ["cat"]


def test_hyphen_phrase_matches():
    r = analyse_text("Leak-Proof lid, sweat-proof coating", ["leak proof"])
    assert r["present_keywords"] == ["leak proof"]


def test_case_insensitive_and_dedup_keywords():
    r = analyse_text("Water Bottle", ["WATER BOTTLE", "water bottle"])
    assert r["present_keywords"] == ["WATER BOTTLE"]
    assert len(r["keyword_report"]) == 1


def test_stuffing_warning():
    r = analyse_text(
        "Best shoes shoes shoes shoes shoes for running. "
        "Shoes for men, shoes for women, cheap shoes online.", ["shoes"])
    assert any("shoes" in w for w in r["stuffing_warnings"])


def test_no_stuffing_warning_for_normal_use():
    r = analyse_text(EXAMPLE, ["bottle"])
    assert r["stuffing_warnings"] == []


def test_custom_threshold():
    text = " ".join(["bottle"] * 4 + [f"word{i}" for i in range(96)])
    assert analyse_text(text)["stuffing_warnings"] != []
    assert analyse_text(text, stuffing_threshold=10)["stuffing_warnings"] == []


def test_readability_stats():
    r = analyse_text("One two three. Four five!")
    assert r["sentence_count"] == 2
    assert r["avg_words_per_sentence"] == 2.5
    assert r["unique_ratio_percent"] == 100.0


def test_no_keywords_is_fine():
    r = analyse_text("Simple listing text here")
    assert r["keyword_report"] == []
    assert r["present_keywords"] == [] and r["missing_keywords"] == []


def test_top_n_limits_lists():
    r = analyse_text(EXAMPLE, top_n=3)
    assert len(r["top_words"]) == 3


def test_numbers_counted_as_words():
    r = analyse_text("Bottle 32oz bottle 32oz")
    assert r["word_count"] == 4
    assert r["top_phrases"][0]["phrase"] == "bottle 32oz"


def _expect_value_error(fn):
    try:
        fn()
        assert False, "expected ValueError"
    except ValueError:
        pass


def test_empty_text_rejected():
    _expect_value_error(lambda: analyse_text(""))
    _expect_value_error(lambda: analyse_text("   "))
    _expect_value_error(lambda: analyse_text("!!! ???"))


def test_non_string_text_rejected():
    _expect_value_error(lambda: analyse_text(123))  # type: ignore[arg-type]
    _expect_value_error(lambda: analyse_text(None))  # type: ignore[arg-type]


def test_keywords_as_single_string_rejected():
    _expect_value_error(lambda: analyse_text("some text", "bottle"))


def test_empty_keyword_rejected():
    _expect_value_error(lambda: analyse_text("some text", ["bottle", "  "]))
    _expect_value_error(lambda: analyse_text("some text", [42]))  # type: ignore[list-item]


def test_invalid_top_n_rejected():
    _expect_value_error(lambda: analyse_text("some text", top_n=0))
    _expect_value_error(lambda: analyse_text("some text", top_n=-1))
    _expect_value_error(lambda: analyse_text("some text", top_n=True))
    _expect_value_error(lambda: analyse_text("some text", top_n=2.5))  # type: ignore[arg-type]


def test_invalid_threshold_rejected():
    _expect_value_error(lambda: analyse_text("some text", stuffing_threshold=0))
    _expect_value_error(lambda: analyse_text("some text", stuffing_threshold=-1))
    _expect_value_error(lambda: analyse_text("some text", stuffing_threshold=101))
    _expect_value_error(
        lambda: analyse_text("some text", stuffing_threshold=float("nan")))
    _expect_value_error(
        lambda: analyse_text("some text", stuffing_threshold="3"))  # type: ignore[arg-type]
