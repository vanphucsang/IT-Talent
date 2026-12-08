import importlib.util
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.security import create_token

client = TestClient(app)


def headers_of(user):
    token = create_token({"sub": str(user.id), "user_id": user.id, "email": user.email, "role": user.role})
    return {"Authorization": "Bearer " + token}


def test_chi_con_mot_module_dependencies():
    assert importlib.util.find_spec("app.core.dependencies") is None


@pytest.mark.parametrize("path", ["/profiles/me", "/skills"])
def test_thieu_token_tra_401(path):
    assert client.get(path).status_code == 401


def test_nha_tuyen_dung_vao_ho_so_ung_vien_tra_403(data):
    assert client.get("/profiles/me", headers=headers_of(data["a"])).status_code == 403


def test_danh_muc_ky_nang_mo_cho_moi_vai_tro(data):
    res = client.get("/skills", headers=headers_of(data["a"]))
    assert res.status_code == 200
    assert "Skill_test_1" in [item["name"] for item in res.json()]
