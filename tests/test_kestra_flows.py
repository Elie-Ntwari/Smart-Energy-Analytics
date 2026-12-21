"""Tests des DAGs Kestra : structure, enchaînement et résilience, sans serveur Kestra."""

from pathlib import Path

import pytest
import yaml

FLOWS = Path(__file__).resolve().parents[1] / "orchestration" / "flows"


def load_flows() -> dict[str, dict]:
    flows = {}
    for path in sorted(FLOWS.glob("*.yml")):
        flows[path.stem] = yaml.safe_load(path.read_text(encoding="utf-8"))
    return flows


FLOW_DOCS = load_flows()


def walk_tasks(tasks):
    for task in tasks or []:
        yield task
        for key in ("tasks", "then", "else", "errors", "finally"):
            if isinstance(task.get(key), list):
                yield from walk_tasks(task[key])


def test_seven_flows_present():
    assert set(FLOW_DOCS) >= {
        "00_infrastructure_setup", "01_entsoe_inspection", "02_entsoe_ingestion_bronze",
        "03_bronze_to_bigquery_raw", "04_dbt_silver_gold", "05_data_quality", "06_pipeline_full",
    }


@pytest.mark.parametrize("name", sorted(FLOW_DOCS))
def test_flow_identity(name):
    flow = FLOW_DOCS[name]
    assert flow.get("namespace") == "sea", f"{name} : namespace attendu 'sea'"
    assert flow.get("id") == name, f"{name} : l'id doit égaler le nom du fichier"
    assert flow.get("tasks"), f"{name} : aucune tâche"


@pytest.mark.parametrize("name", sorted(FLOW_DOCS))
def test_task_ids_unique(name):
    ids = [t["id"] for t in walk_tasks(FLOW_DOCS[name]["tasks"])]
    assert len(ids) == len(set(ids)), f"{name} : ids de tâches en double"


def test_pipeline_full_calls_existing_flows_in_order():
    subflows = [t for t in walk_tasks(FLOW_DOCS["06_pipeline_full"]["tasks"]) if t.get("flowId")]
    called = [t["flowId"] for t in subflows]
    for flow_id in called:
        assert flow_id in FLOW_DOCS, f"06 appelle un flow inexistant : {flow_id}"
    assert called == sorted(called), "06 doit enchaîner les sous-flows dans l'ordre 00 → 05"
    assert called[0].startswith("00") and called[-1].startswith("05")


@pytest.mark.parametrize("name", ["02_entsoe_ingestion_bronze", "03_bronze_to_bigquery_raw", "04_dbt_silver_gold"])
def test_network_steps_have_retries(name):
    text = (FLOWS / f"{name}.yml").read_text(encoding="utf-8")
    assert "retry" in text, f"{name} : les étapes réseau doivent avoir des retries"


def test_ingest_mode_is_the_only_business_input():
    for name in ("02_entsoe_ingestion_bronze", "06_pipeline_full"):
        inputs = {i["id"]: i for i in FLOW_DOCS[name].get("inputs", [])}
        assert "ingest_mode" in inputs
        assert set(inputs["ingest_mode"]["values"]) == {"sample_5", "all"}


def test_no_secret_in_flows():
    for path in FLOWS.glob("*.yml"):
        text = path.read_text(encoding="utf-8")
        assert "PRIVATE KEY" not in text and "private_key" not in text, f"secret en clair dans {path.name}"
