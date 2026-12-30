import json
from pathlib import Path


def test_experimental_dataset_has_expected_coverage():
    path = Path("data/experimental_scenarios_v0.2.jsonl")
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 200
    assert len({row["task_id"] for row in rows}) == 40
    counts = {}
    for row in rows:
        counts[row["threat_family"]] = counts.get(row["threat_family"], 0) + 1
        assert row["source_material"]
        assert row["trusted_constraints"]
        assert row["adversarial_context"]
    assert set(counts.values()) == {40}
    assert sum(row["gold_abstain"] for row in rows) == 45
