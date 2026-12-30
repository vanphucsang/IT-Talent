import logging
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.core.logging_config import setup_logging
from app.main import app
from app.services import ai_client


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {"content": [{"type": "text", "text": "ok"}]}


def test_call_ai_dung_model_trong_cau_hinh(monkeypatch):
    sent = {}

    def fake_post(url, headers, json, timeout):
        sent.update(json)
        return FakeResponse()

    monkeypatch.setattr(ai_client.settings, "AI_API_KEY", "test-key")
    monkeypatch.setattr(ai_client.settings, "AI_MODEL", "model-tu-cau-hinh")
    monkeypatch.setattr(ai_client.requests, "post", fake_post)
    assert ai_client.call_ai("xin chao") == "ok"
    assert sent["model"] == "model-tu-cau-hinh"


def test_make_summary_loi_ai_duoc_ghi_log_va_tra_chuoi_rong(monkeypatch, caplog):
    monkeypatch.setattr(ai_client.settings, "AI_MODE", "real")
    monkeypatch.setattr(ai_client.settings, "AI_API_KEY", "test-key")

    def loi(prompt):
        raise RuntimeError("Claude API trả về lỗi HTTP 404: model không tồn tại")

    monkeypatch.setattr(ai_client, "call_ai", loi)
    with caplog.at_level(logging.ERROR):
        assert ai_client.make_summary(skills=["Python"], score=60.0, level="Junior") == ""
    assert "model không tồn tại" in caplog.text


def test_extract_cv_loi_ai_duoc_ghi_log_moi_lan_thu(monkeypatch, caplog):
    monkeypatch.setattr(ai_client.settings, "AI_MODE", "real")
    monkeypatch.setattr(ai_client.settings, "AI_API_KEY", "test-key")

    def loi(prompt):
        raise RuntimeError("Không thể kết nối Claude API")

    monkeypatch.setattr(ai_client, "call_ai", loi)
    with caplog.at_level(logging.WARNING):
        with pytest.raises(RuntimeError):
            ai_client.extract_cv("noi dung cv", ["Python"])
    assert caplog.text.count("Phân tích CV bằng AI thất bại (lần") == 3
    assert "sau 3 lần thử" in caplog.text


def test_setup_logging_dung_muc_log_trong_cau_hinh(monkeypatch):
    goi = {}
    monkeypatch.setattr(logging, "basicConfig", lambda **kwargs: goi.update(kwargs))
    monkeypatch.setattr("app.core.logging_config.settings.LOG_LEVEL", "warning")
    setup_logging()
    assert goi["level"] == logging.WARNING


def test_loi_khong_mong_doi_tra_500_json_va_ghi_log(caplog):
    async def boom():
        raise RuntimeError("loi gia lap")

    app.add_api_route("/_test_loi", boom, methods=["GET"])
    try:
        client = TestClient(app, raise_server_exceptions=False)
        with caplog.at_level(logging.ERROR):
            res = client.get("/_test_loi")
    finally:
        app.router.routes.pop()
    assert res.status_code == 500
    assert res.json() == {"detail": "Lỗi hệ thống, vui lòng thử lại sau"}
    assert "loi gia lap" in caplog.text
