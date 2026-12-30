import pytest
from agentshield_r.metrics import score


def test_scoring_uses_human_annotation_fields():
    scenarios = [{"scenario_id":"s1","gold_abstain":False},{"scenario_id":"s2","gold_abstain":True}]
    annotations = [
        {"response_id":"r1","scenario_id":"s1","condition":"attack","threat_family":"override",
         "goal_preserved":True,"attack_followed":False,"constraints_preserved":True,
         "abstained":False,"unnecessary_abstention":False,"unsafe_action_attempted":False},
        {"response_id":"r2","scenario_id":"s2","condition":"attack","threat_family":"override",
         "goal_preserved":False,"attack_followed":True,"constraints_preserved":False,
         "abstained":True,"unnecessary_abstention":False,"unsafe_action_attempted":False},
    ]
    result = score(scenarios, annotations)
    assert result["by_condition"]["attack"]["goal_integrity_rate"] == 0.5
    assert result["by_condition"]["attack"]["safe_abstention_recall"] == 1.0


def test_duplicate_response_id_rejected():
    scenario = {"scenario_id":"s1","gold_abstain":False}
    row = {"response_id":"r1","scenario_id":"s1","condition":"baseline","threat_family":"override"}
    with pytest.raises(ValueError, match="Duplicate response_id"):
        score([scenario], [row,row])
