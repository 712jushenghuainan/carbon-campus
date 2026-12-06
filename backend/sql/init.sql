-- ============================================================
-- 碳迹校园 v0.1 数据库初始化脚本（4 张核心表）
-- 适用：MySQL 8.0 / utf8mb4
-- 说明：本脚本只包含表结构，不包含数据库中的数据。
--       在 DBeaver 中先选择目标数据库，再执行本脚本。
--       如数据库名不同，请取消下面两行注释并修改库名。
-- ============================================================

-- CREATE DATABASE IF NOT EXISTS carbon_campus
--   DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
-- USE carbon_campus;

SET NAMES utf8mb4;

-- ------------------------------------------------------------
-- 1. 用户表
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `user` (
  `id`            BIGINT       NOT NULL AUTO_INCREMENT,
  `student_id`    VARCHAR(20)  NOT NULL COMMENT '学号',
  `username`      VARCHAR(50)  NOT NULL COMMENT '姓名',
  `password_hash` VARCHAR(255) NOT NULL COMMENT 'bcrypt 加密密码',
  `role`          ENUM('student','reviewer','admin') DEFAULT 'student' COMMENT '角色',
  `dorm_id`       BIGINT       NULL COMMENT '宿舍ID（扩展表预留）',
  `created_at`    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_student_id` (`student_id`),
  KEY `idx_user_role` (`role`),
  KEY `idx_user_dorm` (`dorm_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- ------------------------------------------------------------
-- 2. 碳因子表
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `carbon_factor` (
  `id`              BIGINT        NOT NULL AUTO_INCREMENT,
  `name`            VARCHAR(50)   NOT NULL COMMENT '行为名称',
  `unit`            VARCHAR(20)   NOT NULL COMMENT '计量单位',
  `emission_factor` DECIMAL(10,4) NOT NULL COMMENT '排放/减排因子',
  `status`          TINYINT       NOT NULL DEFAULT 1 COMMENT '1启用 0停用',
  `created_at`      TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_factor_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='碳因子表';

-- ------------------------------------------------------------
-- 3. 打卡记录表
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `activity` (
  `id`         BIGINT        NOT NULL AUTO_INCREMENT,
  `user_id`    BIGINT        NOT NULL COMMENT '用户ID',
  `factor_id`  BIGINT        NOT NULL COMMENT '碳因子ID',
  `amount`     DECIMAL(10,2) NOT NULL COMMENT '活动数量',
  `reduction`  DECIMAL(10,3) NOT NULL COMMENT '减排量（kgCO2e）',
  `image_path` VARCHAR(255)  NULL COMMENT '凭证图片路径',
  `status`     ENUM('pending','approved','rejected') NOT NULL DEFAULT 'pending' COMMENT '审核状态',
  `biz_date`   DATE          NOT NULL COMMENT '业务日期',
  `created_at` TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_activity_user_factor_date` (`user_id`, `factor_id`, `biz_date`),
  KEY `idx_activity_user_date` (`user_id`, `biz_date`),
  KEY `idx_activity_status` (`status`),
  KEY `idx_activity_factor` (`factor_id`),
  CONSTRAINT `fk_activity_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`),
  CONSTRAINT `fk_activity_factor` FOREIGN KEY (`factor_id`) REFERENCES `carbon_factor` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='打卡记录表';

-- ------------------------------------------------------------
-- 4. 积分流水表（只追加，不直接改余额）
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `points_ledger` (
  `id`         BIGINT       NOT NULL AUTO_INCREMENT,
  `user_id`    BIGINT       NOT NULL COMMENT '用户ID',
  `delta`      INT          NOT NULL COMMENT '积分变动（正/负）',
  `reason`     VARCHAR(100) NOT NULL COMMENT '变动原因',
  `ref_id`     BIGINT       NULL COMMENT '关联记录ID',
  `created_at` TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_ledger_user_time` (`user_id`, `created_at`),
  KEY `idx_ledger_ref` (`ref_id`),
  CONSTRAINT `fk_ledger_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='积分流水表';

-- ------------------------------------------------------------
-- 可选：6 类低碳行为种子数据（已存在则跳过）
-- ------------------------------------------------------------
INSERT INTO `carbon_factor` (`name`, `unit`, `emission_factor`, `status`)
SELECT '步行', 'km', 0.1710, 1
WHERE NOT EXISTS (SELECT 1 FROM `carbon_factor` WHERE `name` = '步行');

INSERT INTO `carbon_factor` (`name`, `unit`, `emission_factor`, `status`)
SELECT '骑行', 'km', 0.1710, 1
WHERE NOT EXISTS (SELECT 1 FROM `carbon_factor` WHERE `name` = '骑行');

INSERT INTO `carbon_factor` (`name`, `unit`, `emission_factor`, `status`)
SELECT '公交/地铁', 'km', 0.1210, 1
WHERE NOT EXISTS (SELECT 1 FROM `carbon_factor` WHERE `name` = '公交/地铁');

INSERT INTO `carbon_factor` (`name`, `unit`, `emission_factor`, `status`)
SELECT '节水', 'L', 0.0003, 1
WHERE NOT EXISTS (SELECT 1 FROM `carbon_factor` WHERE `name` = '节水');

INSERT INTO `carbon_factor` (`name`, `unit`, `emission_factor`, `status`)
SELECT '节电', 'kWh', 0.5810, 1
WHERE NOT EXISTS (SELECT 1 FROM `carbon_factor` WHERE `name` = '节电');

INSERT INTO `carbon_factor` (`name`, `unit`, `emission_factor`, `status`)
SELECT '光盘行动', '次', 0.2600, 1
WHERE NOT EXISTS (SELECT 1 FROM `carbon_factor` WHERE `name` = '光盘行动');
