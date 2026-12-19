import pytest

from fact1 import Config, Severity, check


def cats(source, derived, min_severity=Severity.LOW):
    return {f.category for f in check(source, derived, config=Config(min_severity=min_severity)).findings}


def subtypes(source, derived):
    return {f.subtype for f in check(source, derived).findings}


def test_headline_example_from_the_brief():
    src = "Officials said the proposal may be approved next month, pending environmental review."
    report = check(src, "Officials approve controversial proposal.", fmt="headline")
    found = {f.category for f in report.findings}
    assert {"modality", "temporal", "context"} <= found
    assert report.meaning_changed and report.risk == Severity.HIGH


def test_faithful_rewrite_has_no_findings():
    src = "Officials said the proposal may be approved next month, pending environmental review."
    drv = "Proposal could be approved next month, pending environmental review, officials say."
    report = check(src, drv)
    assert report.findings == [] and not report.meaning_changed


@pytest.mark.parametrize("src,drv,sub", [
    ("Police said the suspect may have fled.", "Suspect fled, police say.", "hedge_dropped"),
    ("The senator confirmed she will run.", "Senator might run.", "hedge_added"),
])
def test_modality(src, drv, sub):
    assert sub in subtypes(src, drv)


@pytest.mark.parametrize("src,drv,sub", [
    ("The mayor did not endorse the plan.", "Mayor endorses plan.", "negation_dropped"),
    ("The court rejected the appeal.", "Court approves appeal.", "polarity_flip"),
    ("Sales fell 4% in the third quarter.", "Sales rose 4% in third quarter.", "polarity_flip"),
])
def test_negation(src, drv, sub):
    assert sub in subtypes(src, drv)


@pytest.mark.parametrize("src,drv,sub", [
    ("Voters will decide the measure in November.", "Voters decided the measure in November.",
     "future_to_assertion"),
    ("The festival was held last year.", "The festival will be held next year.",
     "time_expression_changed"),
    ("The strike ended on Friday.", "Strike to end Friday.", "past_to_future"),
])
def test_temporal(src, drv, sub):
    assert sub in subtypes(src, drv)


def test_temporal_headline_convention_is_not_flagged():
    assert "temporal" not in cats("The council will vote next Tuesday.", "Council to vote next Tuesday.")


@pytest.mark.parametrize("src,drv,sub", [
    ("The mayor claimed the program saved $2 million.", "Program saved $2 million.",
     "attribution_dropped"),
    ("Senator Garcia said the budget is bad.", "Senator Lopez says budget is bad.",
     "attribution_swapped"),
    ("Smith said the company would cooperate.", "Smith admitted the company would cooperate.",
     "verb_shifted"),
])
def test_attribution(src, drv, sub):
    assert sub in subtypes(src, drv)


def test_colon_headline_counts_as_attribution():
    assert "attribution" not in cats("A witness said the driver ran a red light.",
                                     "Witness: Driver ran red light.")


def test_contested_claim_dropped_is_high_severity():
    report = check("The mayor claimed the program saved the city $2 million.", "Program saved city $2 million.")
    assert report.risk == Severity.HIGH


@pytest.mark.parametrize("src,drv", [
    ("The park will reopen Saturday, weather permitting.", "Park will reopen Saturday."),
    ("The grant covers up to $50,000 in expenses.", "Grant covers $50,000 in expenses."),
    ("The company will cut jobs, subject to board approval.", "Company will cut jobs."),
    ("The tax applies to all homes except those under $200,000.", "Tax applies to all homes."),
])
def test_context_conditions_dropped(src, drv):
    assert "context" in cats(src, drv)


def test_context_condition_retained_in_other_words():
    assert "context" not in cats("The park will reopen Saturday, weather permitting.",
                                 "Park to reopen Saturday if weather allows.")


def test_numeric_experimental():
    found = check("Sales fell 4% in May.", "Sales fell 14% in May.").findings
    assert any(f.category == "numeric" for f in found)
    assert not any(f.category == "numeric" for f in check("Cost: $3.5 million.", "Cost is 3,500,000 dollars.").findings)


def test_unaligned_sentences_are_reported_not_judged():
    report = check("The council voted 5-2.", "Totally unrelated climate summit opens.")
    assert report.findings == [] and len(report.unaligned) == 1


def test_min_severity_filters_findings():
    src, drv = "Despite a court order, the city continued the sweeps.", "City continued sweeps."
    assert check(src, drv).findings
    assert not check(src, drv, config=Config(min_severity=Severity.MEDIUM)).findings
