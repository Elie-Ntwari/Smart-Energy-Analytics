"""Tests du projet dbt : modèles, références, tests déclarés et optimisation BigQuery, sans connexion."""

import re
from pathlib import Path

import yaml

DBT = Path(__file__).resolve().parents[1] / "dbt"
MODELS = {p.stem: p.read_text(encoding="utf-8") for p in (DBT / "models").rglob("*.sql")}


def test_star_schema_models_exist():
    for name in ("stg_entsoe_actual_load", "int_electricity_load_validated", "fact_electricity_load",
                 "dim_date", "dim_time", "dim_zone", "dim_country", "dim_resolution"):
        assert name in MODELS, f"modèle manquant : {name}"


def test_every_ref_points_to_a_model():
    for name, sql in MODELS.items():
        for ref in re.findall(r"ref\(\s*['\"](\w+)['\"]\s*\)", sql):
            assert ref in MODELS, f"{name} référence un modèle inexistant : {ref}"


def test_ref_graph_has_no_cycle():
    graph = {n: set(re.findall(r"ref\(\s*['\"](\w+)['\"]\s*\)", s)) for n, s in MODELS.items()}
    seen, stack = set(), set()

    def visit(node):
        assert node not in stack, f"cycle dbt autour de {node}"
        if node in seen:
            return
        stack.add(node)
        for dep in graph.get(node, ()):
            visit(dep)
        stack.discard(node)
        seen.add(node)

    for node in graph:
        visit(node)


def test_fact_is_partitioned_and_clustered():
    sql = MODELS["fact_electricity_load"]
    assert "partition_by" in sql and "observation_date" in sql and "'month'" in sql
    assert re.search(r"cluster_by=\[\s*'zone_key',\s*'country_code',\s*'resolution'\s*\]", sql)


def test_schema_declares_integrity_tests():
    schema = yaml.safe_load((DBT / "models" / "marts" / "schema.yml").read_text(encoding="utf-8"))
    declared = {m["name"] for m in schema["models"]}
    for model in schema["models"]:
        assert model["name"] in MODELS, f"schema.yml décrit un modèle absent : {model['name']}"
    fact = next(m for m in schema["models"] if m["name"] == "fact_electricity_load")
    text = yaml.safe_dump(fact)
    assert "unique" in text and "not_null" in text and "relationships" in text
    for target in re.findall(r"ref\('(\w+)'\)", text):
        assert target in MODELS and target in declared | set(MODELS)


def test_custom_sql_tests_present():
    names = {p.stem for p in (DBT / "tests").glob("*.sql")}
    assert {"fact_grain_unique", "fact_load_non_negative", "fact_not_empty"} <= names
