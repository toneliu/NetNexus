SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 网络策略合规检查表
CREATE TABLE IF NOT EXISTS `net_policy_compliance` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '检查ID',
    `policy_name` VARCHAR(100) NOT NULL COMMENT '策略名称',
    `policy_type` VARCHAR(30) NOT NULL COMMENT '策略类型: security, configuration, performance, availability',
    `check_category` VARCHAR(30) NOT NULL COMMENT '检查类别: access_control, encryption, logging, authentication, routing',
    `severity` VARCHAR(20) DEFAULT 'medium' COMMENT '严重程度',
    `check_command` TEXT COMMENT '检查命令',
    `expected_pattern` TEXT COMMENT '期望模式',
    `remediation_command` TEXT COMMENT '修复命令',
    `compliance_standard` VARCHAR(50) COMMENT '合规标准: iso27001, pci-dss, hipaa, nist, custom',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_policy_type` (`policy_type`),
    INDEX `idx_compliance_standard` (`compliance_standard`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络策略合规检查表';

-- 合规检查执行记录表
CREATE TABLE IF NOT EXISTS `net_compliance_execution` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '执行ID',
    `execution_name` VARCHAR(100) COMMENT '执行名称',
    `compliance_standard` VARCHAR(50) COMMENT '合规标准',
    `device_ids` TEXT COMMENT '设备ID列表(JSON)',
    `policy_ids` TEXT COMMENT '策略ID列表(JSON)',
    `total_checks` INT DEFAULT 0 COMMENT '总检查数',
    `passed_checks` INT DEFAULT 0 COMMENT '通过数',
    `failed_checks` INT DEFAULT 0 COMMENT '失败数',
    `compliance_score` DECIMAL(5,2) COMMENT '合规分数',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, running, completed, failed',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_status` (`status`),
    INDEX `idx_compliance_standard` (`compliance_standard`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='合规检查执行记录表';

-- 合规检查结果详情表
CREATE TABLE IF NOT EXISTS `net_compliance_result_detail` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '结果ID',
    `execution_id` INT NOT NULL COMMENT '执行ID',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `policy_id` INT COMMENT '策略ID',
    `policy_name` VARCHAR(100) COMMENT '策略名称',
    `check_category` VARCHAR(30) COMMENT '检查类别',
    `check_result` VARCHAR(20) NOT NULL COMMENT '检查结果: pass, fail, error, skip',
    `actual_value` TEXT COMMENT '实际值',
    `expected_value` TEXT COMMENT '期望值',
    `evidence` TEXT COMMENT '证据',
    `remediation_applied` BOOLEAN DEFAULT FALSE COMMENT '是否已修复',
    `remediation_result` TEXT COMMENT '修复结果',
    `check_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '检查时间',
    INDEX `idx_execution` (`execution_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_check_result` (`check_result`),
    FOREIGN KEY (`execution_id`) REFERENCES `net_compliance_execution`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='合规检查结果详情表';

-- 设备批量配置任务表
CREATE TABLE IF NOT EXISTS `net_batch_config_task` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '任务ID',
    `task_name` VARCHAR(100) NOT NULL COMMENT '任务名称',
    `config_type` VARCHAR(30) NOT NULL COMMENT '配置类型: template, script, command',
    `config_content` LONGTEXT NOT NULL COMMENT '配置内容',
    `device_ids` TEXT NOT NULL COMMENT '设备ID列表(JSON)',
    `device_count` INT DEFAULT 0 COMMENT '设备数量',
    `execution_strategy` VARCHAR(20) DEFAULT 'sequential' COMMENT '执行策略: sequential, parallel, rolling',
    `rollback_on_failure` BOOLEAN DEFAULT TRUE COMMENT '失败时回滚',
    `pre_check` BOOLEAN DEFAULT TRUE COMMENT '是否预检查',
    `post_check` BOOLEAN DEFAULT TRUE COMMENT '是否后检查',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, pre_checking, deploying, post_checking, completed, failed, rolled_back',
    `success_count` INT DEFAULT 0 COMMENT '成功数量',
    `failed_count` INT DEFAULT 0 COMMENT '失败数量',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备批量配置任务表';

-- 批量配置详情表
CREATE TABLE IF NOT EXISTS `net_batch_config_detail` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '详情ID',
    `task_id` INT NOT NULL COMMENT '任务ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `device_ip` VARCHAR(50) COMMENT '设备IP',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, pre_check, deploying, post_check, success, failed, rolled_back',
    `pre_check_result` TEXT COMMENT '预检查结果',
    `config_applied` TEXT COMMENT '应用的配置',
    `post_check_result` TEXT COMMENT '后检查结果',
    `output` TEXT COMMENT '执行输出',
    `error_msg` TEXT COMMENT '错误信息',
    `rollback_output` TEXT COMMENT '回滚输出',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    INDEX `idx_task` (`task_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_status` (`status`),
    FOREIGN KEY (`task_id`) REFERENCES `net_batch_config_task`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='批量配置详情表';

-- 网络性能基准测试表
CREATE TABLE IF NOT EXISTS `net_performance_benchmark` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '测试ID',
    `test_name` VARCHAR(100) NOT NULL COMMENT '测试名称',
    `test_type` VARCHAR(30) NOT NULL COMMENT '测试类型: throughput, latency, jitter, packet_loss, dns_resolution, http_response',
    `target_type` VARCHAR(20) NOT NULL COMMENT '目标类型: device, link, service',
    `target_id` INT COMMENT '目标ID',
    `target_name` VARCHAR(100) COMMENT '目标名称',
    `test_config` TEXT COMMENT '测试配置(JSON)',
    `baseline_value` DECIMAL(20,4) COMMENT '基线值',
    `current_value` DECIMAL(20,4) COMMENT '当前值',
    `unit` VARCHAR(20) COMMENT '单位',
    `deviation` DECIMAL(10,2) COMMENT '偏差(%)',
    `status` VARCHAR(20) DEFAULT 'completed' COMMENT '状态',
    `test_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '测试时间',
    `create_by` VARCHAR(64) COMMENT '创建者',
    INDEX `idx_test_type` (`test_type`),
    INDEX `idx_target` (`target_type`, `target_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络性能基准测试表';

-- 基准测试历史表
CREATE TABLE IF NOT EXISTS `net_benchmark_history` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '历史ID',
    `benchmark_id` INT NOT NULL COMMENT '测试ID',
    `test_value` DECIMAL(20,4) COMMENT '测试值',
    `deviation` DECIMAL(10,2) COMMENT '偏差(%)',
    `is_anomaly` BOOLEAN DEFAULT FALSE COMMENT '是否异常',
    `test_time` DATETIME NOT NULL COMMENT '测试时间',
    INDEX `idx_benchmark` (`benchmark_id`),
    INDEX `idx_test_time` (`test_time`),
    FOREIGN KEY (`benchmark_id`) REFERENCES `net_performance_benchmark`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='基准测试历史表';

-- 设备固件版本对比表
CREATE TABLE IF NOT EXISTS `net_firmware_comparison` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '对比ID',
    `device_id` INT COMMENT '设备ID',
    `current_version` VARCHAR(50) COMMENT '当前版本',
    `latest_version` VARCHAR(50) COMMENT '最新版本',
    `vendor` VARCHAR(50) COMMENT '厂商',
    `model` VARCHAR(100) COMMENT '型号',
    `current_features` TEXT COMMENT '当前版本特性(JSON)',
    `latest_features` TEXT COMMENT '最新版本特性(JSON)',
    `security_fixes` TEXT COMMENT '安全修复(JSON)',
    `known_issues` TEXT COMMENT '已知问题(JSON)',
    `upgrade_recommendation` VARCHAR(20) COMMENT '升级建议: recommended, optional, not_recommended',
    `upgrade_risk` VARCHAR(20) COMMENT '升级风险: low, medium, high',
    `upgrade_notes` TEXT COMMENT '升级说明',
    `check_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '检查时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_upgrade_recommendation` (`upgrade_recommendation`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备固件版本对比表';

-- 网络拓扑节点表
CREATE TABLE IF NOT EXISTS `net_topology_node` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '节点ID',
    `topology_id` INT COMMENT '拓扑图ID',
    `device_id` INT COMMENT '设备ID',
    `node_type` VARCHAR(20) NOT NULL COMMENT '节点类型: device, cloud, internet, server, pc',
    `node_name` VARCHAR(100) COMMENT '节点名称',
    `node_icon` VARCHAR(50) COMMENT '节点图标',
    `position_x` DECIMAL(10,2) COMMENT 'X坐标',
    `position_y` DECIMAL(10,2) COMMENT 'Y坐标',
    `width` DECIMAL(10,2) DEFAULT 120 COMMENT '宽度',
    `height` DECIMAL(10,2) DEFAULT 80 COMMENT '高度',
    `style_config` TEXT COMMENT '样式配置(JSON)',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_topology` (`topology_id`),
    INDEX `idx_device` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络拓扑节点表';

-- 网络拓扑边表
CREATE TABLE IF NOT EXISTS `net_topology_edge` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '边ID',
    `topology_id` INT COMMENT '拓扑图ID',
    `source_node_id` INT NOT NULL COMMENT '源节点ID',
    `target_node_id` INT NOT NULL COMMENT '目标节点ID',
    `edge_type` VARCHAR(20) DEFAULT 'physical' COMMENT '边类型: physical, logical, virtual',
    `edge_label` VARCHAR(100) COMMENT '边标签',
    `bandwidth` INT COMMENT '带宽(Mbps)',
    `utilization` DECIMAL(5,2) COMMENT '利用率(%)',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态',
    `style_config` TEXT COMMENT '样式配置(JSON)',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_topology` (`topology_id`),
    INDEX `idx_source` (`source_node_id`),
    INDEX `idx_target` (`target_node_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络拓扑边表';

-- 设备配置快照增强表
CREATE TABLE IF NOT EXISTS `net_config_snapshot_enhanced` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '快照ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `snapshot_name` VARCHAR(100) COMMENT '快照名称',
    `snapshot_type` VARCHAR(20) NOT NULL COMMENT '快照类型: running, startup, backup, before_change, after_change',
    `config_content` LONGTEXT COMMENT '配置内容',
    `config_hash` VARCHAR(64) COMMENT '配置哈希',
    `config_size` BIGINT COMMENT '配置大小(字节)',
    `line_count` INT COMMENT '行数',
    `change_summary` TEXT COMMENT '变更摘要',
    `triggered_by` VARCHAR(50) COMMENT '触发方式: manual, scheduled, event, change',
    `related_change_id` INT COMMENT '关联变更ID',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_snapshot_type` (`snapshot_type`),
    INDEX `idx_config_hash` (`config_hash`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备配置快照增强表';

-- 网络设备健康检查表
CREATE TABLE IF NOT EXISTS `net_device_health_check` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '检查ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `check_type` VARCHAR(30) NOT NULL COMMENT '检查类型: connectivity, performance, configuration, security',
    `check_items` TEXT COMMENT '检查项(JSON)',
    `overall_score` DECIMAL(5,2) COMMENT '综合评分',
    `availability_score` DECIMAL(5,2) COMMENT '可用性评分',
    `performance_score` DECIMAL(5,2) COMMENT '性能评分',
    `security_score` DECIMAL(5,2) COMMENT '安全评分',
    `configuration_score` DECIMAL(5,2) COMMENT '配置评分',
    `issues_found` INT DEFAULT 0 COMMENT '发现问题数',
    `recommendations` TEXT COMMENT '建议(JSON)',
    `check_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '检查时间',
    `check_by` VARCHAR(64) COMMENT '检查者',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_check_time` (`check_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络设备健康检查表';

-- 插入默认合规策略
INSERT INTO `net_policy_compliance` (`policy_name`, `policy_type`, `check_category`, `severity`, `check_command`, `expected_pattern`, `remediation_command`, `compliance_standard`) VALUES
('SSH服务启用', 'security', 'encryption', 'high', 'display current-configuration | include stelnet', 'stelnet server enable', 'stelnet server enable', 'iso27001'),
('Telnet服务禁用', 'security', 'access_control', 'high', 'display current-configuration | include telnet', NULL, 'undo telnet server enable', 'iso27001'),
('SNMP Community安全', 'security', 'authentication', 'high', 'display current-configuration | include snmp-agent community', NULL, 'snmp-agent community read <strong_community>', 'pci-dss'),
('密码复杂度策略', 'security', 'authentication', 'high', 'display current-configuration | include password', NULL, 'password complexity', 'pci-dss'),
('日志服务器配置', 'configuration', 'logging', 'medium', 'display current-configuration | include info-center loghost', 'info-center loghost', 'info-center loghost <server_ip>', 'iso27001'),
('NTP服务器配置', 'configuration', 'authentication', 'medium', 'display current-configuration | include ntp-service', 'ntp-service', 'ntp-service unicast-server <ntp_server>', 'iso27001'),
('ACL配置完整性', 'security', 'access_control', 'medium', 'display acl all', NULL, '根据安全策略完善ACL配置', 'pci-dss'),
('路由协议认证', 'security', 'authentication', 'medium', 'display current-configuration | include ospf authentication', NULL, '配置OSPF认证', 'nist'),
('接口安全配置', 'security', 'access_control', 'medium', 'display port-security', NULL, '启用端口安全', 'pci-dss'),
('Banner配置', 'security', 'access_control', 'low', 'display current-configuration | include header', 'header shell', 'header shell information <banner_text>', 'iso27001'),
('密码加密存储', 'security', 'encryption', 'high', 'display current-configuration | include service password-encryption', 'service password-encryption', 'service password-encryption', 'pci-dss'),
('日志时间戳', 'configuration', 'logging', 'medium', 'display current-configuration | include service timestamps', 'service timestamps log datetime', 'service timestamps log datetime msec', 'iso27001');

-- 插入默认性能基准测试
INSERT INTO `net_performance_benchmark` (`test_name`, `test_type`, `target_type`, `baseline_value`, `unit`, `test_config`) VALUES
('核心交换机吞吐量', 'throughput', 'device', 10000.00, 'Mbps', '{"duration":60,"packet_size":1518}'),
('核心链路延迟', 'latency', 'link', 1.00, 'ms', '{"count":100,"interval":0.1}'),
('互联网带宽', 'throughput', 'link', 1000.00, 'Mbps', '{"duration":30}'),
('DNS解析时间', 'dns_resolution', 'service', 50.00, 'ms', '{"domain":"example.com","count":10}'),
('HTTP响应时间', 'http_response', 'service', 200.00, 'ms', '{"url":"http://example.com","count":5}');

-- 插入默认拓扑数据
INSERT INTO `net_topology_node` (`topology_id`, `device_id`, `node_type`, `node_name`, `position_x`, `position_y`) VALUES
(1, 1, 'device', 'Core-SW-01', 400.00, 100.00),
(1, 2, 'device', 'Agg-SW-01', 200.00, 250.00),
(1, 3, 'device', 'Agg-SW-02', 600.00, 250.00),
(1, 4, 'device', 'Router-01', 400.00, 400.00),
(1, NULL, 'cloud', 'Internet', 400.00, 50.00);

INSERT INTO `net_topology_edge` (`topology_id`, `source_node_id`, `target_node_id`, `edge_type`, `bandwidth`, `status`) VALUES
(1, 5, 1, 'physical', 10000, 'active'),
(1, 1, 2, 'physical', 1000, 'active'),
(1, 1, 3, 'physical', 1000, 'active'),
(1, 2, 4, 'physical', 1000, 'active'),
(1, 3, 4, 'physical', 1000, 'active');
