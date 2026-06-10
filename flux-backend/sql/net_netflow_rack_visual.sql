SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- NetFlow采集配置表
CREATE TABLE IF NOT EXISTS `net_flow_collector` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '采集器ID',
    `name` VARCHAR(100) NOT NULL COMMENT '采集器名称',
    `collector_type` VARCHAR(20) NOT NULL COMMENT '类型: netflow, sflow, ipfix',
    `listen_port` INT NOT NULL COMMENT '监听端口',
    `protocol` VARCHAR(10) DEFAULT 'udp' COMMENT '协议',
    `device_id` INT COMMENT '关联设备ID',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `last_receive_time` DATETIME COMMENT '最后接收时间',
    `packet_count` BIGINT DEFAULT 0 COMMENT '接收包数',
    `flow_count` BIGINT DEFAULT 0 COMMENT '流记录数',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_collector_type` (`collector_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='NetFlow采集配置表';

-- NetFlow流记录表
CREATE TABLE IF NOT EXISTS `net_flow_record` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `collector_id` INT COMMENT '采集器ID',
    `src_ip` VARCHAR(50) NOT NULL COMMENT '源IP',
    `dst_ip` VARCHAR(50) NOT NULL COMMENT '目的IP',
    `src_port` INT COMMENT '源端口',
    `dst_port` INT COMMENT '目的端口',
    `protocol` VARCHAR(10) COMMENT '协议',
    `bytes` BIGINT DEFAULT 0 COMMENT '字节数',
    `packets` BIGINT DEFAULT 0 COMMENT '包数',
    `first_seen` DATETIME COMMENT '首次出现',
    `last_seen` DATETIME COMMENT '最后出现',
    `duration` INT COMMENT '持续时间(秒)',
    `tcp_flags` INT COMMENT 'TCP标志',
    `tos` INT COMMENT '服务类型',
    `src_as` INT COMMENT '源AS',
    `dst_as` INT COMMENT '目的AS',
    `next_hop` VARCHAR(50) COMMENT '下一跳',
    `input_interface` INT COMMENT '入接口',
    `output_interface` INT COMMENT '出接口',
    `device_id` INT COMMENT '设备ID',
    `collect_time` DATETIME NOT NULL COMMENT '采集时间',
    INDEX `idx_collect_time` (`collect_time`),
    INDEX `idx_src_ip` (`src_ip`),
    INDEX `idx_dst_ip` (`dst_ip`),
    INDEX `idx_device` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='NetFlow流记录表';

-- NetFlow统计汇总表
CREATE TABLE IF NOT EXISTS `net_flow_summary` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '汇总ID',
    `device_id` INT COMMENT '设备ID',
    `interface_name` VARCHAR(100) COMMENT '接口名称',
    `summary_type` VARCHAR(20) NOT NULL COMMENT '汇总类型: hourly, daily',
    `summary_time` DATETIME NOT NULL COMMENT '汇总时间',
    `total_bytes_in` BIGINT DEFAULT 0 COMMENT '总入字节数',
    `total_bytes_out` BIGINT DEFAULT 0 COMMENT '总出字节数',
    `total_packets_in` BIGINT DEFAULT 0 COMMENT '总入包数',
    `total_packets_out` BIGINT DEFAULT 0 COMMENT '总出包数',
    `total_flows` INT DEFAULT 0 COMMENT '总流记录数',
    `top_talkers` TEXT COMMENT 'Top N对话(JSON)',
    `top_applications` TEXT COMMENT 'Top N应用(JSON)',
    `top_protocols` TEXT COMMENT 'Top N协议(JSON)',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device_time` (`device_id`, `summary_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='NetFlow统计汇总表';

