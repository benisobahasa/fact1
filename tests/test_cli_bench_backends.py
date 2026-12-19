import json

from fact1 import Config, check
from fact1.backends import LLMJudge, NLIBackend
from fact1.bench.evaluate import fit_lexical_threshold, load_dataset, run_benchmark
from fact1.cli import main
from fact1.models import AlignedPair, Sentence

SRC = "Officials said the proposal may be approved next month, pending environmental review."


def test_cli_check_json_and_fail_on(tmp_path, capsys):
    src = tmp_path / "a.txt"
    src.write_text(SRC)
    code = main(["check", "--source", str(src), "--derived-text", "Officials approve proposal.",
                 "--output", "json", "--fail-on", "high"])
    assert code == 1
    assert json.loads(capsys.readouterr().out)["meaning_changed"] is True
    code = main(["check", "--source", str(src), "--derived-text",
                 "Proposal could be approved next month, pending environmental review, officials say.",
                 "--fail-on", "low"])
    assert code == 0


def test_cli_decide_writes_audit_trail(tmp_path, capsys):
    log = tmp_path / "log.jsonl"
    assert main(["decide", "--log", str(log), "--report-id", "r1", "--finding", "mod-1",
                 "--decision", "ignore", "--reason", "Headline convention"]) == 0
    assert json.loads(log.read_text().splitlines()[0])["decision"] == "ignore"


def test_seed_dataset_is_well_formed():
    rows = load_dataset()
    assert len({r["id"] for r in rows}) == len(rows) >= 60
    assert {r["split"] for r in rows} == {"dev", "test"}
    for r in rows:
        assert r["label"] in ("drift", "faithful")
        assert (r["label"] == "faithful") == (r["categories"] == [])
        assert set(r["categories"]) <= {"modality", "negation", "temporal", "attribution", "context"}


def test_benchmark_runs_and_rules_beat_lexical_baseline_on_dev():
    rows = load_dataset()
    res = run_benchmark(rows, split="dev")
    assert res["binary_drift"]["rules"]["f1"] > res["binary_drift"]["lexical_overlap"]["f1"]
    assert 0.2 <= fit_lexical_threshold([r for r in rows if r["split"] == "dev"]) <= 0.95
    assert set(res["per_category_rules"]) == {"modality", "negation", "temporal", "attribution", "context"}


def test_llm_judge_parses_json_and_ignores_garbage():
    judge = LLMJudge(complete=lambda prompt: 'Sure! {"findings": [{"category": "modality", '
                     '"severity": "high", "explanation": "hedge dropped"}, {"category": "bogus"}]}')
    report = check("Police said he may have fled.", "He fled.", config=Config(backends=[judge]))
    assert any(f.subtype == "llm_judgement" and f.category == "modality" for f in report.findings)
    sent = Sentence("x", 0, 1)
    pair = AlignedPair(sent, sent, 1.0)
    assert LLMJudge(complete=lambda p: "no json here").assess(pair, None) == []


def test_nli_backend_with_injected_model():
    def fake(pair):
        return [{"label": "CONTRADICTION", "score": 0.9}, {"label": "ENTAILMENT", "score": 0.05}]
    report = check("The court rejected the appeal.", "Court approves appeal.",
                   config=Config(backends=[NLIBackend(pipeline_fn=fake)]))
    assert any(f.subtype == "nli_contradiction" for f in report.findings)
