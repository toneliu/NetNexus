SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 设备端口状态实时表
CREATE TABLE IF NOT EXISTS `net_port_status` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `port_name` VARCHAR(100) NOT NULL COMMENT '端口名称',
    `port_index` INT COMMENT '端口索引',
    `port_type` VARCHAR(30) COMMENT '端口类型: ethernet, fiber, management',
    `speed` VARCHAR(20) COMMENT '速率: 10M, 100M, 1G, 10G, 40G, 100G',
    `duplex` VARCHAR(10) COMMENT '双工: full, half, auto',
    `admin_status` VARCHAR(10) COMMENT '管理状态: up, down',
    `oper_status` VARCHAR(10) COMMENT '操作状态: up, down',
    `description` VARCHAR(200) COMMENT '端口描述',
    `vlan_id` INT COMMENT 'VLAN ID',
    `vlan_name` VARCHAR(50) COMMENT 'VLAN名称',
    `mac_address` VARCHAR(50) COMMENT 'MAC地址',
    `ip_address` VARCHAR(50) COMMENT 'IP地址',
    `connected_device` VARCHAR(100) COMMENT '连接设备',
    `connected_port` VARCHAR(100) COMMENT '连接端口',
    `in_octets` BIGINT DEFAULT 0 COMMENT '入字节数',
    `out_octets` BIGINT DEFAULT 0 COMMENT '出字节数',
    `in_packets` BIGINT DEFAULT 0 COMMENT '入包数',
    `out_packets` BIGINT DEFAULT 0 COMMENT '出包数',
    `in_errors` BIGINT DEFAULT 0 COMMENT '入错误数',
    `out_errors` BIGINT DEFAULT 0 COMMENT '出错误数',
    `in_discards` BIGINT DEFAULT 0 COMMENT '入丢包数',
    `out_discards` BIGINT DEFAULT 0 COMMENT '出丢包数',
    `last_change` DATETIME COMMENT '最后状态变更',
    `last_collect` DATETIME COMMENT '最后采集时间',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_oper_status` (`oper_status`),
    UNIQUE KEY `uk_device_port` (`device_id`, `port_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备端口状态表';

