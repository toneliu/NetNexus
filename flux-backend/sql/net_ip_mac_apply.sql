SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- IP/MAC 地址申请表
CREATE TABLE IF NOT EXISTS `net_ip_mac_apply` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '申请ID',
    `apply_no` VARCHAR(50) NOT NULL UNIQUE COMMENT '申请编号',
    `apply_type` VARCHAR(20) NOT NULL COMMENT '申请类型: ip_only, mac_only, ip_mac_bind',
    `ip_address` VARCHAR(50) COMMENT '申请IP地址',
    `mac_address` VARCHAR(50) COMMENT '申请MAC地址',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `device_location` VARCHAR(200) COMMENT '设备位置',
    `apply_reason` TEXT COMMENT '申请原因',
    `apply_user_id` INT COMMENT '申请人ID',
    `apply_user_name` VARCHAR(64) COMMENT '申请人姓名',
    `apply_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '申请时间',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, approved, rejected, cancelled',
    `approve_user_id` INT COMMENT '审批人ID',
    `approve_user_name` VARCHAR(64) COMMENT '审批人姓名',
    `approve_time` DATETIME COMMENT '审批时间',
    `approve_remark` TEXT COMMENT '审批备注',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_apply_no` (`apply_no`),
    INDEX `idx_status` (`status`),
    INDEX `idx_apply_user` (`apply_user_id`),
    INDEX `idx_apply_time` (`apply_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='IP/MAC地址申请表';

-- IP/MAC 绑定表
CREATE TABLE IF NOT EXISTS `net_ip_mac_bind` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '绑定ID',
    `ip_address` VARCHAR(50) NOT NULL COMMENT 'IP地址',
    `mac_address` VARCHAR(50) NOT NULL COMMENT 'MAC地址',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `device_location` VARCHAR(200) COMMENT '设备位置',
    `vlan_id` INT COMMENT 'VLAN ID',
    `switch_id` INT COMMENT '交换机ID',
    `switch_port` VARCHAR(50) COMMENT '交换机端口',
    `bind_type` VARCHAR(20) DEFAULT 'static' COMMENT '绑定类型: static, dynamic',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, inactive',
    `apply_id` INT COMMENT '关联申请ID',
    `remark` TEXT COMMENT '备注',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY `uk_ip_mac` (`ip_address`, `mac_address`),
    INDEX `idx_ip` (`ip_address`),
    INDEX `idx_mac` (`mac_address`),
    INDEX `idx_switch` (`switch_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='IP/MAC绑定表';

-- 审批流程配置表
CREATE TABLE IF NOT EXISTS `net_approval_config` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '配置ID',
    `apply_type` VARCHAR(20) NOT NULL COMMENT '申请类型',
    `approve_user_id` INT NOT NULL COMMENT '审批人ID',
    `approve_user_name` VARCHAR(64) COMMENT '审批人姓名',
    `approve_order` INT DEFAULT 1 COMMENT '审批顺序',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_apply_type` (`apply_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='审批流程配置表';

-- 插入默认审批配置
INSERT INTO `net_approval_config` (`apply_type`, `approve_user_id`, `approve_user_name`, `approve_order`) VALUES
('ip_only', 1, '管理员', 1),
('mac_only', 1, '管理员', 1),
('ip_mac_bind', 1, '管理员', 1);
