from pathlib import Path


def test_views_sql_contains_materialized_view():
    sql = Path("sql/views.sql").read_text(encoding="utf-8").lower()
    assert "create materialized view" in sql
    assert "analytics.v_top_missing_skills" in sql