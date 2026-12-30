import pytest
from pydantic import ValidationError
from app.core.config import Settings

DB_URL = "mysql+pymysql://user:pass@localhost:3306/db"
GOOD_SECRET = "x" * 40


@pytest.fixture(autouse=True)
def sach_bien_moi_truong(monkeypatch):
    for name in ("DATABASE_URL", "JWT_SECRET_KEY", "AI_MODE", "AI_API_KEY"):
        monkeypatch.delenv(name, raising=False)


def tao(**kwargs):
    return Settings(_env_file=None, **kwargs)


def test_cau_hinh_hop_le():
    cfg = tao(DATABASE_URL=DB_URL, JWT_SECRET_KEY=GOOD_SECRET)
    assert cfg.AI_MODE == "mock"
    assert cfg.JWT_ACCESS_TOKEN_EXPIRE_MINUTES == 60


def test_thieu_jwt_secret_khong_khoi_dong():
    with pytest.raises(ValidationError):
        tao(DATABASE_URL=DB_URL)


def test_thieu_database_url_khong_khoi_dong():
    with pytest.raises(ValidationError):
        tao(JWT_SECRET_KEY=GOOD_SECRET)


def test_secret_qua_ngan_bi_tu_choi():
    with pytest.raises(ValidationError):
        tao(DATABASE_URL=DB_URL, JWT_SECRET_KEY="ngan")


def test_secret_rong_bi_tu_choi():
    with pytest.raises(ValidationError):
        tao(DATABASE_URL=DB_URL, JWT_SECRET_KEY="")


@pytest.mark.parametrize("value", [
    "REPLACE_WITH_A_LONG_RANDOM_SECRET",
    "it_talent_ai_secret_key_development_2026_super_secure",
])
def test_secret_mau_bi_tu_choi(value):
    with pytest.raises(ValidationError):
        tao(DATABASE_URL=DB_URL, JWT_SECRET_KEY=value)


def test_ai_real_thieu_key_bi_tu_choi():
    with pytest.raises(ValidationError):
        tao(DATABASE_URL=DB_URL, JWT_SECRET_KEY=GOOD_SECRET, AI_MODE="real")


def test_ai_real_co_key_hop_le():
    cfg = tao(DATABASE_URL=DB_URL, JWT_SECRET_KEY=GOOD_SECRET, AI_MODE="real", AI_API_KEY="k")
    assert cfg.AI_MODE == "real"


def test_ai_mode_khong_phan_biet_hoa_thuong():
    assert tao(DATABASE_URL=DB_URL, JWT_SECRET_KEY=GOOD_SECRET, AI_MODE=" Mock ").AI_MODE == "mock"


def test_ai_mode_gia_tri_la_bi_tu_choi():
    with pytest.raises(ValidationError):
        tao(DATABASE_URL=DB_URL, JWT_SECRET_KEY=GOOD_SECRET, AI_MODE="abc")


def test_ai_model_va_log_level_mac_dinh():
    cfg = tao(DATABASE_URL=DB_URL, JWT_SECRET_KEY=GOOD_SECRET)
    assert cfg.AI_MODEL == "claude-sonnet-5-5"
    assert cfg.LOG_LEVEL == "INFO"
