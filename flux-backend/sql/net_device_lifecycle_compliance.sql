SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 设备生命周期表
CREATE TABLE IF NOT EXISTS `net_device_lifecycle` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '生命周期ID',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `asset_code` VARCHAR(50) COMMENT '资产编号',
    `serial_number` VARCHAR(100) COMMENT '序列号',
    `lifecycle_stage` VARCHAR(20) NOT NULL COMMENT '生命周期阶段: planning, procurement, deployment, operation, maintenance, decommission',
    `purchase_date` DATE COMMENT '采购日期',
    `deployment_date` DATE COMMENT '部署日期',
    `warranty_end_date` DATE COMMENT '保修截止日期',
    `expected_eol_date` DATE COMMENT '预期报废日期',
    `actual_eol_date` DATE COMMENT '实际报废日期',
    `vendor` VARCHAR(100) COMMENT '供应商',
    `model` VARCHAR(100) COMMENT '型号',
    `cost` DECIMAL(12,2) COMMENT '采购成本',
    `current_value` DECIMAL(12,2) COMMENT '当前价值',
    `depreciation_rate` DECIMAL(5,2) COMMENT '折旧率(%)',
    `location_history` TEXT COMMENT '位置历史(JSON)',
    `owner_history` TEXT COMMENT '负责人历史(JSON)',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态',
    `description` TEXT COMMENT '描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_lifecycle_stage` (`lifecycle_stage`),
    INDEX `idx_asset_code` (`asset_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备生命周期表';

-- 生命周期事件表
CREATE TABLE IF NOT EXISTS `net_lifecycle_event` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '事件ID',
    `lifecycle_id` INT NOT NULL COMMENT '生命周期ID',
    `event_type` VARCHAR(30) NOT NULL COMMENT '事件类型: stage_change, location_change, owner_change, maintenance, upgrade, repair',
    `old_value` TEXT COMMENT '原值',
    `new_value` TEXT COMMENT '新值',
    `event_detail` TEXT COMMENT '事件详情',
    `operator` VARCHAR(64) COMMENT '操作人',
    `event_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '事件时间',
    INDEX `idx_lifecycle` (`lifecycle_id`),
    FOREIGN KEY (`lifecycle_id`) REFERENCES `net_device_lifecycle`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='生命周期事件表';

-- 配置合规策略表
CREATE TABLE IF NOT EXISTS `net_config_compliance_policy` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '策略ID',
    `name` VARCHAR(100) NOT NULL COMMENT '策略名称',
    `vendor` VARCHAR(50) COMMENT '厂商',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `config_section` VARCHAR(50) COMMENT '配置段: hostname, snmp, ntp, acl, interface, vlan, routing',
    `rule_name` VARCHAR(100) NOT NULL COMMENT '规则名称',
    `rule_type` VARCHAR(20) NOT NULL COMMENT '规则类型: must_exist, must_not_exist, must_match, must_not_match',
    `match_pattern` TEXT COMMENT '匹配模式',
    `expected_value` TEXT COMMENT '期望值',
    `severity` VARCHAR(20) DEFAULT 'medium' COMMENT '严重程度',
    `auto_fix` BOOLEAN DEFAULT FALSE COMMENT '是否自动修复',
    `fix_command` TEXT COMMENT '修复命令',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_vendor` (`vendor`),
    INDEX `idx_config_section` (`config_section`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置合规策略表';

-- 配置合规检查结果表
CREATE TABLE IF NOT EXISTS `net_config_compliance_result` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '结果ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `policy_id` INT COMMENT '策略ID',
    `policy_name` VARCHAR(100) COMMENT '策略名称',
    `check_result` VARCHAR(20) NOT NULL COMMENT '检查结果: compliant, non_compliant, error',
    `actual_value` TEXT COMMENT '实际值',
    `expected_value` TEXT COMMENT '期望值',
    `config_line` INT COMMENT '配置行号',
    `config_context` TEXT COMMENT '配置上下文',
    `auto_fixed` BOOLEAN DEFAULT FALSE COMMENT '是否已自动修复',
    `fix_result` TEXT COMMENT '修复结果',
    `check_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '检查时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_check_result` (`check_result`),
    INDEX `idx_check_time` (`check_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置合规检查结果表';

-- 设备监控配置表
CREATE TABLE IF NOT EXISTS `net_device_monitor_config` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '配置ID',
    `device_id` INT COMMENT '设备ID(NULL表示全局)',
    `monitor_type` VARCHAR(30) NOT NULL COMMENT '监控类型: cpu, memory, interface, temperature, power, fan',
    `check_interval` INT DEFAULT 300 COMMENT '检查间隔(秒)',
    `warning_threshold` DECIMAL(10,2) COMMENT '警告阈值',
    `critical_threshold` DECIMAL(10,2) COMMENT '严重阈值',
    `consecutive_count` INT DEFAULT 3 COMMENT '连续次数',
    `notify_enabled` BOOLEAN DEFAULT TRUE COMMENT '是否通知',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_monitor_type` (`monitor_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备监控配置表';

-- 设备监控数据表
CREATE TABLE IF NOT EXISTS `net_device_monitor_data` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '数据ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `monitor_type` VARCHAR(30) NOT NULL COMMENT '监控类型',
    `metric_name` VARCHAR(50) COMMENT '指标名称',
    `metric_value` DECIMAL(20,4) COMMENT '指标值',
    `metric_unit` VARCHAR(20) COMMENT '单位',
    `status` VARCHAR(20) COMMENT '状态: normal, warning, critical',
    `collect_time` DATETIME NOT NULL COMMENT '采集时间',
    INDEX `idx_device_type` (`device_id`, `monitor_type`),
    INDEX `idx_collect_time` (`collect_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备监控数据表';

-- 性能优化建议表
CREATE TABLE IF NOT EXISTS `net_performance_recommendation` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '建议ID',
    `device_id` INT COMMENT '设备ID',
    `category` VARCHAR(30) NOT NULL COMMENT '类别: cpu, memory, interface, routing, security, config',
    `priority` VARCHAR(10) DEFAULT 'medium' COMMENT '优先级',
    `title` VARCHAR(200) NOT NULL COMMENT '建议标题',
    `description` TEXT NOT NULL COMMENT '建议描述',
    `current_state` TEXT COMMENT '当前状态',
    `recommended_action` TEXT COMMENT '建议操作',
    `expected_improvement` TEXT COMMENT '预期改善',
    `risk_level` VARCHAR(20) DEFAULT 'low' COMMENT '风险等级',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, accepted, rejected, implemented',
    `implemented_time` DATETIME COMMENT '实施时间',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_category` (`category`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='性能优化建议表';

-- 厂商适配器表
CREATE TABLE IF NOT EXISTS `net_vendor_adapter` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '适配器ID',
    `vendor` VARCHAR(50) NOT NULL COMMENT '厂商',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `adapter_name` VARCHAR(100) NOT NULL COMMENT '适配器名称',
    `connection_type` VARCHAR(20) DEFAULT 'ssh' COMMENT '连接类型: ssh, telnet, snmp, api',
    `device_type_mapping` TEXT COMMENT '设备类型映射(JSON)',
    `command_mapping` TEXT COMMENT '命令映射(JSON)',
    `prompt_pattern` VARCHAR(200) COMMENT '提示符模式',
    `login_sequence` TEXT COMMENT '登录序列(JSON)',
    `enable_sequence` TEXT COMMENT 'Enable序列(JSON)',
    `config_mode_command` VARCHAR(50) COMMENT '进入配置模式命令',
    `save_command` VARCHAR(50) COMMENT '保存配置命令',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY `uk_vendor_type` (`vendor`, `device_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='厂商适配器表';

-- 网络变更窗口表
CREATE TABLE IF NOT EXISTS `net_change_window` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '窗口ID',
    `name` VARCHAR(100) NOT NULL COMMENT '窗口名称',
    `window_type` VARCHAR(20) NOT NULL COMMENT '窗口类型: regular, emergency, maintenance',
    `day_of_week` VARCHAR(20) COMMENT '星期几',
    `start_time` TIME NOT NULL COMMENT '开始时间',
    `end_time` TIME NOT NULL COMMENT '结束时间',
    `timezone` VARCHAR(50) DEFAULT 'Asia/Shanghai' COMMENT '时区',
    `max_changes` INT DEFAULT 10 COMMENT '最大变更数',
    `current_changes` INT DEFAULT 0 COMMENT '当前变更数',
    `approval_required` BOOLEAN DEFAULT TRUE COMMENT '是否需要审批',
    `approvers` TEXT COMMENT '审批人(JSON)',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `description` TEXT COMMENT '描述',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_window_type` (`window_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络变更窗口表';

-- 网络维护日历表
CREATE TABLE IF NOT EXISTS `net_maintenance_calendar` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '日历ID',
    `title` VARCHAR(200) NOT NULL COMMENT '标题',
    `maintenance_type` VARCHAR(30) NOT NULL COMMENT '维护类型: planned, emergency, routine',
    `description` TEXT COMMENT '描述',
    `affected_devices` TEXT COMMENT '受影响设备(JSON)',
    `affected_services` TEXT COMMENT '受影响服务(JSON)',
    `start_time` DATETIME NOT NULL COMMENT '开始时间',
    `end_time` DATETIME NOT NULL COMMENT '结束时间',
    `status` VARCHAR(20) DEFAULT 'scheduled' COMMENT '状态: scheduled, in_progress, completed, cancelled',
    `contact_person` VARCHAR(64) COMMENT '联系人',
    `contact_phone` VARCHAR(20) COMMENT '联系电话',
    `notify_users` TEXT COMMENT '通知用户(JSON)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_start_time` (`start_time`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络维护日历表';

-- 插入默认设备生命周期记录
INSERT INTO `net_device_lifecycle` (`device_id`, `device_name`, `asset_code`, `serial_number`, `lifecycle_stage`, `purchase_date`, `deployment_date`, `warranty_end_date`, `vendor`, `model`, `cost`, `current_value`, `depreciation_rate`) VALUES
(1, 'Core-Switch-01', 'NET-SW-001', 'SN20240001', 'operation', '2024-01-15', '2024-02-01', '2027-01-15', '华为', 'S6720-30C-EI', 25000.00, 18750.00, 25.00),
(2, 'Agg-Switch-01', 'NET-SW-002', 'SN20240002', 'operation', '2024-01-15', '2024-02-01', '2027-01-15', '华为', 'S5720-28P-LI', 8000.00, 6000.00, 25.00),
(3, 'Acc-Switch-01', 'NET-SW-003', 'SN20240003', 'operation', '2024-03-01', '2024-03-15', '2027-03-01', '华为', 'S5720-28P-LI', 8000.00, 6400.00, 20.00);

-- 插入默认配置合规策略
INSERT INTO `net_config_compliance_policy` (`name`, `vendor`, `config_section`, `rule_name`, `rule_type`, `match_pattern`, `severity`, `auto_fix`) VALUES
('主机名规范', 'Huawei', 'hostname', '主机名必须配置', 'must_match', '^sysname .+', 'medium', FALSE),
('SNMP Community安全', 'Huawei', 'snmp', '不能使用默认Community', 'must_not_match', 'snmp-agent community read public', 'high', FALSE),
('NTP配置', 'Huawei', 'ntp', '必须配置NTP服务器', 'must_exist', 'ntp-service', 'medium', FALSE),
('日志服务器配置', 'Huawei', 'logging', '必须配置日志服务器', 'must_exist', 'info-center loghost', 'medium', FALSE),
('Telnet禁用', 'Huawei', 'security', '必须禁用Telnet', 'must_not_exist', 'telnet server enable', 'high', FALSE),
('SSH启用', 'Huawei', 'security', '必须启用SSH', 'must_exist', 'stelnet server enable', 'high', FALSE),
('密码策略', 'Huawei', 'security', '必须配置密码策略', 'must_exist', 'password complexity', 'high', FALSE),
('SNMP Community安全', 'Cisco', 'snmp', '不能使用默认Community', 'must_not_match', 'snmp-server community public', 'high', FALSE),
('NTP配置', 'Cisco', 'ntp', '必须配置NTP服务器', 'must_exist', 'ntp server', 'medium', FALSE),
('日志服务器配置', 'Cisco', 'logging', '必须配置日志服务器', 'must_exist', 'logging host', 'medium', FALSE);

-- 插入默认设备监控配置
INSERT INTO `net_device_monitor_config` (`device_id`, `monitor_type`, `check_interval`, `warning_threshold`, `critical_threshold`, `consecutive_count`) VALUES
(NULL, 'cpu', 300, 70.00, 90.00, 3),
(NULL, 'memory', 300, 70.00, 90.00, 3),
(NULL, 'interface', 60, NULL, NULL, 1),
(NULL, 'temperature', 600, 50.00, 70.00, 3),
(NULL, 'power', 600, NULL, NULL, 1),
(NULL, 'fan', 600, NULL, NULL, 1);

-- 插入默认厂商适配器
INSERT INTO `net_vendor_adapter` (`vendor`, `device_type`, `adapter_name`, `connection_type`, `command_mapping`, `prompt_pattern`, `config_mode_command`, `save_command`) VALUES
('Huawei', 'switch', '华为交换机适配器', 'ssh', '{"show_version":"display version","show_interface":"display interface brief","show_mac":"display mac-address","show_arp":"display arp","show_vlan":"display vlan","show_running":"display current-configuration","show_cpu":"display cpu-usage","show_memory":"display memory","backup_config":"display current-configuration"}', '[<\\[].+[>#]', 'system-view', 'save'),
('Huawei', 'router', '华为路由器适配器', 'ssh', '{"show_version":"display version","show_interface":"display interface brief","show_route":"display ip routing-table","show_running":"display current-configuration"}', '[<\\[].+[>#]', 'system-view', 'save'),
('Cisco', 'switch', 'Cisco交换机适配器', 'ssh', '{"show_version":"show version","show_interface":"show ip interface brief","show_mac":"show mac address-table","show_arp":"show arp","show_vlan":"show vlan brief","show_running":"show running-config","show_cpu":"show processes cpu","show_memory":"show memory statistics"}', '[>#$]', 'enable\\nconfigure terminal', 'write memory'),
('Cisco', 'router', 'Cisco路由器适配器', 'ssh', '{"show_version":"show version","show_interface":"show ip interface brief","show_route":"show ip route","show_running":"show running-config"}', '[>#$]', 'enable\\nconfigure terminal', 'write memory'),
('H3C', 'switch', 'H3C交换机适配器', 'ssh', '{"show_version":"display version","show_interface":"display interface brief","show_mac":"display mac-address","show_arp":"display arp","show_vlan":"display vlan","show_running":"display current-configuration"}', '[<\\[].+[>#]', 'system-view', 'save'),
('Ruijie', 'switch', '锐捷交换机适配器', 'ssh', '{"show_version":"show version","show_interface":"show interface status","show_mac":"show mac address-table","show_running":"show running-config"}', '[>#$]', 'enable\\nconfigure terminal', 'write');

-- 插入默认变更窗口
INSERT INTO `net_change_window` (`name`, `window_type`, `day_of_week`, `start_time`, `end_time`, `max_changes`, `approval_required`, `description`) VALUES
('工作日维护窗口', 'regular', '1-5', '22:00:00', '06:00:00', 5, TRUE, '工作日晚间维护窗口'),
('周末维护窗口', 'maintenance', '6,0', '08:00:00', '18:00:00', 20, TRUE, '周末全天维护窗口'),
('紧急变更窗口', 'emergency', NULL, '00:00:00', '23:59:59', 3, FALSE, '紧急变更随时可用');

-- 插入默认维护日历
INSERT INTO `net_maintenance_calendar` (`title`, `maintenance_type`, `description`, `start_time`, `end_time`, `status`, `contact_person`) VALUES
('核心交换机固件升级', 'planned', '升级核心交换机固件到最新版本', '2026-06-15 22:00:00', '2026-06-16 02:00:00', 'scheduled', '网络管理员'),
('网络设备巡检', 'routine', '月度网络设备巡检', '2026-06-20 09:00:00', '2026-06-20 18:00:00', 'scheduled', '网络管理员');
