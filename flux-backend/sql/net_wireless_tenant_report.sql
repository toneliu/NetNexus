SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 无线AP管理表
CREATE TABLE IF NOT EXISTS `net_wireless_ap` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'AP ID',
    `name` VARCHAR(100) NOT NULL COMMENT 'AP名称',
    `mac_address` VARCHAR(50) NOT NULL COMMENT 'MAC地址',
    `ip_address` VARCHAR(50) COMMENT 'IP地址',
    `model` VARCHAR(100) COMMENT '型号',
    `serial_number` VARCHAR(100) COMMENT '序列号',
    `firmware_version` VARCHAR(50) COMMENT '固件版本',
    `location` VARCHAR(200) COMMENT '安装位置',
    `ap_group` VARCHAR(50) COMMENT 'AP分组',
    `controller_id` INT COMMENT '控制器ID',
    `status` VARCHAR(20) DEFAULT 'online' COMMENT '状态: online, offline, standby',
    `channel` INT COMMENT '信道',
    `band` VARCHAR(10) COMMENT '频段: 2.4G, 5G',
    `power_level` INT COMMENT '功率等级',
    `client_count` INT DEFAULT 0 COMMENT '关联客户端数',
    `cpu_usage` DECIMAL(5,2) COMMENT 'CPU使用率',
    `memory_usage` DECIMAL(5,2) COMMENT '内存使用率',
    `uptime` INT COMMENT '运行时间(秒)',
    `last_seen` DATETIME COMMENT '最后在线时间',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY `uk_mac` (`mac_address`),
    INDEX `idx_status` (`status`),
    INDEX `idx_ap_group` (`ap_group`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='无线AP管理表';

-- 无线SSID配置表
CREATE TABLE IF NOT EXISTS `net_wireless_ssid` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'SSID ID',
    `name` VARCHAR(100) NOT NULL COMMENT 'SSID名称',
    `ssid` VARCHAR(50) NOT NULL COMMENT 'SSID',
    `security_type` VARCHAR(20) DEFAULT 'wpa2' COMMENT '安全类型: open, wep, wpa, wpa2, wpa3',
    `encryption` VARCHAR(20) DEFAULT 'aes' COMMENT '加密方式',
    `password` VARCHAR(200) COMMENT '密码',
    `vlan_id` INT COMMENT '关联VLAN',
    `band` VARCHAR(10) DEFAULT 'both' COMMENT '频段: 2.4G, 5G, both',
    `max_clients` INT DEFAULT 50 COMMENT '最大客户端数',
    `is_hidden` BOOLEAN DEFAULT FALSE COMMENT '是否隐藏',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `description` TEXT COMMENT '描述',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='无线SSID配置表';

-- 无线客户端表
CREATE TABLE IF NOT EXISTS `net_wireless_client` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '客户端ID',
    `mac_address` VARCHAR(50) NOT NULL COMMENT 'MAC地址',
    `ip_address` VARCHAR(50) COMMENT 'IP地址',
    `hostname` VARCHAR(100) COMMENT '主机名',
    `ssid` VARCHAR(50) COMMENT '关联SSID',
    `ap_id` INT COMMENT '关联AP ID',
    `ap_name` VARCHAR(100) COMMENT 'AP名称',
    `signal_strength` INT COMMENT '信号强度(dBm)',
    `noise_level` INT COMMENT '噪声水平(dBm)',
    `snr` INT COMMENT '信噪比(dB)',
    `channel` INT COMMENT '信道',
    `band` VARCHAR(10) COMMENT '频段',
    `phy_rate` VARCHAR(20) COMMENT '物理速率',
    `rx_bytes` BIGINT DEFAULT 0 COMMENT '接收字节数',
    `tx_bytes` BIGINT DEFAULT 0 COMMENT '发送字节数',
    `rx_packets` BIGINT DEFAULT 0 COMMENT '接收包数',
    `tx_packets` BIGINT DEFAULT 0 COMMENT '发送包数',
    `status` VARCHAR(20) DEFAULT 'connected' COMMENT '状态: connected, disconnected',
    `connect_time` DATETIME COMMENT '连接时间',
    `last_activity` DATETIME COMMENT '最后活动时间',
    `os_type` VARCHAR(50) COMMENT '操作系统类型',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY `uk_mac` (`mac_address`),
    INDEX `idx_ap` (`ap_id`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='无线客户端表';

-- 无线信号历史表
CREATE TABLE IF NOT EXISTS `net_wireless_signal_history` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `client_mac` VARCHAR(50) NOT NULL COMMENT '客户端MAC',
    `ap_id` INT COMMENT 'AP ID',
    `signal_strength` INT COMMENT '信号强度(dBm)',
    `noise_level` INT COMMENT '噪声水平(dBm)',
    `snr` INT COMMENT '信噪比(dB)',
    `phy_rate` VARCHAR(20) COMMENT '物理速率',
    `collect_time` DATETIME NOT NULL COMMENT '采集时间',
    INDEX `idx_client` (`client_mac`),
    INDEX `idx_ap` (`ap_id`),
    INDEX `idx_collect_time` (`collect_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='无线信号历史表';

-- 租户管理表
CREATE TABLE IF NOT EXISTS `net_tenant` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '租户ID',
    `name` VARCHAR(100) NOT NULL COMMENT '租户名称',
    `code` VARCHAR(50) NOT NULL UNIQUE COMMENT '租户编码',
    `contact_person` VARCHAR(64) COMMENT '联系人',
    `contact_phone` VARCHAR(20) COMMENT '联系电话',
    `contact_email` VARCHAR(100) COMMENT '联系邮箱',
    `address` VARCHAR(200) COMMENT '地址',
    `max_devices` INT DEFAULT 100 COMMENT '最大设备数',
    `max_users` INT DEFAULT 10 COMMENT '最大用户数',
    `vlan_range` VARCHAR(100) COMMENT 'VLAN范围',
    `ip_range` VARCHAR(200) COMMENT 'IP范围',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, suspended, inactive',
    `expire_date` DATE COMMENT '到期日期',
    `description` TEXT COMMENT '描述',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_code` (`code`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='租户管理表';

-- 租户资源关联表
CREATE TABLE IF NOT EXISTS `net_tenant_resource` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    `tenant_id` INT NOT NULL COMMENT '租户ID',
    `resource_type` VARCHAR(20) NOT NULL COMMENT '资源类型: device, vlan, subnet, user',
    `resource_id` INT NOT NULL COMMENT '资源ID',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    UNIQUE KEY `uk_tenant_resource` (`tenant_id`, `resource_type`, `resource_id`),
    INDEX `idx_tenant` (`tenant_id`),
    FOREIGN KEY (`tenant_id`) REFERENCES `net_tenant`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='租户资源关联表';

-- 自定义报表模板表
CREATE TABLE IF NOT EXISTS `net_report_template` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '模板ID',
    `name` VARCHAR(100) NOT NULL COMMENT '报表名称',
    `report_type` VARCHAR(30) NOT NULL COMMENT '报表类型: device_status, traffic, alert, security, performance',
    `data_source` VARCHAR(50) NOT NULL COMMENT '数据源',
    `columns` TEXT COMMENT '列定义(JSON)',
    `filters` TEXT COMMENT '筛选条件(JSON)',
    `group_by` VARCHAR(100) COMMENT '分组字段',
    `sort_by` VARCHAR(100) COMMENT '排序字段',
    `chart_type` VARCHAR(20) COMMENT '图表类型: table, line, bar, pie',
    `is_scheduled` BOOLEAN DEFAULT FALSE COMMENT '是否定时生成',
    `schedule_cron` VARCHAR(50) COMMENT '定时表达式',
    `notify_emails` TEXT COMMENT '通知邮箱(JSON)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='自定义报表模板表';

-- 报表生成记录表
CREATE TABLE IF NOT EXISTS `net_report_record` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `template_id` INT COMMENT '模板ID',
    `report_name` VARCHAR(100) COMMENT '报表名称',
    `report_type` VARCHAR(30) COMMENT '报表类型',
    `file_path` VARCHAR(500) COMMENT '文件路径',
    `file_size` BIGINT COMMENT '文件大小',
    `file_format` VARCHAR(10) DEFAULT 'pdf' COMMENT '文件格式: pdf, excel, html',
    `status` VARCHAR(20) DEFAULT 'generating' COMMENT '状态: generating, completed, failed',
    `generate_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '生成时间',
    `expire_time` DATETIME COMMENT '过期时间',
    `download_count` INT DEFAULT 0 COMMENT '下载次数',
    `create_by` VARCHAR(64) COMMENT '创建者',
    INDEX `idx_template` (`template_id`),
    INDEX `idx_generate_time` (`generate_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='报表生成记录表';

-- 零配置模板表
CREATE TABLE IF NOT EXISTS `net_ztp_template` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '模板ID',
    `name` VARCHAR(100) NOT NULL COMMENT '模板名称',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `vendor` VARCHAR(50) COMMENT '厂商',
    `model` VARCHAR(100) COMMENT '型号',
    `match_rules` TEXT COMMENT '匹配规则(JSON)',
    `config_template` TEXT COMMENT '配置模板',
    `priority` INT DEFAULT 0 COMMENT '优先级',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_priority` (`priority`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='零配置模板表';

-- 零配置记录表
CREATE TABLE IF NOT EXISTS `net_ztp_record` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `device_mac` VARCHAR(50) COMMENT '设备MAC',
    `device_ip` VARCHAR(50) COMMENT '设备IP',
    `device_model` VARCHAR(100) COMMENT '设备型号',
    `template_id` INT COMMENT '使用的模板ID',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, configuring, success, failed',
    `config_content` TEXT COMMENT '下发的配置',
    `error_msg` TEXT COMMENT '错误信息',
    `discover_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '发现时间',
    `complete_time` DATETIME COMMENT '完成时间',
    INDEX `idx_device_mac` (`device_mac`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='零配置记录表';

-- 网络仿真场景表
CREATE TABLE IF NOT EXISTS `net_simulation_scene` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '场景ID',
    `name` VARCHAR(100) NOT NULL COMMENT '场景名称',
    `description` TEXT COMMENT '描述',
    `topology_data` LONGTEXT COMMENT '拓扑数据(JSON)',
    `device_configs` TEXT COMMENT '设备配置(JSON)',
    `test_cases` TEXT COMMENT '测试用例(JSON)',
    `status` VARCHAR(20) DEFAULT 'draft' COMMENT '状态: draft, ready, running, completed',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络仿真场景表';

-- 仿真执行记录表
CREATE TABLE IF NOT EXISTS `net_simulation_run` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '执行ID',
    `scene_id` INT NOT NULL COMMENT '场景ID',
    `status` VARCHAR(20) DEFAULT 'running' COMMENT '状态: running, completed, failed',
    `start_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `result_data` TEXT COMMENT '执行结果(JSON)',
    `error_msg` TEXT COMMENT '错误信息',
    `execute_by` VARCHAR(64) COMMENT '执行人',
    INDEX `idx_scene` (`scene_id`),
    FOREIGN KEY (`scene_id`) REFERENCES `net_simulation_scene`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='仿真执行记录表';

-- 插入默认无线SSID
INSERT INTO `net_wireless_ssid` (`name`, `ssid`, `security_type`, `encryption`, `vlan_id`, `band`, `max_clients`, `is_hidden`, `is_active`) VALUES
('办公网络', 'Office-WiFi', 'wpa2', 'aes', 30, 'both', 100, FALSE, TRUE),
('访客网络', 'Guest-WiFi', 'wpa2', 'aes', 40, 'both', 50, FALSE, TRUE),
('测试网络', 'Test-WiFi', 'wpa2', 'aes', 100, '5G', 20, TRUE, TRUE);

-- 插入默认租户
INSERT INTO `net_tenant` (`name`, `code`, `contact_person`, `max_devices`, `max_users`, `vlan_range`, `status`) VALUES
('默认租户', 'default', '管理员', 1000, 100, '1-4094', 'active'),
('测试租户', 'test', '测试员', 50, 10, '100-199', 'active');

-- 插入默认报表模板
INSERT INTO `net_report_template` (`name`, `report_type`, `data_source`, `columns`, `chart_type`, `create_by`) VALUES
('设备状态报表', 'device_status', 'net_device', '["name","ip_address","device_type","is_active","last_seen"]', 'table', 'admin'),
('流量分析报表', 'traffic', 'net_port_traffic', '["device_id","interface_name","in_speed","out_speed","bandwidth_usage"]', 'line', 'admin'),
('告警统计报表', 'alert', 'net_alert', '["alert_type","alert_level","device_name","title","create_time"]', 'bar', 'admin'),
('安全扫描报表', 'security', 'net_vulnerability', '["device_name","vuln_name","severity","status","found_time"]', 'table', 'admin'),
('性能监控报表', 'performance', 'net_performance_data', '["device_id","metric_type","metric_value","collect_time"]', 'line', 'admin');

-- 插入默认零配置模板
INSERT INTO `net_ztp_template` (`name`, `device_type`, `vendor`, `match_rules`, `config_template`, `priority`) VALUES
('接入交换机模板', 'switch', 'Huawei', '{"model_pattern":"S5720"}', 'sysname {{hostname}}\nvlan 10\n name Management\ninterface Vlanif10\n ip address {{ip_address}} 255.255.255.0\nsnmp-agent community read public', 10),
('汇聚交换机模板', 'switch', 'Huawei', '{"model_pattern":"S6720"}', 'sysname {{hostname}}\nvlan batch 10 20 30\ninterface Vlanif10\n ip address {{ip_address}} 255.255.255.0\nsnmp-agent community read public', 20),
('路由器模板', 'router', 'Huawei', '{"model_pattern":"AR.*"}', 'sysname {{hostname}}\ninterface GigabitEthernet0/0/0\n ip address {{ip_address}} 255.255.255.0\nsnmp-agent community read public', 30);

-- 插入默认仿真场景
INSERT INTO `net_simulation_scene` (`name`, `description`, `topology_data`, `status`) VALUES
('小型办公室网络', '模拟小型办公室网络环境', '{"nodes":[{"id":"1","type":"router","name":"Router"},{"id":"2","type":"switch","name":"Switch"},{"id":"3","type":"ap","name":"AP"}],"edges":[{"source":"1","target":"2"},{"source":"2","target":"3"}]}', 'ready'),
('数据中心网络', '模拟数据中心网络架构', '{"nodes":[{"id":"1","type":"switch","name":"Core-SW"},{"id":"2","type":"switch","name":"Agg-SW-1"},{"id":"3","type":"switch","name":"Agg-SW-2"},{"id":"4","type":"switch","name":"Acc-SW-1"},{"id":"5","type":"switch","name":"Acc-SW-2"}],"edges":[{"source":"1","target":"2"},{"source":"1","target":"3"},{"source":"2","target":"4"},{"source":"3","target":"5"}]}', 'ready');
