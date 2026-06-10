SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 链路层发现表
CREATE TABLE IF NOT EXISTS `net_lldp_neighbor` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `device_id` INT NOT NULL COMMENT '本端设备ID',
    `local_interface` VARCHAR(100) NOT NULL COMMENT '本端接口',
    `remote_device_name` VARCHAR(100) COMMENT '远端设备名',
    `remote_device_id` INT COMMENT '远端设备ID',
    `remote_interface` VARCHAR(100) COMMENT '远端接口',
    `remote_chassis_id` VARCHAR(50) COMMENT '远端机箱ID',
    `remote_management_ip` VARCHAR(50) COMMENT '远端管理IP',
    `remote_platform` VARCHAR(100) COMMENT '远端平台',
    `capability` VARCHAR(50) COMMENT '能力: bridge, router, wlan, phone',
    `last_update` DATETIME COMMENT '最后更新时间',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_remote_device` (`remote_device_id`),
    UNIQUE KEY `uk_device_interface` (`device_id`, `local_interface`, `remote_device_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='链路层发现表';

-- 链路发现历史表
CREATE TABLE IF NOT EXISTS `net_lldp_history` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '历史ID',
    `device_id` INT COMMENT '设备ID',
    `local_interface` VARCHAR(100) COMMENT '本端接口',
    `remote_device_name` VARCHAR(100) COMMENT '远端设备名',
    `remote_interface` VARCHAR(100) COMMENT '远端接口',
    `event_type` VARCHAR(20) COMMENT '事件类型: discovered, removed, changed',
    `event_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '事件时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_event_time` (`event_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='链路发现历史表';

-- 网络服务监控表
CREATE TABLE IF NOT EXISTS `net_service_monitor` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '监控ID',
    `name` VARCHAR(100) NOT NULL COMMENT '服务名称',
    `service_type` VARCHAR(20) NOT NULL COMMENT '服务类型: http, https, dns, smtp, imap, pop3, ftp, ssh, telnet, tcp, udp',
    `target_host` VARCHAR(100) NOT NULL COMMENT '目标主机',
    `target_port` INT COMMENT '目标端口',
    `check_interval` INT DEFAULT 60 COMMENT '检查间隔(秒)',
    `timeout_seconds` INT DEFAULT 10 COMMENT '超时时间(秒)',
    `retry_count` INT DEFAULT 3 COMMENT '重试次数',
    `expected_status` VARCHAR(50) COMMENT '期望状态',
    `expected_content` TEXT COMMENT '期望内容',
    `ssl_verify` BOOLEAN DEFAULT FALSE COMMENT '是否验证SSL',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `status` VARCHAR(20) DEFAULT 'unknown' COMMENT '当前状态: up, down, degraded, unknown',
    `response_time` INT COMMENT '响应时间(ms)',
    `last_check_time` DATETIME COMMENT '最后检查时间',
    `last_status_change` DATETIME COMMENT '最后状态变更',
    `uptime_24h` DECIMAL(5,2) COMMENT '24小时可用率(%)',
    `uptime_7d` DECIMAL(5,2) COMMENT '7天可用率(%)',
    `uptime_30d` DECIMAL(5,2) COMMENT '30天可用率(%)',
    `description` TEXT COMMENT '描述',
    `notify_on_failure` BOOLEAN DEFAULT TRUE COMMENT '失败时通知',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_service_type` (`service_type`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络服务监控表';

-- 服务监控记录表
CREATE TABLE IF NOT EXISTS `net_service_monitor_log` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    `monitor_id` INT NOT NULL COMMENT '监控ID',
    `status` VARCHAR(20) NOT NULL COMMENT '状态: up, down, degraded',
    `response_time` INT COMMENT '响应时间(ms)',
    `status_code` INT COMMENT '状态码',
    `error_msg` TEXT COMMENT '错误信息',
    `check_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '检查时间',
    INDEX `idx_monitor` (`monitor_id`),
    INDEX `idx_check_time` (`check_time`),
    FOREIGN KEY (`monitor_id`) REFERENCES `net_service_monitor`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='服务监控记录表';

-- 线缆管理表
CREATE TABLE IF NOT EXISTS `net_cable` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '线缆ID',
    `cable_code` VARCHAR(50) NOT NULL COMMENT '线缆编号',
    `cable_type` VARCHAR(20) NOT NULL COMMENT '线缆类型: cat5, cat5e, cat6, cat6a, fiber_single, fiber_multi, coaxial, power',
    `cable_grade` VARCHAR(20) COMMENT '线缆等级: utp, ftp, stp, sftp',
    `length` DECIMAL(10,2) COMMENT '长度(米)',
    `color` VARCHAR(20) COMMENT '颜色',
    `source_device_id` INT COMMENT '源设备ID',
    `source_device_name` VARCHAR(100) COMMENT '源设备名称',
    `source_port` VARCHAR(100) COMMENT '源端口',
    `dest_device_id` INT COMMENT '目的设备ID',
    `dest_device_name` VARCHAR(100) COMMENT '目的设备名称',
    `dest_port` VARCHAR(100) COMMENT '目的端口',
    `patch_panel` VARCHAR(100) COMMENT '配线架',
    `patch_panel_port` VARCHAR(50) COMMENT '配线架端口',
    `location_path` TEXT COMMENT '走线路径',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, inactive, damaged, testing',
    `install_date` DATE COMMENT '安装日期',
    `last_test_date` DATE COMMENT '最后测试日期',
    `test_result` VARCHAR(20) COMMENT '测试结果: pass, fail, pending',
    `notes` TEXT COMMENT '备注',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY `uk_cable_code` (`cable_code`),
    INDEX `idx_source_device` (`source_device_id`),
    INDEX `idx_dest_device` (`dest_device_id`),
    INDEX `idx_cable_type` (`cable_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='线缆管理表';

-- 配线架表
CREATE TABLE IF NOT EXISTS `net_patch_panel` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '配线架ID',
    `name` VARCHAR(100) NOT NULL COMMENT '配线架名称',
    `code` VARCHAR(50) NOT NULL COMMENT '配线架编号',
    `panel_type` VARCHAR(20) NOT NULL COMMENT '类型: copper, fiber',
    `port_count` INT NOT NULL COMMENT '端口数',
    `used_ports` INT DEFAULT 0 COMMENT '已用端口数',
    `cabinet_id` INT COMMENT '所在机柜ID',
    `u_position` INT COMMENT 'U位',
    `room_id` INT COMMENT '所在机房ID',
    `description` TEXT COMMENT '描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY `uk_code` (`code`),
    INDEX `idx_cabinet` (`cabinet_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配线架表';

-- 配线架端口表
CREATE TABLE IF NOT EXISTS `net_patch_panel_port` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '端口ID',
    `panel_id` INT NOT NULL COMMENT '配线架ID',
    `port_number` INT NOT NULL COMMENT '端口号',
    `port_name` VARCHAR(50) COMMENT '端口名称',
    `port_type` VARCHAR(20) COMMENT '端口类型',
    `status` VARCHAR(20) DEFAULT 'available' COMMENT '状态: available, used, damaged, reserved',
    `cable_id` INT COMMENT '连接线缆ID',
    `connected_device_id` INT COMMENT '连接设备ID',
    `connected_port` VARCHAR(100) COMMENT '连接端口',
    `label` VARCHAR(100) COMMENT '标签',
    `notes` TEXT COMMENT '备注',
    INDEX `idx_panel` (`panel_id`),
    INDEX `idx_status` (`status`),
    FOREIGN KEY (`panel_id`) REFERENCES `net_patch_panel`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配线架端口表';

-- 告警升级规则表
CREATE TABLE IF NOT EXISTS `net_alert_escalation` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '规则ID',
    `name` VARCHAR(100) NOT NULL COMMENT '规则名称',
    `alert_type` VARCHAR(30) COMMENT '告警类型',
    `severity` VARCHAR(20) COMMENT '告警级别',
    `device_group_id` INT COMMENT '设备分组ID',
    `escalation_levels` TEXT NOT NULL COMMENT '升级级别(JSON)',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_alert_type` (`alert_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='告警升级规则表';

-- 告警升级记录表
CREATE TABLE IF NOT EXISTS `net_alert_escalation_log` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    `alert_id` INT COMMENT '告警ID',
    `escalation_rule_id` INT COMMENT '升级规则ID',
    `escalation_level` INT COMMENT '升级级别',
    `escalated_to` VARCHAR(100) COMMENT '升级给谁',
    `escalation_method` VARCHAR(20) COMMENT '升级方式: email, sms, phone, ticket',
    `escalation_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '升级时间',
    `acknowledged` BOOLEAN DEFAULT FALSE COMMENT '是否已确认',
    `acknowledged_time` DATETIME COMMENT '确认时间',
    `acknowledged_by` VARCHAR(64) COMMENT '确认人',
    INDEX `idx_alert` (`alert_id`),
    INDEX `idx_escalation_time` (`escalation_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='告警升级记录表';

-- 网络设备端口映射表
CREATE TABLE IF NOT EXISTS `net_port_mapping` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '映射ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `port_name` VARCHAR(100) NOT NULL COMMENT '端口名称',
    `port_index` INT COMMENT '端口索引',
    `port_type` VARCHAR(30) COMMENT '端口类型',
    `speed` VARCHAR(20) COMMENT '速率',
    `admin_status` VARCHAR(10) COMMENT '管理状态: up, down',
    `oper_status` VARCHAR(10) COMMENT '操作状态: up, down',
    `description` VARCHAR(200) COMMENT '描述',
    `vlan_id` INT COMMENT 'VLAN ID',
    `vlan_name` VARCHAR(50) COMMENT 'VLAN名称',
    `mac_address` VARCHAR(50) COMMENT 'MAC地址',
    `connected_device_id` INT COMMENT '连接设备ID',
    `connected_device_name` VARCHAR(100) COMMENT '连接设备名',
    `connected_port` VARCHAR(100) COMMENT '连接端口',
    `in_octets` BIGINT COMMENT '入字节数',
    `out_octets` BIGINT COMMENT '出字节数',
    `in_errors` BIGINT COMMENT '入错误数',
    `out_errors` BIGINT COMMENT '出错误数',
    `last_change` DATETIME COMMENT '最后状态变更',
    `collect_time` DATETIME COMMENT '采集时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_oper_status` (`oper_status`),
    UNIQUE KEY `uk_device_port` (`device_id`, `port_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络设备端口映射表';

-- 网络设备电源管理表
CREATE TABLE IF NOT EXISTS `net_device_power` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `power_supply` VARCHAR(50) COMMENT '电源模块',
    `power_status` VARCHAR(20) COMMENT '状态: normal, warning, critical, absent',
    `input_voltage` DECIMAL(10,2) COMMENT '输入电压(V)',
    `input_current` DECIMAL(10,2) COMMENT '输入电流(A)',
    `output_power` DECIMAL(10,2) COMMENT '输出功率(W)',
    `temperature` DECIMAL(5,2) COMMENT '温度(℃)',
    `fan_speed` INT COMMENT '风扇转速(RPM)',
    `collect_time` DATETIME COMMENT '采集时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_collect_time` (`collect_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络设备电源管理表';

-- 插入默认服务监控
INSERT INTO `net_service_monitor` (`name`, `service_type`, `target_host`, `target_port`, `check_interval`, `expected_status`, `description`) VALUES
('Web服务监控', 'http', '10.0.0.100', 80, 60, '200', '监控Web服务可用性'),
('API服务监控', 'https', '10.0.0.101', 443, 60, '200', '监控API服务可用性'),
('DNS服务监控', 'dns', '10.0.0.1', 53, 300, NULL, '监控DNS服务可用性'),
('邮件服务监控', 'smtp', '10.0.0.50', 25, 300, NULL, '监控邮件服务可用性'),
('数据库服务监控', 'tcp', '10.0.0.102', 3306, 60, NULL, '监控MySQL服务可用性'),
('Redis服务监控', 'tcp', '10.0.0.103', 6379, 60, NULL, '监控Redis服务可用性');

-- 插入默认配线架
INSERT INTO `net_patch_panel` (`name`, `code`, `panel_type`, `port_count`, `cabinet_id`, `u_position`, `room_id`) VALUES
('A01-配线架-1', 'PP-A01-01', 'copper', 24, 1, 1, 1),
('A01-配线架-2', 'PP-A01-02', 'copper', 24, 1, 2, 1),
('A02-配线架-1', 'PP-A02-01', 'copper', 24, 2, 1, 1),
('A02-光纤配线架', 'PP-A02-02', 'fiber', 12, 2, 2, 1);

-- 插入默认告警升级规则
INSERT INTO `net_alert_escalation` (`name`, `alert_type`, `severity`, `escalation_levels`) VALUES
('严重告警升级', 'device_down', 'critical', '[{"level":1,"delay_minutes":5,"notify_to":"网络管理员","method":"sms"},{"level":2,"delay_minutes":15,"notify_to":"运维经理","method":"phone"},{"level":3,"delay_minutes":30,"notify_to":"IT总监","method":"phone"}]'),
('警告升级', NULL, 'warning', '[{"level":1,"delay_minutes":30,"notify_to":"网络管理员","method":"email"},{"level":2,"delay_minutes":120,"notify_to":"运维经理","method":"email"}]'),
('性能告警升级', 'high_cpu', 'critical', '[{"level":1,"delay_minutes":10,"notify_to":"网络管理员","method":"sms"},{"level":2,"delay_minutes":30,"notify_to":"运维经理","method":"phone"}]');

-- 插入默认线缆
INSERT INTO `net_cable` (`cable_code`, `cable_type`, `cable_grade`, `length`, `color`, `source_device_name`, `source_port`, `dest_device_name`, `dest_port`, `status`, `install_date`) VALUES
('CBL-001', 'cat6', 'utp', 3.00, '蓝色', 'Core-SW-01', 'GE0/0/1', 'Agg-SW-01', 'GE0/0/1', 'active', '2024-01-15'),
('CBL-002', 'cat6', 'utp', 3.00, '蓝色', 'Core-SW-01', 'GE0/0/2', 'Agg-SW-02', 'GE0/0/1', 'active', '2024-01-15'),
('CBL-003', 'cat6', 'utp', 5.00, '绿色', 'Agg-SW-01', 'GE0/0/1', 'Acc-SW-01', 'GE0/0/1', 'active', '2024-02-01'),
('CBL-004', 'cat6', 'utp', 5.00, '绿色', 'Agg-SW-02', 'GE0/0/1', 'Acc-SW-02', 'GE0/0/1', 'active', '2024-02-01'),
('CBL-005', 'fiber_single', NULL, 50.00, '黄色', 'Core-SW-01', 'XGE0/0/1', 'Router-01', 'GE0/0/0', 'active', '2024-01-15');

-- 插入默认LLDP邻居
INSERT INTO `net_lldp_neighbor` (`device_id`, `local_interface`, `remote_device_name`, `remote_device_id`, `remote_interface`, `remote_management_ip`, `capability`, `last_update`) VALUES
(1, 'GE0/0/1', 'Agg-SW-01', 2, 'GE0/0/1', '192.168.1.2', 'bridge', '2026-06-11 10:00:00'),
(1, 'GE0/0/2', 'Agg-SW-02', 3, 'GE0/0/1', '192.168.1.3', 'bridge', '2026-06-11 10:00:00'),
(1, 'XGE0/0/1', 'Router-01', 4, 'GE0/0/0', '192.168.1.254', 'router', '2026-06-11 10:00:00'),
(2, 'GE0/0/1', 'Core-SW-01', 1, 'GE0/0/1', '192.168.1.1', 'bridge,router', '2026-06-11 10:00:00'),
(2, 'GE0/0/24', 'Acc-SW-01', 5, 'GE0/0/1', '192.168.1.5', 'bridge', '2026-06-11 10:00:00');
