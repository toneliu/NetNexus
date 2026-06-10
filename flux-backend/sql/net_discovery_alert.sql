SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 设备发现记录表
CREATE TABLE IF NOT EXISTS `net_discovery_record` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `scan_name` VARCHAR(100) COMMENT '扫描名称',
    `scan_type` VARCHAR(20) DEFAULT 'ping' COMMENT '扫描类型: ping, snmp, arp',
    `ip_range` VARCHAR(200) COMMENT 'IP范围',
    `total_ips` INT COMMENT '扫描IP总数',
    `found_count` INT DEFAULT 0 COMMENT '发现设备数',
    `new_count` INT DEFAULT 0 COMMENT '新增设备数',
    `status` VARCHAR(20) DEFAULT 'running' COMMENT '状态: running, completed, failed',
    `start_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `result_data` TEXT COMMENT '结果数据(JSON)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_status` (`status`),
    INDEX `idx_start_time` (`start_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备发现记录表';

-- 网络告警表
CREATE TABLE IF NOT EXISTS `net_alert` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '告警ID',
    `alert_type` VARCHAR(30) NOT NULL COMMENT '告警类型: device_down, device_up, high_cpu, high_memory, config_change, port_down, port_up',
    `alert_level` VARCHAR(10) NOT NULL COMMENT '告警级别: info, warning, critical',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `device_ip` VARCHAR(50) COMMENT '设备IP',
    `title` VARCHAR(200) NOT NULL COMMENT '告警标题',
    `content` TEXT COMMENT '告警内容',
    `is_read` BOOLEAN DEFAULT FALSE COMMENT '是否已读',
    `is_resolved` BOOLEAN DEFAULT FALSE COMMENT '是否已解决',
    `resolved_time` DATETIME COMMENT '解决时间',
    `resolved_by` VARCHAR(64) COMMENT '解决人',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_alert_type` (`alert_type`),
    INDEX `idx_alert_level` (`alert_level`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_is_read` (`is_read`),
    INDEX `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络告警表';

-- 告警规则表
CREATE TABLE IF NOT EXISTS `net_alert_rule` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '规则ID',
    `name` VARCHAR(100) NOT NULL COMMENT '规则名称',
    `rule_type` VARCHAR(30) NOT NULL COMMENT '规则类型',
    `condition_expr` TEXT COMMENT '条件表达式(JSON)',
    `alert_level` VARCHAR(10) DEFAULT 'warning' COMMENT '告警级别',
    `notify_type` VARCHAR(20) DEFAULT 'system' COMMENT '通知方式: system, email, sms',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='告警规则表';

-- 网络拓扑图表
CREATE TABLE IF NOT EXISTS `net_topology_map` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '拓扑图ID',
    `name` VARCHAR(100) NOT NULL COMMENT '拓扑图名称',
    `description` TEXT COMMENT '描述',
    `layout_type` VARCHAR(20) DEFAULT 'auto' COMMENT '布局类型: auto, manual',
    `topology_data` LONGTEXT COMMENT '拓扑数据(JSON)',
    `is_default` BOOLEAN DEFAULT FALSE COMMENT '是否默认',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络拓扑图表';

-- SNMP采集配置表
CREATE TABLE IF NOT EXISTS `net_snmp_collector` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '采集器ID',
    `name` VARCHAR(100) NOT NULL COMMENT '采集器名称',
    `device_id` INT COMMENT '设备ID(NULL表示所有设备)',
    `collect_type` VARCHAR(30) NOT NULL COMMENT '采集类型: traffic, cpu, memory, interface',
    `snmp_community` VARCHAR(100) COMMENT 'SNMP Community',
    `snmp_version` VARCHAR(10) DEFAULT 'v2c' COMMENT 'SNMP版本',
    `interval_seconds` INT DEFAULT 300 COMMENT '采集间隔(秒)',
    `oids` TEXT COMMENT 'OID列表(JSON)',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `last_collect_time` DATETIME COMMENT '上次采集时间',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='SNMP采集配置表';

-- 告警通知记录表
CREATE TABLE IF NOT EXISTS `net_alert_notify` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '通知ID',
    `alert_id` INT NOT NULL COMMENT '告警ID',
    `notify_type` VARCHAR(20) NOT NULL COMMENT '通知类型',
    `notify_to` VARCHAR(200) COMMENT '通知对象',
    `notify_content` TEXT COMMENT '通知内容',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, sent, failed',
    `send_time` DATETIME COMMENT '发送时间',
    `error_msg` TEXT COMMENT '错误信息',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_alert` (`alert_id`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='告警通知记录表';

-- 插入默认告警规则
INSERT INTO `net_alert_rule` (`name`, `rule_type`, `condition_expr`, `alert_level`, `notify_type`) VALUES
('设备离线告警', 'device_down', '{"check_type": "ping", "timeout": 5}', 'critical', 'system'),
('设备上线通知', 'device_up', '{"check_type": "ping"}', 'info', 'system'),
('CPU使用率过高', 'high_cpu', '{"threshold": 80}', 'warning', 'system'),
('内存使用率过高', 'high_memory', '{"threshold": 80}', 'warning', 'system'),
('端口状态变更', 'port_change', '{}', 'info', 'system');

-- 插入默认SNMP采集配置
INSERT INTO `net_snmp_collector` (`name`, `collect_type`, `snmp_community`, `interval_seconds`, `oids`, `is_active`) VALUES
('端口流量采集', 'traffic', 'public', 300, '["1.3.6.1.2.1.2.2.1.10", "1.3.6.1.2.1.2.2.1.16"]', TRUE),
('CPU采集', 'cpu', 'public', 300, '["1.3.6.1.4.1.2021.11.9.0", "1.3.6.1.4.1.2021.11.10.0"]', TRUE),
('内存采集', 'memory', 'public', 300, '["1.3.6.1.4.1.2021.4.6.0", "1.3.6.1.4.1.2021.4.5.0"]', TRUE);
