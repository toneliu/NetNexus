SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 网络健康评分表
CREATE TABLE IF NOT EXISTS `net_health_score` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '评分ID',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `score` DECIMAL(5,2) NOT NULL COMMENT '健康评分(0-100)',
    `availability_score` DECIMAL(5,2) COMMENT '可用性评分',
    `performance_score` DECIMAL(5,2) COMMENT '性能评分',
    `security_score` DECIMAL(5,2) COMMENT '安全评分',
    `config_score` DECIMAL(5,2) COMMENT '配置评分',
    `risk_level` VARCHAR(20) COMMENT '风险等级: low, medium, high, critical',
    `issues` TEXT COMMENT '问题列表(JSON)',
    `recommendations` TEXT COMMENT '建议列表(JSON)',
    `evaluate_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '评估时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_score` (`score`),
    INDEX `idx_evaluate_time` (`evaluate_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络健康评分表';

-- 预测性维护表
CREATE TABLE IF NOT EXISTS `net_predictive_maintenance` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '预测ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `component_type` VARCHAR(30) NOT NULL COMMENT '组件类型: fan, power, memory, cpu, disk, interface',
    `component_name` VARCHAR(100) COMMENT '组件名称',
    `current_value` DECIMAL(20,4) COMMENT '当前值',
    `threshold_value` DECIMAL(20,4) COMMENT '阈值',
    `trend` VARCHAR(20) COMMENT '趋势: increasing, decreasing, stable',
    `failure_probability` DECIMAL(5,2) COMMENT '故障概率(%)',
    `predicted_failure_date` DATE COMMENT '预测故障日期',
    `confidence` DECIMAL(5,2) COMMENT '置信度(%)',
    `status` VARCHAR(20) DEFAULT 'monitoring' COMMENT '状态: monitoring, warning, critical, replaced',
    `recommendation` TEXT COMMENT '维护建议',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_component_type` (`component_type`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='预测性维护表';

-- 自动修复规则表
CREATE TABLE IF NOT EXISTS `net_auto_remediation` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '规则ID',
    `name` VARCHAR(100) NOT NULL COMMENT '规则名称',
    `trigger_type` VARCHAR(30) NOT NULL COMMENT '触发类型: alert, threshold, schedule, event',
    `trigger_condition` TEXT COMMENT '触发条件(JSON)',
    `action_type` VARCHAR(30) NOT NULL COMMENT '动作类型: command, script, workflow, notify',
    `action_config` TEXT COMMENT '动作配置(JSON)',
    `device_filter` TEXT COMMENT '设备筛选(JSON)',
    `priority` INT DEFAULT 0 COMMENT '优先级',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `max_retries` INT DEFAULT 3 COMMENT '最大重试次数',
    `cooldown_seconds` INT DEFAULT 300 COMMENT '冷却时间(秒)',
    `last_execute_time` DATETIME COMMENT '最后执行时间',
    `execute_count` INT DEFAULT 0 COMMENT '执行次数',
    `success_count` INT DEFAULT 0 COMMENT '成功次数',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_trigger_type` (`trigger_type`),
    INDEX `idx_is_active` (`is_active`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='自动修复规则表';

-- 自动修复执行记录表
CREATE TABLE IF NOT EXISTS `net_remediation_log` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    `rule_id` INT NOT NULL COMMENT '规则ID',
    `rule_name` VARCHAR(100) COMMENT '规则名称',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `trigger_event` TEXT COMMENT '触发事件',
    `action_taken` TEXT COMMENT '执行的动作',
    `result` VARCHAR(20) NOT NULL COMMENT '结果: success, failed, skipped',
    `output` TEXT COMMENT '执行输出',
    `error_msg` TEXT COMMENT '错误信息',
    `duration` INT COMMENT '耗时(秒)',
    `execute_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '执行时间',
    INDEX `idx_rule` (`rule_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_result` (`result`),
    INDEX `idx_execute_time` (`execute_time`),
    FOREIGN KEY (`rule_id`) REFERENCES `net_auto_remediation`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='自动修复执行记录表';

-- 审计追踪表
CREATE TABLE IF NOT EXISTS `net_audit_trail` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '审计ID',
    `user_id` INT COMMENT '用户ID',
    `user_name` VARCHAR(64) COMMENT '用户名',
    `user_ip` VARCHAR(50) COMMENT '用户IP',
    `action_type` VARCHAR(30) NOT NULL COMMENT '操作类型: login, logout, create, update, delete, execute, approve',
    `resource_type` VARCHAR(50) COMMENT '资源类型: device, config, user, vlan, acl, etc',
    `resource_id` VARCHAR(50) COMMENT '资源ID',
    `resource_name` VARCHAR(200) COMMENT '资源名称',
    `action_detail` TEXT COMMENT '操作详情',
    `old_value` TEXT COMMENT '原值',
    `new_value` TEXT COMMENT '新值',
    `result` VARCHAR(20) DEFAULT 'success' COMMENT '结果: success, failed',
    `error_msg` TEXT COMMENT '错误信息',
    `session_id` VARCHAR(100) COMMENT '会话ID',
    `request_id` VARCHAR(100) COMMENT '请求ID',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_user` (`user_id`),
    INDEX `idx_action_type` (`action_type`),
    INDEX `idx_resource` (`resource_type`, `resource_id`),
    INDEX `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='审计追踪表';

-- 第三方集成配置表
CREATE TABLE IF NOT EXISTS `net_integration` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '集成ID',
    `name` VARCHAR(100) NOT NULL COMMENT '集成名称',
    `integration_type` VARCHAR(30) NOT NULL COMMENT '集成类型: cmdb, itsm, monitoring, chat, email, webhook',
    `vendor` VARCHAR(50) COMMENT '厂商',
    `config` TEXT COMMENT '配置(JSON)',
    `auth_type` VARCHAR(20) COMMENT '认证类型: api_key, oauth, basic, token',
    `auth_config` TEXT COMMENT '认证配置(JSON)',
    `sync_direction` VARCHAR(20) DEFAULT 'both' COMMENT '同步方向: push, pull, both',
    `sync_interval` INT DEFAULT 300 COMMENT '同步间隔(秒)',
    `last_sync_time` DATETIME COMMENT '最后同步时间',
    `sync_status` VARCHAR(20) COMMENT '同步状态',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `description` TEXT COMMENT '描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_integration_type` (`integration_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='第三方集成配置表';

-- 集成同步日志表
CREATE TABLE IF NOT EXISTS `net_integration_log` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    `integration_id` INT NOT NULL COMMENT '集成ID',
    `sync_direction` VARCHAR(20) COMMENT '同步方向',
    `operation` VARCHAR(20) COMMENT '操作: create, update, delete',
    `resource_type` VARCHAR(50) COMMENT '资源类型',
    `resource_id` VARCHAR(50) COMMENT '资源ID',
    `status` VARCHAR(20) COMMENT '状态: success, failed',
    `request_data` TEXT COMMENT '请求数据',
    `response_data` TEXT COMMENT '响应数据',
    `error_msg` TEXT COMMENT '错误信息',
    `duration` INT COMMENT '耗时(毫秒)',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_integration` (`integration_id`),
    INDEX `idx_create_time` (`create_time`),
    FOREIGN KEY (`integration_id`) REFERENCES `net_integration`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='集成同步日志表';

-- 网络基准测试表
CREATE TABLE IF NOT EXISTS `net_benchmark` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '测试ID',
    `name` VARCHAR(100) NOT NULL COMMENT '测试名称',
    `test_type` VARCHAR(30) NOT NULL COMMENT '测试类型: throughput, latency, jitter, packet_loss, cpu, memory',
    `device_id` INT COMMENT '设备ID',
    `interface_name` VARCHAR(100) COMMENT '接口名称',
    `test_config` TEXT COMMENT '测试配置(JSON)',
    `result_value` DECIMAL(20,4) COMMENT '测试结果值',
    `result_unit` VARCHAR(20) COMMENT '结果单位',
    `baseline_value` DECIMAL(20,4) COMMENT '基线值',
    `deviation` DECIMAL(10,2) COMMENT '偏差(%)',
    `status` VARCHAR(20) DEFAULT 'completed' COMMENT '状态',
    `test_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '测试时间',
    `create_by` VARCHAR(64) COMMENT '创建者',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_test_type` (`test_type`),
    INDEX `idx_test_time` (`test_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络基准测试表';

-- 插入默认健康评分维度
INSERT INTO `net_health_score` (`device_id`, `device_name`, `score`, `availability_score`, `performance_score`, `security_score`, `config_score`, `risk_level`) VALUES
(1, 'Core-Switch-01', 92.5, 98.0, 88.5, 90.0, 93.5, 'low'),
(2, 'Agg-Switch-01', 85.0, 95.0, 82.0, 78.0, 85.0, 'medium'),
(3, 'Acc-Switch-01', 78.5, 90.0, 75.0, 70.0, 79.0, 'medium');

-- 插入默认预测性维护记录
INSERT INTO `net_predictive_maintenance` (`device_id`, `device_name`, `component_type`, `component_name`, `current_value`, `threshold_value`, `trend`, `failure_probability`, `predicted_failure_date`, `confidence`, `status`, `recommendation`) VALUES
(1, 'Core-Switch-01', 'fan', 'Fan-1', 8500, 10000, 'increasing', 15.5, '2026-12-15', 75.0, 'monitoring', '建议3个月内更换风扇'),
(2, 'Agg-Switch-01', 'memory', 'Memory', 78.5, 85.0, 'increasing', 25.0, '2026-09-20', 80.0, 'warning', '内存使用率持续上升，建议扩容'),
(3, 'Acc-Switch-01', 'power', 'Power-1', 85.0, 100.0, 'stable', 5.0, '2027-06-01', 60.0, 'monitoring', '电源状态正常，继续监控');

-- 插入默认自动修复规则
INSERT INTO `net_auto_remediation` (`name`, `trigger_type`, `trigger_condition`, `action_type`, `action_config`, `priority`, `is_active`) VALUES
('接口自动恢复', 'alert', '{"alert_type":"port_down","severity":"warning"}', 'command', '{"commands":["interface {{interface}}","shutdown","no shutdown"]}', 10, TRUE),
('清除接口错误计数', 'threshold', '{"metric":"interface_errors","threshold":1000}', 'command', '{"commands":["clear counters interface {{interface}}"]}', 20, TRUE),
('CPU过高告警通知', 'threshold', '{"metric":"cpu_usage","threshold":90}', 'notify', '{"notify_type":"email","message":"设备{{device_name}} CPU使用率过高: {{value}}%"}', 30, TRUE),
('自动备份配置', 'schedule', '{"cron":"0 2 * * *"}', 'script', '{"script_id":1}', 40, TRUE),
('内存不足处理', 'alert', '{"alert_type":"high_memory","severity":"critical"}', 'script', '{"script_id":2}', 50, TRUE);

-- 插入默认集成配置
INSERT INTO `net_integration` (`name`, `integration_type`, `vendor`, `config`, `auth_type`, `sync_direction`, `is_active`, `description`) VALUES
('CMDB集成', 'cmdb', '自研', '{"api_url":"http://cmdb.example.com/api","sync_resources":["device","vlan"]}', 'api_key', 'both', TRUE, '与CMDB系统同步资产信息'),
('ITSM集成', 'itsm', 'ServiceNow', '{"api_url":"https://servicenow.example.com/api","ticket_table":"incident"}', 'oauth', 'push', TRUE, '将告警同步到ITSM工单系统'),
('监控系统集成', 'monitoring', 'Zabbix', '{"api_url":"http://zabbix.example.com/api_jsonrpc.php"}', 'token', 'pull', TRUE, '从Zabbix拉取监控数据'),
('企业微信通知', 'chat', '企业微信', '{"webhook_url":"https://qyapi.weixin.qq.com/cgi-bin/webhook/send"}', 'api_key', 'push', TRUE, '发送告警通知到企业微信'),
('邮件服务', 'email', 'SMTP', '{"smtp_server":"smtp.example.com","smtp_port":465,"use_ssl":true}', 'basic', 'push', TRUE, '发送告警和报表邮件');

-- 插入默认基准测试
INSERT INTO `net_benchmark` (`name`, `test_type`, `device_id`, `result_value`, `result_unit`, `baseline_value`, `deviation`, `create_by`) VALUES
('核心交换机吞吐量测试', 'throughput', 1, 9500.00, 'Mbps', 10000.00, -5.00, 'admin'),
('核心交换机延迟测试', 'latency', 1, 0.50, 'ms', 1.00, -50.00, 'admin'),
('汇聚交换机CPU测试', 'cpu', 2, 45.50, '%', 50.00, -9.00, 'admin'),
('接入交换机内存测试', 'memory', 3, 62.30, '%', 70.00, -11.00, 'admin');
