import os
import sys
from dotenv import dotenv_values
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MIGRATIONS_DIR = os.path.join(BASE_DIR, "migrations")
SAMPLE_FILE = os.path.join(BASE_DIR, "dev", "sample_data.sql")
ENV_FILE = os.path.join(os.path.dirname(BASE_DIR), "backend", ".env")
HELP = """Cách dùng: python database/migrate.py <lệnh> [--test] [--yes]
  create-db    Tạo database (nếu chưa có) theo DATABASE_URL
  status       Xem migration nào đã áp dụng
  up           Áp dụng các migration chưa chạy
  down         Hoàn tác migration gần nhất (cần gõ tên database để xác nhận)
  baseline     Đánh dấu database cũ (đã có bảng và 60 kỹ năng) là đã áp dụng, không chạy lại SQL
  sample-data  Nạp dữ liệu mẫu cho môi trường phát triển (chỉ khi bảng users còn trống)
  --test       Dùng TEST_DATABASE_URL thay cho DATABASE_URL
  --yes        Bỏ qua bước hỏi xác nhận"""


def get_url(use_test):
    name = "TEST_DATABASE_URL" if use_test else "DATABASE_URL"
    url = os.environ.get(name) or dotenv_values(ENV_FILE).get(name)
    if not url:
        sys.exit("Thiếu " + name + " (đặt trong backend/.env hoặc biến môi trường)")
    return url


def list_migrations():
    names = sorted(f[:-len(".up.sql")] for f in os.listdir(MIGRATIONS_DIR) if f.endswith(".up.sql"))
    return names


def read_statements(path):
    with open(path, encoding="utf-8") as file:
        lines = [line for line in file.read().splitlines() if not line.strip().startswith("--")]
    return [part.strip() for part in "\n".join(lines).split(";") if part.strip()]


def run_file(conn, path):
    for statement in read_statements(path):
        conn.exec_driver_sql(statement)


def ensure_table(conn):
    conn.exec_driver_sql(
        "CREATE TABLE IF NOT EXISTS schema_migrations ("
        "version VARCHAR(100) PRIMARY KEY, applied_at DATETIME DEFAULT CURRENT_TIMESTAMP)"
    )


def applied_versions(conn):
    ensure_table(conn)
    return [row[0] for row in conn.exec_driver_sql("SELECT version FROM schema_migrations ORDER BY version")]


def confirm(question, expected, skip):
    if skip:
        return
    answer = input(question + " ").strip()
    if answer != expected:
        sys.exit("Đã hủy, không có gì bị thay đổi.")


def table_exists(conn, name):
    return conn.exec_driver_sql("SHOW TABLES LIKE '" + name + "'").fetchone() is not None


def create_db(url):
    parsed = make_url(url)
    engine = create_engine(parsed._replace(database=None))
    with engine.connect() as conn:
        conn.exec_driver_sql(
            "CREATE DATABASE IF NOT EXISTS `" + parsed.database + "` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
    print("Database", parsed.database, "đã sẵn sàng")


def show_status(engine):
    with engine.connect() as conn:
        done = applied_versions(conn)
    for version in list_migrations():
        print("[x]" if version in done else "[ ]", version)


def migrate_up(engine):
    with engine.connect() as conn:
        done = applied_versions(conn)
        pending = [version for version in list_migrations() if version not in done]
        if not pending:
            print("Không có migration nào cần áp dụng")
        for version in pending:
            print("Đang áp dụng", version)
            run_file(conn, os.path.join(MIGRATIONS_DIR, version + ".up.sql"))
            conn.exec_driver_sql("INSERT INTO schema_migrations (version) VALUES ('" + version + "')")
            conn.commit()
            print("Xong", version)


def migrate_down(engine, database, skip):
    with engine.connect() as conn:
        done = applied_versions(conn)
        if not done:
            sys.exit("Chưa có migration nào để hoàn tác")
        version = done[-1]
        confirm("Hoàn tác " + version + " trên database '" + database + "'. Gõ tên database để xác nhận:", database, skip)
        run_file(conn, os.path.join(MIGRATIONS_DIR, version + ".down.sql"))
        conn.exec_driver_sql("DELETE FROM schema_migrations WHERE version = '" + version + "'")
        conn.commit()
        print("Đã hoàn tác", version)


def baseline(engine):
    with engine.connect() as conn:
        done = applied_versions(conn)
        if done:
            sys.exit("Database đã có lịch sử migration, không cần baseline")
        if not table_exists(conn, "users"):
            sys.exit("Database chưa có bảng, hãy dùng lệnh up")
        if conn.exec_driver_sql("SELECT COUNT(*) FROM skills").scalar() < 60:
            sys.exit("Bảng skills chưa đủ 60 kỹ năng chuẩn, hãy kiểm tra trước khi baseline")
        for version in list_migrations():
            conn.exec_driver_sql("INSERT INTO schema_migrations (version) VALUES ('" + version + "')")
        conn.commit()
        print("Đã đánh dấu", len(list_migrations()), "migration là đã áp dụng")


def load_sample_data(engine, database, skip):
    with engine.connect() as conn:
        if conn.exec_driver_sql("SELECT COUNT(*) FROM users").scalar() > 0:
            sys.exit("Bảng users đã có dữ liệu, không nạp dữ liệu mẫu để tránh ghi đè")
        confirm("Dữ liệu mẫu có tài khoản mật khẩu công khai, chỉ dùng cho phát triển. Gõ tên database '" + database + "' để nạp:", database, skip)
        run_file(conn, SAMPLE_FILE)
        conn.commit()
        print("Đã nạp dữ liệu mẫu")


def main():
    args = sys.argv[1:]
    flags = [arg for arg in args if arg.startswith("--")]
    commands = [arg for arg in args if not arg.startswith("--")]
    if len(commands) != 1 or any(flag not in ("--test", "--yes") for flag in flags):
        sys.exit(HELP)
    command = commands[0]
    if command not in ("create-db", "status", "up", "down", "baseline", "sample-data"):
        sys.exit(HELP)
    url = get_url("--test" in flags)
    database = make_url(url).database
    skip = "--yes" in flags
    if command == "create-db":
        create_db(url)
        return
    engine = create_engine(url)
    match command:
        case "status":
            show_status(engine)
        case "up":
            migrate_up(engine)
        case "down":
            migrate_down(engine, database, skip)
        case "baseline":
            baseline(engine)
        case "sample-data":
            load_sample_data(engine, database, skip)


if __name__ == "__main__":
    main()
