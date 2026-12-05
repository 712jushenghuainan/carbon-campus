-- 创建数据库
CREATE DATABASE IF NOT EXISTS carbon_campus DEFAULT CHARSET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE carbon_campus;

-- 1. 用户表
CREATE TABLE `user` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `student_id` VARCHAR(20) UNIQUE NOT NULL COMMENT '学号',
  `username` VARCHAR(50) NOT NULL COMMENT '姓名',
  `password_hash` VARCHAR(255) NOT NULL COMMENT '加密密码',
  `role` ENUM('student', 'reviewer', 'admin') DEFAULT 'student',
  `dorm_id` BIGINT DEFAULT NULL,
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 2. 碳因子表
CREATE TABLE `carbon_factor` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(50) NOT NULL COMMENT '行为名称如步行',
  `unit` VARCHAR(20) NOT NULL COMMENT '单位(km/次/度)',
  `emission_factor` DECIMAL(10,4) NOT NULL COMMENT '排放/减排因子',
  `status` TINYINT DEFAULT 1 COMMENT '1启用 0停用',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 3. 打卡记录表
CREATE TABLE `activity` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `user_id` BIGINT NOT NULL,
  `factor_id` BIGINT NOT NULL,
  `amount` DECIMAL(10,2) NOT NULL COMMENT '活动数量',
  `reduction` DECIMAL(10,3) NOT NULL COMMENT '减排量kg',
  `image_path` VARCHAR(255) DEFAULT NULL COMMENT '凭证图片路径',
  `status` ENUM('pending', 'approved', 'rejected') DEFAULT 'pending',
  `biz_date` DATE NOT NULL COMMENT '业务日期(用于防重复打卡)',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY `uk_user_factor_date` (`user_id`, `factor_id`, `biz_date`) -- 防作弊联合唯一键
) ENGINE=InnoDB;

-- 4. 积分账本表
CREATE TABLE `points_ledger` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `user_id` BIGINT NOT NULL,
  `delta` INT NOT NULL COMMENT '积分变动(整数)',
  `reason` VARCHAR(100) NOT NULL COMMENT '变动原因',
  `ref_id` BIGINT DEFAULT NULL COMMENT '关联记录id',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
