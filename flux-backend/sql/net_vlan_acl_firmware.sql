SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- VLAN管理表（使用新表名避免冲突）
CREATE TABLE IF NOT EXISTS `net_vlan_manage` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'VLAN ID',
    `vlan_id` INT NOT NULL COMMENT 'VLAN编号',
    `name` VARCHAR(100) NOT NULL COMMENT 'VLAN名称',
    `description` TEXT COMMENT '描述',
    `ip_address` VARCHAR(50) COMMENT '网关IP',
    `subnet_mask` VARCHAR(50) COMMENT '子网掩码',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, inactive',
    `device_count` INT DEFAULT 0 COMMENT '关联设备数',
    `port_count` INT DEFAULT 0 COMMENT '关联端口数',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY `uk_vlan_id` (`vlan_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='VLAN管理表';

-- VLAN端口关联表
CREATE TABLE IF NOT EXISTS `net_vlan_port` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    `vlan_id` INT NOT NULL COMMENT 'VLAN ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `port_name` VARCHAR(100) NOT NULL COMMENT '端口名称',
    `port_type` VARCHAR(20) DEFAULT 'access' COMMENT '端口类型: access, trunk',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    UNIQUE KEY `uk_device_port` (`device_id`, `port_name`),
    INDEX `idx_vlan` (`vlan_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='VLAN端口关联表';

-- ACL管理表
CREATE TABLE IF NOT EXISTS `net_acl` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'ACL ID',
    `name` VARCHAR(100) NOT NULL COMMENT 'ACL名称',
    `acl_number` INT COMMENT 'ACL编号',
    `acl_type` VARCHAR(20) DEFAULT 'basic' COMMENT 'ACL类型: basic, advanced',
    `description` TEXT COMMENT '描述',
    `device_id` INT COMMENT '关联设备ID',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态',
    `rule_count` INT DEFAULT 0 COMMENT '规则数量',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_device` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='ACL管理表';

-- ACL规则表
CREATE TABLE IF NOT EXISTS `net_acl_rule` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '规则ID',
    `acl_id` INT NOT NULL COMMENT 'ACL ID',
    `rule_id` INT NOT NULL COMMENT '规则序号',
    `action` VARCHAR(10) NOT NULL COMMENT '动作: permit, deny',
    `protocol` VARCHAR(20) DEFAULT 'ip' COMMENT '协议',
    `source_ip` VARCHAR(50) COMMENT '源IP',
    `source_wildcard` VARCHAR(50) COMMENT '源通配符',
    `dest_ip` VARCHAR(50) COMMENT '目的IP',
    `dest_wildcard` VARCHAR(50) COMMENT '目的通配符',
    `port_operator` VARCHAR(10) COMMENT '端口操作符',
    `port_value` INT COMMENT '端口号',
    `description` TEXT COMMENT '描述',
    `hit_count` INT DEFAULT 0 COMMENT '命中次数',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_acl` (`acl_id`),
    FOREIGN KEY (`acl_id`) REFERENCES `net_acl`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='ACL规则表';

-- 固件管理表
CREATE TABLE IF NOT EXISTS `net_firmware` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '固件ID',
    `name` VARCHAR(200) NOT NULL COMMENT '固件名称',
    `version` VARCHAR(50) NOT NULL COMMENT '固件版本',
    `vendor` VARCHAR(100) COMMENT '厂商',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `model` VARCHAR(100) COMMENT '适用型号',
    `file_path` VARCHAR(500) COMMENT '文件路径',
    `file_size` BIGINT COMMENT '文件大小(字节)',
    `file_hash` VARCHAR(64) COMMENT '文件哈希(MD5)',
    `release_date` DATE COMMENT '发布日期',
    `release_notes` TEXT COMMENT '发布说明',
    `download_count` INT DEFAULT 0 COMMENT '下载次数',
    `is_latest` BOOLEAN DEFAULT FALSE COMMENT '是否最新版本',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_vendor_model` (`vendor`, `model`),
    INDEX `idx_version` (`version`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='固件管理表';

-- 固件升级记录表
CREATE TABLE IF NOT EXISTS `net_firmware_upgrade` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '升级ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `firmware_id` INT NOT NULL COMMENT '固件ID',
    `old_version` VARCHAR(50) COMMENT '原版本',
    `new_version` VARCHAR(50) COMMENT '新版本',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, upgrading, success, failed, rollback',
    `progress` INT DEFAULT 0 COMMENT '进度(0-100)',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `error_msg` TEXT COMMENT '错误信息',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='固件升级记录表';

-- 合规检查规则表
CREATE TABLE IF NOT EXISTS `net_compliance_rule` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '规则ID',
    `name` VARCHAR(100) NOT NULL COMMENT '规则名称',
    `category` VARCHAR(50) NOT NULL COMMENT '分类: security, config, protocol, access',
    `severity` VARCHAR(20) DEFAULT 'medium' COMMENT '严重程度',
    `check_command` TEXT COMMENT '检查命令',
    `expected_pattern` TEXT COMMENT '期望模式(正则)',
    `description` TEXT COMMENT '描述',
    `remediation` TEXT COMMENT '修复建议',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_category` (`category`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='合规检查规则表';

-- 合规检查记录表
CREATE TABLE IF NOT EXISTS `net_compliance_check` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '检查ID',
    `check_name` VARCHAR(100) COMMENT '检查名称',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `rule_id` INT COMMENT '规则ID',
    `rule_name` VARCHAR(100) COMMENT '规则名称',
    `result` VARCHAR(20) NOT NULL COMMENT '结果: pass, fail, error',
    `actual_value` TEXT COMMENT '实际值',
    `check_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '检查时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_result` (`result`),
    INDEX `idx_check_time` (`check_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='合规检查记录表';

-- 带宽报表表
CREATE TABLE IF NOT EXISTS `net_bandwidth_report` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '报表ID',
    `report_name` VARCHAR(100) COMMENT '报表名称',
    `report_type` VARCHAR(20) NOT NULL COMMENT '报表类型: daily, weekly, monthly',
    `device_id` INT COMMENT '设备ID',
    `interface_name` VARCHAR(100) COMMENT '接口名称',
    `avg_in_speed` DECIMAL(20,2) COMMENT '平均入速率(bps)',
    `avg_out_speed` DECIMAL(20,2) COMMENT '平均出速率(bps)',
    `max_in_speed` DECIMAL(20,2) COMMENT '最大入速率(bps)',
    `max_out_speed` DECIMAL(20,2) COMMENT '最大出速率(bps)',
    `avg_bandwidth_usage` DECIMAL(5,2) COMMENT '平均带宽使用率(%)',
    `max_bandwidth_usage` DECIMAL(5,2) COMMENT '最大带宽使用率(%)',
    `total_in_bytes` BIGINT COMMENT '总入流量(字节)',
    `total_out_bytes` BIGINT COMMENT '总出流量(字节)',
    `report_date` DATE COMMENT '报表日期',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_report_date` (`report_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='带宽报表表';

-- 插入默认VLAN
INSERT INTO `net_vlan_manage` (`vlan_id`, `name`, `description`, `status`) VALUES
(1, 'Default', '默认VLAN', 'active'),
(10, 'Management', '管理VLAN', 'active'),
(20, 'Server', '服务器VLAN', 'active'),
(30, 'Office', '办公VLAN', 'active'),
(40, 'Guest', '访客VLAN', 'active'),
(100, 'Test', '测试VLAN', 'active');

-- 插入默认合规检查规则
INSERT INTO `net_compliance_rule` (`name`, `category`, `severity`, `check_command`, `expected_pattern`, `description`, `remediation`) VALUES
('SNMP Community检查', 'security', 'high', 'display current-configuration | include snmp-agent community', 'snmp-agent community read', '检查是否使用默认SNMP Community', '修改SNMP Community为强密码'),
('Telnet服务检查', 'security', 'medium', 'display current-configuration | include telnet', NULL, '检查是否启用了Telnet服务', '建议使用SSH替代Telnet'),
('密码复杂度检查', 'security', 'high', 'display current-configuration | include password', NULL, '检查密码复杂度配置', '配置密码复杂度策略'),
('日志服务器配置', 'config', 'medium', 'display current-configuration | include info-center', 'info-center loghost', '检查是否配置日志服务器', '配置日志服务器用于审计'),
('NTP服务器配置', 'config', 'low', 'display current-configuration | include ntp', 'ntp-service', '检查是否配置NTP服务器', '配置NTP服务器保证时间同步'),
('ACL配置检查', 'access', 'medium', 'display acl all', NULL, '检查ACL配置是否完整', '根据安全策略完善ACL配置'),
('接口安全检查', 'security', 'high', 'display port-security', NULL, '检查端口安全配置', '启用端口安全防止MAC泛洪'),
('STP保护检查', 'protocol', 'medium', 'display stp', NULL, '检查STP保护机制', '启用BPDU保护和根保护');

-- 插入默认固件
INSERT INTO `net_firmware` (`name`, `version`, `vendor`, `device_type`, `model`, `release_date`, `release_notes`, `is_latest`) VALUES
('Huawei S5720 V200R011', 'V200R011C10', 'Huawei', 'switch', 'S5720', '2024-01-15', '修复安全漏洞，提升性能', TRUE),
('Huawei S6720 V200R011', 'V200R011C10', 'Huawei', 'switch', 'S6720', '2024-01-15', '修复安全漏洞，提升性能', TRUE),
('H3C S5560 R6728', 'R6728P01', 'H3C', 'switch', 'S5560', '2024-02-20', '新增功能，修复Bug', TRUE),
('Cisco IOS 15.2', '15.2(7)E', 'Cisco', 'switch', 'Catalyst 2960', '2024-03-10', '安全更新', TRUE);
