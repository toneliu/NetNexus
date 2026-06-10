SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 配置模板引擎表
CREATE TABLE IF NOT EXISTS `net_config_template_engine` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '引擎ID',
    `name` VARCHAR(100) NOT NULL COMMENT '引擎名称',
    `engine_type` VARCHAR(20) NOT NULL COMMENT '引擎类型: jinja2, mustache, custom',
    `description` TEXT COMMENT '描述',
    `template_syntax` TEXT COMMENT '模板语法定义(JSON)',
    `helper_functions` TEXT COMMENT '辅助函数(JSON)',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置模板引擎表';

-- 高级配置模板表
CREATE TABLE IF NOT EXISTS `net_advanced_config_template` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '模板ID',
    `name` VARCHAR(100) NOT NULL COMMENT '模板名称',
    `category` VARCHAR(30) NOT NULL COMMENT '分类: security, network, service, monitoring',
    `vendor` VARCHAR(50) COMMENT '厂商',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `template_content` LONGTEXT NOT NULL COMMENT '模板内容',
    `variables_schema` TEXT COMMENT '变量定义(JSON Schema)',
    `default_values` TEXT COMMENT '默认值(JSON)',
    `validation_rules` TEXT COMMENT '验证规则(JSON)',
    `description` TEXT COMMENT '描述',
    `version` INT DEFAULT 1 COMMENT '版本',
    `is_public` BOOLEAN DEFAULT TRUE COMMENT '是否公开',
    `use_count` INT DEFAULT 0 COMMENT '使用次数',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_category` (`category`),
    INDEX `idx_vendor` (`vendor`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='高级配置模板表';

-- 固件仓库表
CREATE TABLE IF NOT EXISTS `net_firmware_repository` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '固件ID',
    `name` VARCHAR(200) NOT NULL COMMENT '固件名称',
    `version` VARCHAR(50) NOT NULL COMMENT '固件版本',
    `vendor` VARCHAR(100) NOT NULL COMMENT '厂商',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `model_pattern` VARCHAR(200) COMMENT '适用型号(正则)',
    `file_path` VARCHAR(500) NOT NULL COMMENT '文件路径',
    `file_name` VARCHAR(200) NOT NULL COMMENT '文件名',
    `file_size` BIGINT NOT NULL COMMENT '文件大小(字节)',
    `file_hash` VARCHAR(64) NOT NULL COMMENT '文件哈希(SHA256)',
    `release_date` DATE COMMENT '发布日期',
    `end_of_support` DATE COMMENT '支持截止日期',
    `release_notes` TEXT COMMENT '发布说明',
    `changelog` TEXT COMMENT '变更日志',
    `known_issues` TEXT COMMENT '已知问题',
    `upgrade_path` TEXT COMMENT '升级路径(JSON)',
    `min_version` VARCHAR(50) COMMENT '最低升级版本',
    `is_recommended` BOOLEAN DEFAULT FALSE COMMENT '是否推荐',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否可用',
    `download_count` INT DEFAULT 0 COMMENT '下载次数',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_vendor` (`vendor`),
    INDEX `idx_version` (`version`),
    UNIQUE KEY `uk_vendor_version` (`vendor`, `version`, `device_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='固件仓库表';

-- 固件兼容性表
CREATE TABLE IF NOT EXISTS `net_firmware_compatibility` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    `firmware_id` INT NOT NULL COMMENT '固件ID',
    `device_model` VARCHAR(100) NOT NULL COMMENT '设备型号',
    `hardware_version` VARCHAR(50) COMMENT '硬件版本',
    `is_compatible` BOOLEAN DEFAULT TRUE COMMENT '是否兼容',
    `notes` TEXT COMMENT '备注',
    INDEX `idx_firmware` (`firmware_id`),
    FOREIGN KEY (`firmware_id`) REFERENCES `net_firmware_repository`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='固件兼容性表';

-- 网络性能仪表板配置表
CREATE TABLE IF NOT EXISTS `net_performance_dashboard` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '仪表板ID',
    `name` VARCHAR(100) NOT NULL COMMENT '仪表板名称',
    `dashboard_type` VARCHAR(20) NOT NULL COMMENT '类型: overview, device, link, service',
    `layout_config` TEXT COMMENT '布局配置(JSON)',
    `widgets` TEXT NOT NULL COMMENT '组件列表(JSON)',
    `refresh_interval` INT DEFAULT 60 COMMENT '刷新间隔(秒)',
    `time_range` VARCHAR(20) DEFAULT '1h' COMMENT '默认时间范围',
    `is_default` BOOLEAN DEFAULT FALSE COMMENT '是否默认',
    `is_public` BOOLEAN DEFAULT TRUE COMMENT '是否公开',
    `owner_id` INT COMMENT '所有者ID',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_dashboard_type` (`dashboard_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络性能仪表板配置表';

-- 性能指标定义表
CREATE TABLE IF NOT EXISTS `net_metric_definition` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '指标ID',
    `name` VARCHAR(100) NOT NULL COMMENT '指标名称',
    `metric_key` VARCHAR(50) NOT NULL UNIQUE COMMENT '指标键',
    `category` VARCHAR(30) NOT NULL COMMENT '类别: bandwidth, latency, availability, error, resource',
    `unit` VARCHAR(20) COMMENT '单位',
    `data_type` VARCHAR(20) DEFAULT 'gauge' COMMENT '数据类型: gauge, counter, histogram',
    `collection_method` VARCHAR(20) COMMENT '采集方法: snmp, api, script',
    `oid` VARCHAR(200) COMMENT 'SNMP OID',
    `description` TEXT COMMENT '描述',
    `threshold_warning` DECIMAL(20,4) COMMENT '警告阈值',
    `threshold_critical` DECIMAL(20,4) COMMENT '严重阈值',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_category` (`category`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='性能指标定义表';

-- 增量备份记录表
CREATE TABLE IF NOT EXISTS `net_incremental_backup` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '备份ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `base_backup_id` INT COMMENT '基础备份ID',
    `backup_type` VARCHAR(20) NOT NULL COMMENT '备份类型: full, incremental, differential',
    `config_content` LONGTEXT COMMENT '配置内容',
    `config_diff` TEXT COMMENT '配置差异',
    `config_hash` VARCHAR(64) COMMENT '配置哈希',
    `file_path` VARCHAR(500) COMMENT '文件路径',
    `file_size` BIGINT COMMENT '文件大小',
    `compressed_size` BIGINT COMMENT '压缩后大小',
    `compression_ratio` DECIMAL(5,2) COMMENT '压缩率',
    `status` VARCHAR(20) DEFAULT 'success' COMMENT '状态',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_base_backup` (`base_backup_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='增量备份记录表';

-- 网络审计日志表
CREATE TABLE IF NOT EXISTS `net_audit_log` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    `timestamp` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '时间戳',
    `user_id` INT COMMENT '用户ID',
    `user_name` VARCHAR(64) COMMENT '用户名',
    `user_ip` VARCHAR(50) COMMENT '用户IP',
    `user_agent` VARCHAR(500) COMMENT 'User-Agent',
    `action` VARCHAR(30) NOT NULL COMMENT '操作: create, read, update, delete, execute, login, logout',
    `resource_type` VARCHAR(50) NOT NULL COMMENT '资源类型',
    `resource_id` VARCHAR(50) COMMENT '资源ID',
    `resource_name` VARCHAR(200) COMMENT '资源名称',
    `request_method` VARCHAR(10) COMMENT '请求方法',
    `request_path` VARCHAR(500) COMMENT '请求路径',
    `request_body` TEXT COMMENT '请求体',
    `response_code` INT COMMENT '响应码',
    `response_time` INT COMMENT '响应时间(ms)',
    `old_value` TEXT COMMENT '原值',
    `new_value` TEXT COMMENT '新值',
    `status` VARCHAR(20) DEFAULT 'success' COMMENT '状态: success, failed',
    `error_msg` TEXT COMMENT '错误信息',
    `session_id` VARCHAR(100) COMMENT '会话ID',
    `trace_id` VARCHAR(50) COMMENT '追踪ID',
    INDEX `idx_timestamp` (`timestamp`),
    INDEX `idx_user` (`user_id`),
    INDEX `idx_action` (`action`),
    INDEX `idx_resource` (`resource_type`, `resource_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络审计日志表';

-- 网络变更审计表
CREATE TABLE IF NOT EXISTS `net_change_audit` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '审计ID',
    `change_id` INT COMMENT '变更ID',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `change_type` VARCHAR(30) NOT NULL COMMENT '变更类型: config, firmware, acl, vlan, routing',
    `change_action` VARCHAR(20) NOT NULL COMMENT '变更动作: add, modify, delete',
    `before_value` TEXT COMMENT '变更前值',
    `after_value` TEXT COMMENT '变更后值',
    `config_section` VARCHAR(50) COMMENT '配置段',
    `change_reason` TEXT COMMENT '变更原因',
    `approved_by` VARCHAR(64) COMMENT '审批人',
    `implemented_by` VARCHAR(64) COMMENT '实施人',
    `rollback_available` BOOLEAN DEFAULT TRUE COMMENT '是否可回滚',
    `rollback_config` TEXT COMMENT '回滚配置',
    `change_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '变更时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_change_type` (`change_type`),
    INDEX `idx_change_time` (`change_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络变更审计表';

-- 设备配置基线表
CREATE TABLE IF NOT EXISTS `net_device_config_baseline` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '基线ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `baseline_name` VARCHAR(100) NOT NULL COMMENT '基线名称',
    `config_content` LONGTEXT NOT NULL COMMENT '配置内容',
    `config_hash` VARCHAR(64) COMMENT '配置哈希',
    `description` TEXT COMMENT '描述',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_device` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备配置基线表';

-- 配置漂移检测表
CREATE TABLE IF NOT EXISTS `net_config_drift` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '检测ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `baseline_id` INT COMMENT '基线ID',
    `current_hash` VARCHAR(64) COMMENT '当前配置哈希',
    `baseline_hash` VARCHAR(64) COMMENT '基线配置哈希',
    `drift_detected` BOOLEAN DEFAULT FALSE COMMENT '是否漂移',
    `drift_lines` INT DEFAULT 0 COMMENT '漂移行数',
    `drift_details` TEXT COMMENT '漂移详情(JSON)',
    `check_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '检测时间',
    `resolved` BOOLEAN DEFAULT FALSE COMMENT '是否已解决',
    `resolved_time` DATETIME COMMENT '解决时间',
    `resolved_by` VARCHAR(64) COMMENT '解决人',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_drift_detected` (`drift_detected`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置漂移检测表';

-- 插入默认模板引擎
INSERT INTO `net_config_template_engine` (`name`, `engine_type`, `description`) VALUES
('Jinja2引擎', 'jinja2', 'Jinja2模板引擎，支持条件、循环、过滤器'),
('Mustache引擎', 'mustache', 'Mustache模板引擎，简单无逻辑模板'),
('自定义引擎', 'custom', '自定义模板引擎');

-- 插入默认高级配置模板
INSERT INTO `net_advanced_config_template` (`name`, `category`, `vendor`, `device_type`, `template_content`, `variables_schema`, `default_values`, `description`) VALUES
('华为交换机安全加固', 'security', 'Huawei', 'switch', '# 安全加固配置\n# 禁用不必要的服务\nundo telnet server enable\nundo ftp server enable\n\n# 启用SSH\nstelnet server enable\nssh server port 22\nssh authentication-type default password\n\n# 配置密码策略\naaa\n local-user {{ username }} password irreversible-cipher {{ password }}\n local-user {{ username }} privilege level {{ privilege_level }}\n local-user {{ username }} service-type ssh\n\n# 配置SNMP安全\nsnmp-agent community read {{ snmp_community }}\nsnmp-agent sys-info version v2c\n\n# 配置日志\ninfo-center loghost {{ syslog_server }} port 514\ninfo-center source default channel loghost log level warnings\n\n# 配置NTP\nntp-service unicast-server {{ ntp_server }}\n\n# 配置Banner\nheader shell information "Unauthorized access is prohibited!"\n\n# 保存配置\nsave', '{"username":{"type":"string","required":true},"password":{"type":"string","required":true},"privilege_level":{"type":"number","default":15},"snmp_community":{"type":"string","required":true},"syslog_server":{"type":"string","required":true},"ntp_server":{"type":"string","required":true}}', '{"privilege_level":15}', '华为交换机安全加固配置模板'),
('VLAN批量配置', 'network', NULL, 'switch', '# VLAN配置\n{% for vlan in vlans %}\nvlan {{ vlan.id }}\n name {{ vlan.name }}\n {% if vlan.description %}description {{ vlan.description }}{% endif %}\n{% endfor %}', '{"vlans":{"type":"array","items":{"id":"number","name":"string","description":"string"}}}', NULL, '批量配置VLAN'),
('接口批量配置', 'network', NULL, 'switch', '# 接口配置\n{% for iface in interfaces %}\ninterface {{ iface.name }}\n description {{ iface.description }}\n {% if iface.mode == "access" %}switchport mode access\n switchport access vlan {{ iface.vlan }}{% endif %}\n {% if iface.mode == "trunk" %}switchport mode trunk\n switchport trunk allowed vlan {{ iface.allowed_vlans }}{% endif %}\n no shutdown\n{% endfor %}', '{"interfaces":{"type":"array","items":{"name":"string","description":"string","mode":"string","vlan":"number","allowed_vlans":"string"}}}', NULL, '批量配置接口');

-- 插入默认性能指标
INSERT INTO `net_metric_definition` (`name`, `metric_key`, `category`, `unit`, `data_type`, `collection_method`, `oid`, `description`, `threshold_warning`, `threshold_critical`) VALUES
('CPU使用率', 'cpu_usage', 'resource', '%', 'gauge', 'snmp', '1.3.6.1.4.1.2021.11.9.0', '设备CPU使用率', 70.00, 90.00),
('内存使用率', 'memory_usage', 'resource', '%', 'gauge', 'snmp', '1.3.6.1.4.1.2021.4.11.0', '设备内存使用率', 70.00, 90.00),
('接口入流量', 'if_in_octets', 'bandwidth', 'bytes', 'counter', 'snmp', '1.3.6.1.2.1.2.2.1.10', '接口入方向字节数', NULL, NULL),
('接口出流量', 'if_out_octets', 'bandwidth', 'bytes', 'counter', 'snmp', '1.3.6.1.2.1.2.2.1.16', '接口出方向字节数', NULL, NULL),
('接口入错误', 'if_in_errors', 'error', 'packets', 'counter', 'snmp', '1.3.6.1.2.1.2.2.1.14', '接口入方向错误包数', 100.00, 1000.00),
('接口出错误', 'if_out_errors', 'error', 'packets', 'counter', 'snmp', '1.3.6.1.2.1.2.2.1.20', '接口出方向错误包数', 100.00, 1000.00),
('系统运行时间', 'sys_uptime', 'resource', 'seconds', 'gauge', 'snmp', '1.3.6.1.2.1.1.3.0', '系统运行时间', NULL, NULL),
('温度', 'temperature', 'resource', 'celsius', 'gauge', 'snmp', NULL, '设备温度', 50.00, 70.00),
('延迟', 'latency', 'latency', 'ms', 'gauge', 'ping', NULL, '网络延迟', 100.00, 500.00),
('丢包率', 'packet_loss', 'latency', '%', 'gauge', 'ping', NULL, '丢包率', 1.00, 5.00);

-- 插入默认仪表板
INSERT INTO `net_performance_dashboard` (`name`, `dashboard_type`, `widgets`, `refresh_interval`, `is_default`, `is_public`) VALUES
('网络概览', 'overview', '[{"type":"metric","title":"设备总数","metric":"device_count","col":3},{"type":"metric","title":"在线设备","metric":"device_online","col":3},{"type":"metric","title":"告警数","metric":"alert_count","col":3},{"type":"metric","title":"带宽使用率","metric":"bandwidth_usage","col":3},{"type":"chart","title":"流量趋势","chartType":"line","metric":"bandwidth_trend","col":12},{"type":"chart","title":"设备状态","chartType":"pie","metric":"device_status","col":6},{"type":"table","title":"最近告警","dataSource":"recent_alerts","col":6}]', 60, TRUE, TRUE),
('设备详情', 'device', '[{"type":"metric","title":"CPU","metric":"cpu_usage","col":4},{"type":"metric","title":"内存","metric":"memory_usage","col":4},{"type":"metric","title":"温度","metric":"temperature","col":4},{"type":"chart","title":"CPU趋势","chartType":"line","metric":"cpu_trend","col":12},{"type":"chart","title":"内存趋势","chartType":"line","metric":"memory_trend","col":12},{"type":"table","title":"接口状态","dataSource":"interfaces","col":12}]', 30, FALSE, TRUE),
('链路监控', 'link', '[{"type":"metric","title":"入流量","metric":"in_speed","col":6},{"type":"metric","title":"出流量","metric":"out_speed","col":6},{"type":"chart","title":"流量趋势","chartType":"line","metric":"traffic_trend","col":12},{"type":"chart","title":"带宽使用率","chartType":"gauge","metric":"bandwidth_usage","col":6},{"type":"chart","title":"错误包","chartType":"bar","metric":"error_count","col":6}]', 30, FALSE, TRUE);

-- 插入默认设备配置基线内容
INSERT INTO `net_device_config_baseline` (`device_id`, `baseline_name`, `config_content`, `description`) VALUES
(1, 'Core-SW-01 基线配置', 'sysname Core-SW-01\n\nvlan 10\n name Management\n\nvlan 20\n name Server\n\nvlan 30\n name Office\n\ninterface Vlanif10\n ip address 192.168.1.1 255.255.255.0\n\nsnmp-agent community read public\nntp-service unicast-server 192.168.1.100\ninfo-center loghost 192.168.1.200', '核心交换机基线配置');