-- 设备环境监控表
CREATE TABLE IF NOT EXISTS `net_device_environment` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `sensor_type` VARCHAR(20) NOT NULL COMMENT '传感器类型: temperature, humidity, power, fan, voltage',
    `sensor_name` VARCHAR(100) COMMENT '传感器名称',
    `sensor_index` INT COMMENT '传感器索引',
    `current_value` DECIMAL(10,2) COMMENT '当前值',
    `unit` VARCHAR(10) COMMENT '单位',
    `threshold_warning` DECIMAL(10,2) COMMENT '警告阈值',
    `threshold_critical` DECIMAL(10,2) COMMENT '严重阈值',
    `status` VARCHAR(20) DEFAULT 'normal' COMMENT '状态: normal, warning, critical',
    `collect_time` DATETIME NOT NULL COMMENT '采集时间',
    INDEX `idx_device_type` (`device_id`, `sensor_type`),
    INDEX `idx_collect_time` (`collect_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备环境监控表';

-- 机柜U位可视化表
CREATE TABLE IF NOT EXISTS `net_rack_unit` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'U位ID',
    `cabinet_id` INT NOT NULL COMMENT '机柜ID',
    `unit_number` INT NOT NULL COMMENT 'U位编号(从下往上1-42)',
    `device_ledger_id` INT COMMENT '设备台账ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `height_units` INT DEFAULT 1 COMMENT '占用U数',
    `power_consumption` DECIMAL(10,2) COMMENT '功耗(W)',
    `front_panel_color` VARCHAR(20) DEFAULT '#409eff' COMMENT '前面板颜色',
    `status` VARCHAR(20) DEFAULT 'occupied' COMMENT '状态: occupied, empty, reserved',
    `label` VARCHAR(100) COMMENT '标签',
    `notes` TEXT COMMENT '备注',
    INDEX `idx_cabinet` (`cabinet_id`),
    INDEX `idx_unit_number` (`unit_number`),
    UNIQUE KEY `uk_cabinet_unit` (`cabinet_id`, `unit_number`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机柜U位可视化表';

-- 网络服务依赖表
CREATE TABLE IF NOT EXISTS `net_service_dependency` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '依赖ID',
    `service_name` VARCHAR(100) NOT NULL COMMENT '服务名称',
    `service_type` VARCHAR(30) COMMENT '服务类型',
    `depends_on_service` VARCHAR(100) NOT NULL COMMENT '依赖服务',
    `depends_on_type` VARCHAR(30) COMMENT '依赖类型',
    `dependency_type` VARCHAR(20) DEFAULT 'required' COMMENT '依赖类型: required, optional',
    `description` TEXT COMMENT '描述',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_service` (`service_name`),
    INDEX `idx_depends_on` (`depends_on_service`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络服务依赖表';

-- 配置回滚增强表
CREATE TABLE IF NOT EXISTS `net_config_rollback_enhanced` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '回滚ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `rollback_type` VARCHAR(20) NOT NULL COMMENT '回滚类型: version, snapshot, manual',
    `from_version` INT COMMENT '回滚前版本',
    `to_version` INT COMMENT '回滚到版本',
    `from_snapshot_id` INT COMMENT '回滚前快照ID',
    `to_snapshot_id` INT COMMENT '回滚到快照ID',
    `config_before` LONGTEXT COMMENT '回滚前配置',
    `config_after` LONGTEXT COMMENT '回滚后配置',
    `diff_content` TEXT COMMENT '差异内容',
    `rollback_reason` TEXT COMMENT '回滚原因',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, success, failed, cancelled',
    `error_msg` TEXT COMMENT '错误信息',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `execute_time` DATETIME COMMENT '执行时间',
    `execute_by` VARCHAR(64) COMMENT '执行人',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置回滚增强表';

-- 网络拓扑自动发现表
CREATE TABLE IF NOT EXISTS `net_topology_discovery` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '发现ID',
    `discovery_name` VARCHAR(100) COMMENT '发现名称',
    `discovery_method` VARCHAR(30) NOT NULL COMMENT '发现方法: lldp, cdp, arp, route, snmp',
    `seed_devices` TEXT COMMENT '种子设备(JSON)',
    `depth` INT DEFAULT 3 COMMENT '发现深度',
    `total_devices` INT DEFAULT 0 COMMENT '发现设备数',
    `new_devices` INT DEFAULT 0 COMMENT '新设备数',
    `total_links` INT DEFAULT 0 COMMENT '发现链路数',
    `status` VARCHAR(20) DEFAULT 'completed' COMMENT '状态',
    `result_data` LONGTEXT COMMENT '结果数据(JSON)',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络拓扑自动发现表';

-- 网络配置备份策略表
CREATE TABLE IF NOT EXISTS `net_backup_policy` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '策略ID',
    `name` VARCHAR(100) NOT NULL COMMENT '策略名称',
    `policy_type` VARCHAR(20) NOT NULL COMMENT '策略类型: scheduled, event, manual',
    `device_filter` TEXT COMMENT '设备筛选(JSON)',
    `backup_content` VARCHAR(30) DEFAULT 'running' COMMENT '备份内容: running, startup, all',
    `schedule_cron` VARCHAR(50) COMMENT '定时表达式',
    `trigger_event` VARCHAR(50) COMMENT '触发事件',
    `retention_count` INT DEFAULT 10 COMMENT '保留版本数',
    `retention_days` INT DEFAULT 90 COMMENT '保留天数',
    `compress` BOOLEAN DEFAULT TRUE COMMENT '是否压缩',
    `encrypt` BOOLEAN DEFAULT FALSE COMMENT '是否加密',
    `encrypt_key` VARCHAR(200) COMMENT '加密密钥',
    `storage_path` VARCHAR(500) COMMENT '存储路径',
    `notify_on_success` BOOLEAN DEFAULT FALSE COMMENT '成功时通知',
    `notify_on_failure` BOOLEAN DEFAULT TRUE COMMENT '失败时通知',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `last_run_time` DATETIME COMMENT '最后执行时间',
    `next_run_time` DATETIME COMMENT '下次执行时间',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_policy_type` (`policy_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络配置备份策略表';

-- 网络事件关联规则表
CREATE TABLE IF NOT EXISTS `net_event_correlation_rule` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '规则ID',
    `name` VARCHAR(100) NOT NULL COMMENT '规则名称',
    `rule_type` VARCHAR(20) NOT NULL COMMENT '规则类型: time_based, causal, pattern',
    `conditions` TEXT NOT NULL COMMENT '触发条件(JSON)',
    `actions` TEXT NOT NULL COMMENT '执行动作(JSON)',
    `time_window` INT COMMENT '时间窗口(秒)',
    `priority` INT DEFAULT 0 COMMENT '优先级',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `match_count` INT DEFAULT 0 COMMENT '匹配次数',
    `last_match_time` DATETIME COMMENT '最后匹配时间',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_rule_type` (`rule_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络事件关联规则表';

-- 网络容量预测表
CREATE TABLE IF NOT EXISTS `net_capacity_forecast` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '预测ID',
    `resource_type` VARCHAR(30) NOT NULL COMMENT '资源类型: bandwidth, port, ip, storage',
    `resource_id` VARCHAR(100) COMMENT '资源ID',
    `resource_name` VARCHAR(100) COMMENT '资源名称',
    `current_usage` DECIMAL(20,4) COMMENT '当前使用量',
    `current_capacity` DECIMAL(20,4) COMMENT '当前容量',
    `usage_rate` DECIMAL(5,2) COMMENT '使用率(%)',
    `growth_rate` DECIMAL(10,4) COMMENT '增长率(%/天)',
    `forecast_date` DATE COMMENT '预测日期',
    `forecast_usage` DECIMAL(20,4) COMMENT '预测使用量',
    `forecast_full_date` DATE COMMENT '预测满载日期',
    `confidence` DECIMAL(5,2) COMMENT '置信度(%)',
    `algorithm` VARCHAR(30) COMMENT '预测算法: linear, exponential, arima',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_resource_type` (`resource_type`),
    INDEX `idx_forecast_date` (`forecast_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络容量预测表';

-- 插入默认NetFlow采集器
INSERT INTO `net_flow_collector` (`name`, `collector_type`, `listen_port`, `protocol`, `is_active`) VALUES
('NetFlow v5 采集器', 'netflow', 9996, 'udp', TRUE),
('NetFlow v9 采集器', 'netflow', 9997, 'udp', TRUE),
('sFlow 采集器', 'sflow', 6343, 'udp', TRUE),
('IPFIX 采集器', 'ipfix', 4739, 'udp', TRUE);

-- 插入默认备份策略
INSERT INTO `net_backup_policy` (`name`, `policy_type`, `backup_content`, `schedule_cron`, `retention_count`, `retention_days`, `compress`, `notify_on_failure`, `is_active`) VALUES
('每日配置备份', 'scheduled', 'running', '0 2 * * *', 30, 90, TRUE, TRUE, TRUE),
('每周全量备份', 'scheduled', 'all', '0 3 * * 0', 12, 365, TRUE, TRUE, TRUE),
('变更前备份', 'event', 'running', NULL, 50, 180, TRUE, TRUE, TRUE);

-- 插入默认事件关联规则
INSERT INTO `net_event_correlation_rule` (`name`, `rule_type`, `conditions`, `actions`, `time_window`, `priority`) VALUES
('设备宕机关联', 'causal', '[{"type":"alert","field":"alert_type","value":"device_down"}]', '[{"type":"suppress","events":["port_down","link_down"],"within_device":true}]', 300, 10),
('链路故障关联', 'time_based', '[{"type":"alert","field":"alert_type","value":"port_down","count":3,"within":60}]', '[{"type":"create","alert_type":"link_failure","severity":"critical"}]', 60, 20),
('性能下降关联', 'pattern', '[{"type":"metric","field":"cpu_usage","operator":">","value":80},{"type":"metric","field":"memory_usage","operator":">","value":80}]', '[{"type":"create","alert_type":"performance_degradation","severity":"warning"}]', 300, 15);

-- 插入默认网络服务依赖
INSERT INTO `net_service_dependency` (`service_name`, `service_type`, `depends_on_service`, `depends_on_type`, `dependency_type`, `description`) VALUES
('Web应用', 'http', '数据库服务', 'tcp', 'required', 'Web应用依赖数据库服务'),
('Web应用', 'http', 'Redis缓存', 'tcp', 'required', 'Web应用依赖Redis缓存'),
('Web应用', 'http', 'DNS服务', 'dns', 'required', 'Web应用依赖DNS解析'),
('API服务', 'https', '数据库服务', 'tcp', 'required', 'API服务依赖数据库'),
('API服务', 'https', '认证服务', 'http', 'required', 'API服务依赖认证'),
('邮件服务', 'smtp', 'DNS服务', 'dns', 'required', '邮件服务依赖DNS'),
('视频会议', 'tcp', 'NTP服务', 'udp', 'optional', '视频会议依赖时间同步');

-- 插入默认容量预测
INSERT INTO `net_capacity_forecast` (`resource_type`, `resource_id`, `resource_name`, `current_usage`, `current_capacity`, `usage_rate`, `growth_rate`, `forecast_date`, `forecast_usage`, `forecast_full_date`, `confidence`, `algorithm`) VALUES
('bandwidth', 'link-core-agg', '核心-汇聚链路', 450.00, 1000.00, 45.00, 0.50, '2026-12-31', 720.00, '2027-06-15', 85.00, 'linear'),
('port', 'switch-01', '接入交换机01', 22, 28, 78.57, 0.10, '2026-12-31', 25, '2027-03-20', 75.00, 'linear'),
('ip', 'subnet-office', '办公网段', 180, 254, 70.87, 0.30, '2026-12-31', 220, '2027-04-10', 80.00, 'exponential');
