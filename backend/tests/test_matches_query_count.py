from fastapi.testclient import TestClient
from sqlalchemy import event
from app.db.session import engine
from app.main import app
from app.models import User
from tests.test_matches_ds02 import create_candidate, create_job, headers_of

client = TestClient(app)


def count_queries(url, headers):
    statements = []

    def record(conn, cursor, statement, parameters, context, executemany):
        statements.append(statement)

    event.listen(engine, "before_cursor_execute", record)
    try:
        res = client.get(url, headers=headers)
    finally:
        event.remove(engine, "before_cursor_execute", record)
    assert res.status_code == 200
    return len(statements), res.json()


def test_so_cau_truy_van_khong_tang_theo_so_ho_so(db, data):
    s1 = data["skill1"].id
    s2 = data["skill2"].id
    job = create_job(db, data["a"], skills=[(s1, True), (s2, False)])
    url = f"/jobs/{job.id}/matches"
    headers = headers_of(data["a"])
    for i in range(3):
        create_candidate(db, f"qc_a{i}", {s1: 4, s2: 3})
    few_queries, few_body = count_queries(url, headers)
    for i in range(12):
        create_candidate(db, f"qc_b{i}", {s1: 5, s2: 2})
    many_queries, many_body = count_queries(url, headers)
    assert few_body["total"] == 3
    assert many_body["total"] == 15
    assert many_queries == few_queries
