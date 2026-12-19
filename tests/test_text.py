from fact1.text import (
    content_stems,
    extract_time_exprs,
    mask_month_may,
    split_sentences,
    stem,
    time_compatible,
)


def test_split_sentences_handles_abbreviations_and_offsets():
    text = "Rep. Alvarez said no. Dr. Chen agreed.  Then it ended."
    sents = split_sentences(text)
    assert [s.text for s in sents] == ["Rep. Alvarez said no.", "Dr. Chen agreed.", "Then it ended."]
    for s in sents:
        assert text[s.start:s.end] == s.text


def test_stem_aligns_related_forms():
    assert stem("approved") == stem("approve") == stem("approval")
    assert stem("proposal") == stem("proposed")


def test_content_stems_ignore_cue_words():
    stems = content_stems("Officials said the council may approve it")
    assert stems == {stem("officials"), stem("council"), stem("approve")}
    assert "may" not in stems and "said" not in stems


def test_month_may_is_not_a_modal():
    assert mask_month_may("It opens in May and may close.").count("May") == 0
    assert "may close" in mask_month_may("It opens in May and may close.")


def test_time_expressions():
    norms = [t.norm for t in extract_time_exprs("It happens next Tuesday, not on March 5, 2027.")]
    assert norms == ["next tuesday", "march 5 2027"]
    assert time_compatible("next tuesday", "tuesday")
    assert not time_compatible("january 2027", "january 2026")
