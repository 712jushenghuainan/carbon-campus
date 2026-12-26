-- ============================================================
-- 碳迹校园 测试数据种子脚本（成员 B 本地 MySQL 演示用）
-- 用法：先用 init.sql 建好表，再执行本脚本插入测试数据
-- 执行环境：MySQL 8.0，数据库 carbon_campus
-- 说明：本脚本可重复执行（已存在的数据会跳过，不会重复插入）
-- ============================================================
SET NAMES utf8mb4;
USE carbon_campus;

-- ------------------------------------------------------------
-- 1. 测试账号（密码统一 123456，已用 bcrypt 加密）
--    登录用 student_id（学号），不是姓名
-- ------------------------------------------------------------
INSERT INTO `user` (`student_id`, `username`, `password_hash`, `role`)
SELECT '20240001', '张三', '$2a$10$DM2RbW8/x8pTzH/aP35QKu3tnYtEodhHZyFqOlbt8RBPj1YU3Njc2', 'student'
WHERE NOT EXISTS (SELECT 1 FROM `user` WHERE `student_id` = '20240001');

INSERT INTO `user` (`student_id`, `username`, `password_hash`, `role`)
SELECT '20240002', '王五', '$2a$10$DM2RbW8/x8pTzH/aP35QKu3tnYtEodhHZyFqOlbt8RBPj1YU3Njc2', 'reviewer'
WHERE NOT EXISTS (SELECT 1 FROM `user` WHERE `student_id` = '20240002');

INSERT INTO `user` (`student_id`, `username`, `password_hash`, `role`)
SELECT '20240003', '孙七', '$2a$10$DM2RbW8/x8pTzH/aP35QKu3tnYtEodhHZyFqOlbt8RBPj1YU3Njc2', 'admin'
WHERE NOT EXISTS (SELECT 1 FROM `user` WHERE `student_id` = '20240003');


-- ------------------------------------------------------------
-- 验证：执行完应能看到 3 个账号、6 个碳因子
SELECT COUNT(*) FROM `user`;          -- 应为 3
SELECT COUNT(*) FROM `carbon_factor`; -- 应为 6
-- ============================================================