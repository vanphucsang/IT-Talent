-- Rollback 001: xóa toàn bộ 7 bảng (MẤT DỮ LIỆU). migrate.py yêu cầu gõ tên database để xác nhận.
DROP TABLE IF EXISTS job_skills;
DROP TABLE IF EXISTS jobs;
DROP TABLE IF EXISTS cv_files;
DROP TABLE IF EXISTS profile_skills;
DROP TABLE IF EXISTS skills;
DROP TABLE IF EXISTS profiles;
DROP TABLE IF EXISTS users;