-- 端口流量历史表
CREATE TABLE IF NOT EXISTS `net_port_traffic_history` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `port_name` VARCHAR(100) NOT NULL COMMENT '端口名称',
    `in_speed` DECIMAL(20,2) COMMENT '入速率(bps)',
    `out_speed` DECIMAL(20,2) COMMENT '出速率(bps)',
    `in_octets` BIGINT COMMENT '入字节数',
    `out_octets` BIGINT COMMENT '出字节数',
    `in_packets` BIGINT COMMENT '入包数',
    `out_packets` BIGINT COMMENT '出包数',
    `in_errors` BIGINT COMMENT '入错误数',
    `out_errors` BIGINT COMMENT '出错误数',
    `bandwidth_usage` DECIMAL(5,2) COMMENT '带宽使用率(%)',
    `collect_time` DATETIME NOT NULL COMMENT '采集时间',
    INDEX `idx_device_port` (`device_id`, `port_name`),
    INDEX `idx_collect_time` (`collect_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='端口流量历史表';

-- 告警规则引擎表
CREATE TABLE IF NOT EXISTS `net_alert_rule_engine` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '规则ID',
    `name` VARCHAR(100) NOT NULL COMMENT '规则名称',
    `description` TEXT COMMENT '描述',
    `rule_type` VARCHAR(30) NOT NULL COMMENT '规则类型: threshold, pattern, anomaly, composite',
    `category` VARCHAR(30) COMMENT '类别: performance, availability, security, configuration',
    `severity` VARCHAR(20) DEFAULT 'warning' COMMENT '严重程度: info, warning, critical',
    `conditions` TEXT NOT NULL COMMENT '条件定义(JSON)',
    `actions` TEXT NOT NULL COMMENT '动作定义(JSON)',
    `scope` TEXT COMMENT '适用范围(JSON)',
    `cooldown_minutes` INT DEFAULT 5 COMMENT '冷却时间(分钟)',
    `max_alerts_per_hour` INT DEFAULT 10 COMMENT '每小时最大告警数',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `match_count` INT DEFAULT 0 COMMENT '匹配次数',
    `alert_count` INT DEFAULT 0 COMMENT '告警次数',
    `last_match_time` DATETIME COMMENT '最后匹配时间',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_rule_type` (`rule_type`),
    INDEX `idx_category` (`category`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='告警规则引擎表';

-- 告警历史表
CREATE TABLE IF NOT EXISTS `net_alert_history` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '告警ID',
    `rule_id` INT COMMENT '规则ID',
    `rule_name` VARCHAR(100) COMMENT '规则名称',
    `alert_type` VARCHAR(30) COMMENT '告警类型',
    `severity` VARCHAR(20) COMMENT '严重程度',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `device_ip` VARCHAR(50) COMMENT '设备IP',
    `port_name` VARCHAR(100) COMMENT '端口名称',
    `metric_name` VARCHAR(50) COMMENT '指标名称',
    `metric_value` DECIMAL(20,4) COMMENT '指标值',
    `threshold_value` DECIMAL(20,4) COMMENT '阈值',
    `title` VARCHAR(200) COMMENT '告警标题',
    `content` TEXT COMMENT '告警内容',
    `is_read` BOOLEAN DEFAULT FALSE COMMENT '是否已读',
    `is_resolved` BOOLEAN DEFAULT FALSE COMMENT '是否已解决',
    `resolved_time` DATETIME COMMENT '解决时间',
    `resolved_by` VARCHAR(64) COMMENT '解决人',
    `notify_sent` BOOLEAN DEFAULT FALSE COMMENT '是否已通知',
    `notify_time` DATETIME COMMENT '通知时间',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_rule` (`rule_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_severity` (`severity`),
    INDEX `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='告警历史表';

-- 备份策略增强表
CREATE TABLE IF NOT EXISTS `net_backup_strategy` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '策略ID',
    `name` VARCHAR(100) NOT NULL COMMENT '策略名称',
    `strategy_type` VARCHAR(20) NOT NULL COMMENT '策略类型: full, incremental, differential',
    `device_filter` TEXT COMMENT '设备筛选(JSON)',
    `backup_content` VARCHAR(30) DEFAULT 'running-config' COMMENT '备份内容',
    `schedule_cron` VARCHAR(50) COMMENT '定时表达式',
    `incremental_interval` INT COMMENT '增量间隔(分钟)',
    `full_backup_cron` VARCHAR(50) COMMENT '全量备份表达式',
    `retention_count` INT DEFAULT 30 COMMENT '保留版本数',
    `retention_days` INT DEFAULT 90 COMMENT '保留天数',
    `compress` BOOLEAN DEFAULT TRUE COMMENT '是否压缩',
    `compress_algorithm` VARCHAR(20) DEFAULT 'gzip' COMMENT '压缩算法',
    `encrypt` BOOLEAN DEFAULT FALSE COMMENT '是否加密',
    `storage_type` VARCHAR(20) DEFAULT 'local' COMMENT '存储类型: local, s3, ftp, sftp',
    `storage_config` TEXT COMMENT '存储配置(JSON)',
    `notify_on_success` BOOLEAN DEFAULT FALSE COMMENT '成功时通知',
    `notify_on_failure` BOOLEAN DEFAULT TRUE COMMENT '失败时通知',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `last_run_time` DATETIME COMMENT '最后执行时间',
    `next_run_time` DATETIME COMMENT '下次执行时间',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_strategy_type` (`strategy_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='备份策略增强表';

-- 性能报告模板表
CREATE TABLE IF NOT EXISTS `net_performance_report_enhanced` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '报告ID',
    `name` VARCHAR(100) NOT NULL COMMENT '报告名称',
    `report_type` VARCHAR(30) NOT NULL COMMENT '报告类型: daily, weekly, monthly, custom, incident',
    `template_content` LONGTEXT COMMENT '模板内容',
    `data_sources` TEXT COMMENT '数据源(JSON)',
    `metrics` TEXT COMMENT '指标列表(JSON)',
    `chart_config` TEXT COMMENT '图表配置(JSON)',
    `schedule_cron` VARCHAR(50) COMMENT '定时表达式',
    `recipients` TEXT COMMENT '接收人(JSON)',
    `output_format` VARCHAR(20) DEFAULT 'pdf' COMMENT '输出格式: pdf, html, excel',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `last_generate_time` DATETIME COMMENT '最后生成时间',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_report_type` (`report_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='性能报告模板表';

-- 报告生成记录表
CREATE TABLE IF NOT EXISTS `net_report_generation` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '生成ID',
    `report_id` INT COMMENT '报告ID',
    `report_name` VARCHAR(100) COMMENT '报告名称',
    `report_type` VARCHAR(30) COMMENT '报告类型',
    `period_start` DATE COMMENT '报告期开始',
    `period_end` DATE COMMENT '报告期结束',
    `summary` TEXT COMMENT '报告摘要',
    `content` LONGTEXT COMMENT '报告内容',
    `file_path` VARCHAR(500) COMMENT '文件路径',
    `file_size` BIGINT COMMENT '文件大小',
    `output_format` VARCHAR(20) COMMENT '输出格式',
    `status` VARCHAR(20) DEFAULT 'generated' COMMENT '状态',
    `generate_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '生成时间',
    `generate_by` VARCHAR(64) COMMENT '生成者',
    INDEX `idx_report` (`report_id`),
    INDEX `idx_generate_time` (`generate_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='报告生成记录表';

-- 网络设备配置模板增强表
CREATE TABLE IF NOT EXISTS `net_config_template_enhanced` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '模板ID',
    `name` VARCHAR(100) NOT NULL COMMENT '模板名称',
    `category` VARCHAR(30) NOT NULL COMMENT '分类',
    `vendor` VARCHAR(50) COMMENT '厂商',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `template_content` LONGTEXT NOT NULL COMMENT '模板内容',
    `variables_schema` TEXT COMMENT '变量定义(JSON Schema)',
    `default_values` TEXT COMMENT '默认值(JSON)',
    `validation_rules` TEXT COMMENT '验证规则(JSON)',
    `preview_content` TEXT COMMENT '预览内容',
    `version` INT DEFAULT 1 COMMENT '版本',
    `is_public` BOOLEAN DEFAULT TRUE COMMENT '是否公开',
    `use_count` INT DEFAULT 0 COMMENT '使用次数',
    `rating` DECIMAL(3,2) COMMENT '评分',
    `tags` VARCHAR(500) COMMENT '标签',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_category` (`category`),
    INDEX `idx_vendor` (`vendor`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络设备配置模板增强表';

-- 插入默认告警规则
INSERT INTO `net_alert_rule_engine` (`name`, `description`, `rule_type`, `category`, `severity`, `conditions`, `actions`, `cooldown_minutes`) VALUES
('设备离线告警', '设备Ping不通时触发', 'pattern', 'availability', 'critical', '{"type":"ping","timeout":3,"retries":3}', '{"type":"alert","notify":["admin"]}', 5),
('CPU使用率过高', 'CPU使用率超过阈值', 'threshold', 'performance', 'warning', '{"metric":"cpu_usage","operator":">","value":80,"duration":300}', '{"type":"alert","notify":["admin"]}', 10),
('内存使用率过高', '内存使用率超过阈值', 'threshold', 'performance', 'warning', '{"metric":"memory_usage","operator":">","value":85,"duration":300}', '{"type":"alert","notify":["admin"]}', 10),
('端口错误包过多', '端口错误包超过阈值', 'threshold', 'performance', 'warning', '{"metric":"interface_errors","operator":">","value":1000}', '{"type":"alert","notify":["admin"]}', 30),
('带宽使用率过高', '带宽使用率超过阈值', 'threshold', 'performance', 'warning', '{"metric":"bandwidth_usage","operator":">","value":80,"duration":300}', '{"type":"alert","notify":["admin"]}', 15),
('端口状态变更', '端口状态发生变更', 'pattern', 'availability', 'info', '{"type":"port_status_change"}', '{"type":"log"}', 1),
('设备温度过高', '设备温度超过阈值', 'threshold', 'performance', 'critical', '{"metric":"temperature","operator":">","value":60}', '{"type":"alert","notify":["admin","sms"]}', 5),
('配置变更检测', '设备配置发生变更', 'pattern', 'configuration', 'info', '{"type":"config_change"}', '{"type":"alert","notify":["admin"]}', 0);

-- 插入默认备份策略
INSERT INTO `net_backup_strategy` (`name`, `strategy_type`, `backup_content`, `schedule_cron`, `retention_count`, `retention_days`, `compress`, `notify_on_failure`, `is_active`) VALUES
('每日全量备份', 'full', 'running-config', '0 2 * * *', 30, 90, TRUE, TRUE, TRUE),
('每日增量备份', 'incremental', 'running-config', '0 */6 * * *', 100, 30, TRUE, TRUE, TRUE),
('每周全量备份', 'full', 'startup-config', '0 3 * * 0', 12, 365, TRUE, TRUE, TRUE);

-- 插入默认性能报告模板
INSERT INTO `net_performance_report_enhanced` (`name`, `report_type`, `data_sources`, `metrics`, `output_format`, `is_active`) VALUES
('每日网络性能报告', 'daily', '["net_port_traffic","net_device_monitor_data","net_alert_history"]', '["bandwidth_usage","cpu_usage","memory_usage","alert_count"]', 'pdf', TRUE),
('每周网络健康报告', 'weekly', '["net_health_score","net_alert_history","net_performance_benchmark"]', '["health_score","availability","performance_score"]', 'pdf', TRUE),
('每月容量规划报告', 'monthly', '["net_capacity_forecast","net_port_traffic"]', '["bandwidth_usage","port_utilization","ip_usage"]', 'pdf', TRUE),
('设备故障报告', 'incident', '["net_alert_history","net_inspection_record"]', '["device_downtime","mttr","incident_count"]', 'pdf', TRUE);
