SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 流量分析会话表
CREATE TABLE IF NOT EXISTS `net_traffic_session` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '会话ID',
    `session_id` VARCHAR(64) NOT NULL UNIQUE COMMENT '会话标识',
    `source_ip` VARCHAR(50) NOT NULL COMMENT '源IP',
    `source_port` INT COMMENT '源端口',
    `dest_ip` VARCHAR(50) NOT NULL COMMENT '目的IP',
    `dest_port` INT COMMENT '目的端口',
    `protocol` VARCHAR(10) COMMENT '协议',
    `application` VARCHAR(50) COMMENT '应用类型',
    `bytes_sent` BIGINT DEFAULT 0 COMMENT '发送字节数',
    `bytes_received` BIGINT DEFAULT 0 COMMENT '接收字节数',
    `packets_sent` BIGINT DEFAULT 0 COMMENT '发送包数',
    `packets_received` BIGINT DEFAULT 0 COMMENT '接收包数',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '持续时间(秒)',
    `status` VARCHAR(20) COMMENT '状态',
    `device_id` INT COMMENT '设备ID',
    `interface_name` VARCHAR(100) COMMENT '接口名称',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_source_ip` (`source_ip`),
    INDEX `idx_dest_ip` (`dest_ip`),
    INDEX `idx_start_time` (`start_time`),
    INDEX `idx_application` (`application`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='流量分析会话表';

-- 流量异常检测表
CREATE TABLE IF NOT EXISTS `net_traffic_anomaly` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '异常ID',
    `anomaly_type` VARCHAR(30) NOT NULL COMMENT '异常类型: spike, drop, scan, ddos, data_exfiltration',
    `severity` VARCHAR(20) NOT NULL COMMENT '严重程度',
    `source_ip` VARCHAR(50) COMMENT '源IP',
    `dest_ip` VARCHAR(50) COMMENT '目的IP',
    `device_id` INT COMMENT '设备ID',
    `interface_name` VARCHAR(100) COMMENT '接口名称',
    `metric_name` VARCHAR(50) COMMENT '指标名称',
    `metric_value` DECIMAL(20,4) COMMENT '指标值',
    `baseline_value` DECIMAL(20,4) COMMENT '基线值',
    `deviation` DECIMAL(10,2) COMMENT '偏差(%)',
    `description` TEXT COMMENT '异常描述',
    `raw_data` TEXT COMMENT '原始数据(JSON)',
    `is_resolved` BOOLEAN DEFAULT FALSE COMMENT '是否已解决',
    `resolved_time` DATETIME COMMENT '解决时间',
    `detect_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '检测时间',
    INDEX `idx_anomaly_type` (`anomaly_type`),
    INDEX `idx_detect_time` (`detect_time`),
    INDEX `idx_source_ip` (`source_ip`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='流量异常检测表';

-- 应用识别表
CREATE TABLE IF NOT EXISTS `net_application` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '应用ID',
    `name` VARCHAR(100) NOT NULL COMMENT '应用名称',
    `category` VARCHAR(50) COMMENT '类别: business, social, streaming, gaming, p2p, other',
    `protocol` VARCHAR(10) COMMENT '协议',
    `port_range` VARCHAR(100) COMMENT '端口范围',
    `signature` TEXT COMMENT '特征签名',
    `risk_level` VARCHAR(20) DEFAULT 'low' COMMENT '风险等级',
    `is_blocked` BOOLEAN DEFAULT FALSE COMMENT '是否阻断',
    `bandwidth_limit` DECIMAL(20,2) COMMENT '带宽限制(Mbps)',
    `description` TEXT COMMENT '描述',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_category` (`category`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='应用识别表';

-- 配置版本控制表
CREATE TABLE IF NOT EXISTS `net_config_git` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '版本ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `commit_hash` VARCHAR(40) COMMENT '提交哈希',
    `version_no` INT NOT NULL COMMENT '版本号',
    `branch` VARCHAR(50) DEFAULT 'main' COMMENT '分支',
    `config_content` LONGTEXT COMMENT '配置内容',
    `config_diff` TEXT COMMENT '配置差异',
    `commit_message` VARCHAR(200) COMMENT '提交信息',
    `author` VARCHAR(64) COMMENT '作者',
    `status` VARCHAR(20) DEFAULT 'committed' COMMENT '状态: committed, deployed, rolled_back',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_commit_hash` (`commit_hash`),
    INDEX `idx_branch` (`branch`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置版本控制表';

-- 配置分支表
CREATE TABLE IF NOT EXISTS `net_config_branch` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '分支ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `branch_name` VARCHAR(50) NOT NULL COMMENT '分支名称',
    `parent_branch` VARCHAR(50) COMMENT '父分支',
    `description` TEXT COMMENT '描述',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否活跃',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    UNIQUE KEY `uk_device_branch` (`device_id`, `branch_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置分支表';

-- 自动化测试用例表
CREATE TABLE IF NOT EXISTS `net_test_case` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '用例ID',
    `name` VARCHAR(100) NOT NULL COMMENT '用例名称',
    `test_type` VARCHAR(30) NOT NULL COMMENT '测试类型: connectivity, performance, security, config, compliance',
    `category` VARCHAR(50) COMMENT '分类',
    `description` TEXT COMMENT '描述',
    `test_steps` TEXT NOT NULL COMMENT '测试步骤(JSON)',
    `expected_result` TEXT COMMENT '期望结果',
    `timeout_seconds` INT DEFAULT 60 COMMENT '超时时间',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_test_type` (`test_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='自动化测试用例表';

-- 测试执行记录表
CREATE TABLE IF NOT EXISTS `net_test_execution` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '执行ID',
    `test_suite_name` VARCHAR(100) COMMENT '测试套件名称',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `total_cases` INT DEFAULT 0 COMMENT '总用例数',
    `passed_count` INT DEFAULT 0 COMMENT '通过数',
    `failed_count` INT DEFAULT 0 COMMENT '失败数',
    `skip_count` INT DEFAULT 0 COMMENT '跳过数',
    `status` VARCHAR(20) DEFAULT 'running' COMMENT '状态: running, completed, failed',
    `start_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `execute_by` VARCHAR(64) COMMENT '执行人',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='测试执行记录表';

-- 测试结果详情表
CREATE TABLE IF NOT EXISTS `net_test_result` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '结果ID',
    `execution_id` INT NOT NULL COMMENT '执行ID',
    `case_id` INT NOT NULL COMMENT '用例ID',
    `case_name` VARCHAR(100) COMMENT '用例名称',
    `result` VARCHAR(20) NOT NULL COMMENT '结果: pass, fail, error, skip',
    `actual_output` TEXT COMMENT '实际输出',
    `expected_output` TEXT COMMENT '期望输出',
    `error_msg` TEXT COMMENT '错误信息',
    `duration` INT COMMENT '耗时(毫秒)',
    `execute_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '执行时间',
    INDEX `idx_execution` (`execution_id`),
    INDEX `idx_result` (`result`),
    FOREIGN KEY (`execution_id`) REFERENCES `net_test_execution`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='测试结果详情表';

-- 网络文档模板表
CREATE TABLE IF NOT EXISTS `net_doc_template` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '模板ID',
    `name` VARCHAR(100) NOT NULL COMMENT '模板名称',
    `doc_type` VARCHAR(30) NOT NULL COMMENT '文档类型: network_diagram, config_doc, procedure, runbook, assessment',
    `content_template` LONGTEXT COMMENT '内容模板',
    `variables` TEXT COMMENT '变量定义(JSON)',
    `output_format` VARCHAR(20) DEFAULT 'markdown' COMMENT '输出格式: markdown, html, pdf, word',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_doc_type` (`doc_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络文档模板表';

-- 生成文档记录表
CREATE TABLE IF NOT EXISTS `net_generated_doc` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '文档ID',
    `template_id` INT COMMENT '模板ID',
    `doc_name` VARCHAR(200) NOT NULL COMMENT '文档名称',
    `doc_type` VARCHAR(30) COMMENT '文档类型',
    `content` LONGTEXT COMMENT '文档内容',
    `output_format` VARCHAR(20) COMMENT '输出格式',
    `file_path` VARCHAR(500) COMMENT '文件路径',
    `file_size` BIGINT COMMENT '文件大小',
    `device_id` INT COMMENT '关联设备ID',
    `generate_params` TEXT COMMENT '生成参数(JSON)',
    `status` VARCHAR(20) DEFAULT 'generated' COMMENT '状态',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_doc_type` (`doc_type`),
    INDEX `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='生成文档记录表';

-- 高级报表定义表
CREATE TABLE IF NOT EXISTS `net_advanced_report` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '报表ID',
    `name` VARCHAR(100) NOT NULL COMMENT '报表名称',
    `report_type` VARCHAR(30) NOT NULL COMMENT '报表类型: executive, technical, compliance, capacity, security',
    `data_sources` TEXT COMMENT '数据源(JSON)',
    `metrics` TEXT COMMENT '指标定义(JSON)',
    `filters` TEXT COMMENT '筛选条件(JSON)',
    `group_by` VARCHAR(100) COMMENT '分组字段',
    `chart_config` TEXT COMMENT '图表配置(JSON)',
    `layout` TEXT COMMENT '布局配置(JSON)',
    `schedule` VARCHAR(50) COMMENT '定时表达式',
    `recipients` TEXT COMMENT '接收人(JSON)',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_report_type` (`report_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='高级报表定义表';

-- 报表生成历史表
CREATE TABLE IF NOT EXISTS `net_report_history` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '历史ID',
    `report_id` INT COMMENT '报表ID',
    `report_name` VARCHAR(100) COMMENT '报表名称',
    `report_type` VARCHAR(30) COMMENT '报表类型',
    `generate_params` TEXT COMMENT '生成参数(JSON)',
    `result_summary` TEXT COMMENT '结果摘要(JSON)',
    `file_path` VARCHAR(500) COMMENT '文件路径',
    `file_format` VARCHAR(20) COMMENT '文件格式',
    `file_size` BIGINT COMMENT '文件大小',
    `status` VARCHAR(20) DEFAULT 'generated' COMMENT '状态',
    `generate_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '生成时间',
    `generate_by` VARCHAR(64) COMMENT '生成者',
    INDEX `idx_report` (`report_id`),
    INDEX `idx_generate_time` (`generate_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='报表生成历史表';

-- 插入默认应用识别
INSERT INTO `net_application` (`name`, `category`, `protocol`, `port_range`, `risk_level`, `description`) VALUES
('HTTP', 'business', 'tcp', '80', 'low', 'Web浏览'),
('HTTPS', 'business', 'tcp', '443', 'low', '安全Web浏览'),
('SSH', 'business', 'tcp', '22', 'low', '安全远程登录'),
('FTP', 'business', 'tcp', '20-21', 'medium', '文件传输'),
('SMTP', 'business', 'tcp', '25', 'low', '邮件发送'),
('DNS', 'business', 'udp', '53', 'low', '域名解析'),
('RDP', 'business', 'tcp', '3389', 'medium', '远程桌面'),
('MySQL', 'business', 'tcp', '3306', 'medium', 'MySQL数据库'),
('Redis', 'business', 'tcp', '6379', 'medium', 'Redis缓存'),
('WeChat', 'social', 'tcp', '443,8080', 'low', '微信'),
('QQ', 'social', 'tcp', '80,443', 'low', 'QQ'),
('YouTube', 'streaming', 'tcp', '443', 'low', 'YouTube视频'),
('Netflix', 'streaming', 'tcp', '443', 'low', 'Netflix视频'),
('BitTorrent', 'p2p', 'tcp/udp', '6881-6889', 'high', 'BT下载'),
('TeamViewer', 'remote', 'tcp', '5938', 'medium', 'TeamViewer远程'),
('Zoom', 'streaming', 'tcp/udp', '8801-8810', 'low', 'Zoom会议');

-- 插入默认测试用例
INSERT INTO `net_test_case` (`name`, `test_type`, `category`, `test_steps`, `expected_result`, `timeout_seconds`) VALUES
('Ping连通性测试', 'connectivity', '基础测试', '[{"type":"ping","params":{"count":5,"timeout":2}}]', '{"loss_rate":0,"avg_latency_ms":"<10"}', 30),
('SSH登录测试', 'connectivity', '基础测试', '[{"type":"ssh_connect","params":{"timeout":10}}]', '{"status":"connected"}', 30),
('接口状态检查', 'config', '接口测试', '[{"type":"command","command":"display interface brief"}]', '{"all_interfaces":"up"}', 60),
('CPU使用率检查', 'performance', '性能测试', '[{"type":"snmp_query","oid":"cpu_usage"}]', '{"cpu_usage":"<80"}', 30),
('内存使用率检查', 'performance', '性能测试', '[{"type":"snmp_query","oid":"memory_usage"}]', '{"memory_usage":"<80"}', 30),
('SNMP安全检查', 'security', '安全测试', '[{"type":"command","command":"display current-configuration | include snmp"}]', '{"no_default_community":true}', 60),
('Telnet服务检查', 'security', '安全测试', '[{"type":"command","command":"display current-configuration | include telnet"}]', '{"telnet_disabled":true}', 60),
('STP配置检查', 'config', '协议测试', '[{"type":"command","command":"display stp brief"}]', '{"stp_enabled":true}', 60),
('路由表检查', 'config', '路由测试', '[{"type":"command","command":"display ip routing-table"}]', '{"routes_exist":true}', 60),
('VLAN配置检查', 'config', 'VLAN测试', '[{"type":"command","command":"display vlan"}]', '{"vlans_configured":true}', 60);

-- 插入默认文档模板
INSERT INTO `net_doc_template` (`name`, `doc_type`, `content_template`, `variables`, `output_format`) VALUES
('网络拓扑文档', 'network_diagram', '# {{network_name}} 网络拓扑文档\n\n## 1. 概述\n{{description}}\n\n## 2. 网络架构\n{{architecture}}\n\n## 3. 设备清单\n{{device_list}}\n\n## 4. IP地址规划\n{{ip_plan}}\n\n## 5. VLAN规划\n{{vlan_plan}}\n\n## 6. 路由设计\n{{routing_design}}', '["network_name","description","architecture","device_list","ip_plan","vlan_plan","routing_design"]', 'markdown'),
('设备配置文档', 'config_doc', '# {{device_name}} 配置文档\n\n## 1. 基本信息\n- 设备名称: {{device_name}}\n- 管理IP: {{management_ip}}\n- 设备型号: {{model}}\n\n## 2. 接口配置\n{{interface_config}}\n\n## 3. VLAN配置\n{{vlan_config}}\n\n## 4. 路由配置\n{{routing_config}}\n\n## 5. 安全配置\n{{security_config}}\n\n## 6. SNMP配置\n{{snmp_config}}', '["device_name","management_ip","model","interface_config","vlan_config","routing_config","security_config","snmp_config"]', 'markdown'),
('运维操作手册', 'procedure', '# {{procedure_name}}\n\n## 1. 目的\n{{purpose}}\n\n## 2. 适用范围\n{{scope}}\n\n## 3. 前提条件\n{{prerequisites}}\n\n## 4. 操作步骤\n{{steps}}\n\n## 5. 验证方法\n{{verification}}\n\n## 6. 回滚方案\n{{rollback}}\n\n## 7. 注意事项\n{{notes}}', '["procedure_name","purpose","scope","prerequisites","steps","verification","rollback","notes"]', 'markdown'),
('网络评估报告', 'assessment', '# {{assessment_name}} 评估报告\n\n## 1. 评估概述\n{{overview}}\n\n## 2. 网络现状\n{{current_state}}\n\n## 3. 问题发现\n{{findings}}\n\n## 4. 风险评估\n{{risk_assessment}}\n\n## 5. 改进建议\n{{recommendations}}\n\n## 6. 实施计划\n{{implementation_plan}}', '["assessment_name","overview","current_state","findings","risk_assessment","recommendations","implementation_plan"]', 'markdown');

-- 插入默认高级报表
INSERT INTO `net_advanced_report` (`name`, `report_type`, `data_sources`, `metrics`, `chart_config`) VALUES
('网络健康总览', 'executive', '["net_health_score","net_alert","net_device"]', '["health_score","alert_count","device_availability"]', '{"charts":[{"type":"gauge","metric":"health_score"},{"type":"bar","metric":"alert_by_level"},{"type":"pie","metric":"device_status"}]}'),
('带宽利用率分析', 'technical', '["net_port_traffic","net_bandwidth_report"]', '["bandwidth_usage","top_talkers","traffic_trend"]', '{"charts":[{"type":"line","metric":"bandwidth_trend"},{"type":"bar","metric":"top_interfaces"},{"type":"pie","metric":"traffic_by_protocol"}]}'),
('安全合规报告', 'compliance', '["net_compliance_result","net_vulnerability","net_security_policy"]', '["compliance_rate","vuln_count","policy_violations"]', '{"charts":[{"type":"gauge","metric":"compliance_rate"},{"type":"bar","metric":"vuln_by_severity"},{"type":"table","metric":"failed_checks"}]}'),
('容量规划报告', 'capacity', '["net_capacity_plan","net_performance_data"]', '["resource_usage","growth_trend","forecast"]', '{"charts":[{"type":"line","metric":"usage_trend"},{"type":"bar","metric":"resource_utilization"},{"type":"table","metric":"capacity_alerts"}]}'),
('安全态势报告', 'security', '["net_security_scan","net_vulnerability","net_alert","net_audit_trail"]', '["security_score","vuln_trend","attack_attempts"]', '{"charts":[{"type":"gauge","metric":"security_score"},{"type":"line","metric":"vuln_trend"},{"type":"bar","metric":"threat_types"}]}');
