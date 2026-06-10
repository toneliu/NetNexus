SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 网络策略表
CREATE TABLE IF NOT EXISTS `net_security_policy` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '策略ID',
    `name` VARCHAR(100) NOT NULL COMMENT '策略名称',
    `policy_type` VARCHAR(30) NOT NULL COMMENT '策略类型: firewall, acl, nat, qos, routing, zone',
    `priority` INT DEFAULT 0 COMMENT '优先级',
    `source_zone` VARCHAR(100) COMMENT '源区域',
    `dest_zone` VARCHAR(100) COMMENT '目的区域',
    `source_address` TEXT COMMENT '源地址(JSON)',
    `dest_address` TEXT COMMENT '目的地址(JSON)',
    `service` TEXT COMMENT '服务(JSON)',
    `action` VARCHAR(20) NOT NULL COMMENT '动作: allow, deny, reject, log',
    `schedule` VARCHAR(100) COMMENT '时间计划',
    `logging` BOOLEAN DEFAULT FALSE COMMENT '是否记录日志',
    `description` TEXT COMMENT '描述',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, inactive, draft',
    `hit_count` BIGINT DEFAULT 0 COMMENT '命中次数',
    `last_hit_time` DATETIME COMMENT '最后命中时间',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_policy_type` (`policy_type`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络策略表';

-- 策略组表
CREATE TABLE IF NOT EXISTS `net_policy_group` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '策略组ID',
    `name` VARCHAR(100) NOT NULL COMMENT '策略组名称',
    `description` TEXT COMMENT '描述',
    `policy_count` INT DEFAULT 0 COMMENT '策略数量',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='策略组表';

-- 策略组关联表
CREATE TABLE IF NOT EXISTS `net_policy_group_rel` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    `group_id` INT NOT NULL COMMENT '策略组ID',
    `policy_id` INT NOT NULL COMMENT '策略ID',
    `sort_order` INT DEFAULT 0 COMMENT '排序',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    UNIQUE KEY `uk_group_policy` (`group_id`, `policy_id`),
    FOREIGN KEY (`group_id`) REFERENCES `net_policy_group`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`policy_id`) REFERENCES `net_security_policy`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='策略组关联表';

-- 配置合规规则表
CREATE TABLE IF NOT EXISTS `net_compliance_policy` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '规则ID',
    `name` VARCHAR(100) NOT NULL COMMENT '规则名称',
    `category` VARCHAR(50) NOT NULL COMMENT '分类: security, configuration, protocol, access, logging',
    `severity` VARCHAR(20) DEFAULT 'medium' COMMENT '严重程度',
    `check_type` VARCHAR(30) NOT NULL COMMENT '检查类型: command_output, config_match, snmp_query, api_check',
    `check_command` TEXT COMMENT '检查命令',
    `expected_result` TEXT COMMENT '期望结果',
    `match_pattern` TEXT COMMENT '匹配模式(正则)',
    `remediation` TEXT COMMENT '修复建议',
    `auto_remediate` BOOLEAN DEFAULT FALSE COMMENT '是否自动修复',
    `remediation_command` TEXT COMMENT '修复命令',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_category` (`category`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置合规规则表';

-- 合规检查任务表
CREATE TABLE IF NOT EXISTS `net_compliance_task` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '任务ID',
    `name` VARCHAR(100) NOT NULL COMMENT '任务名称',
    `task_type` VARCHAR(20) NOT NULL COMMENT '任务类型: single, batch, scheduled',
    `device_ids` TEXT COMMENT '设备ID列表(JSON)',
    `rule_ids` TEXT COMMENT '规则ID列表(JSON)',
    `schedule_cron` VARCHAR(50) COMMENT '定时表达式',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, running, completed, failed',
    `total_checks` INT DEFAULT 0 COMMENT '总检查数',
    `passed_count` INT DEFAULT 0 COMMENT '通过数',
    `failed_count` INT DEFAULT 0 COMMENT '失败数',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='合规检查任务表';

-- 合规检查结果表
CREATE TABLE IF NOT EXISTS `net_compliance_result` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '结果ID',
    `task_id` INT COMMENT '任务ID',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `rule_id` INT COMMENT '规则ID',
    `rule_name` VARCHAR(100) COMMENT '规则名称',
    `check_result` VARCHAR(20) NOT NULL COMMENT '检查结果: pass, fail, error',
    `actual_value` TEXT COMMENT '实际值',
    `expected_value` TEXT COMMENT '期望值',
    `remediation_applied` BOOLEAN DEFAULT FALSE COMMENT '是否已修复',
    `remediation_result` TEXT COMMENT '修复结果',
    `check_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '检查时间',
    INDEX `idx_task` (`task_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_check_result` (`check_result`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='合规检查结果表';

-- IP生命周期表
CREATE TABLE IF NOT EXISTS `net_ip_lifecycle` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '生命周期ID',
    `ip_address` VARCHAR(50) NOT NULL COMMENT 'IP地址',
    `mac_address` VARCHAR(50) COMMENT 'MAC地址',
    `hostname` VARCHAR(100) COMMENT '主机名',
    `lifecycle_stage` VARCHAR(20) NOT NULL COMMENT '生命周期阶段: reserved, allocated, active, inactive, released',
    `assignment_type` VARCHAR(20) COMMENT '分配类型: static, dynamic, reserved',
    `assigned_to` VARCHAR(100) COMMENT '分配给',
    `department` VARCHAR(100) COMMENT '部门',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `subnet_id` INT COMMENT '子网ID',
    `vlan_id` INT COMMENT 'VLAN ID',
    `first_seen` DATETIME COMMENT '首次发现',
    `last_seen` DATETIME COMMENT '最后发现',
    `lease_start` DATETIME COMMENT '租约开始',
    `lease_end` DATETIME COMMENT '租约结束',
    `dns_record` VARCHAR(200) COMMENT 'DNS记录',
    `description` TEXT COMMENT '描述',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY `uk_ip` (`ip_address`),
    INDEX `idx_lifecycle_stage` (`lifecycle_stage`),
    INDEX `idx_mac` (`mac_address`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='IP生命周期表';

-- IP历史记录表
CREATE TABLE IF NOT EXISTS `net_ip_history` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '历史ID',
    `ip_address` VARCHAR(50) NOT NULL COMMENT 'IP地址',
    `event_type` VARCHAR(30) NOT NULL COMMENT '事件类型: assign, release, discover, conflict, change',
    `old_value` TEXT COMMENT '原值',
    `new_value` TEXT COMMENT '新值',
    `event_detail` TEXT COMMENT '事件详情',
    `operator` VARCHAR(64) COMMENT '操作人',
    `event_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '事件时间',
    INDEX `idx_ip` (`ip_address`),
    INDEX `idx_event_time` (`event_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='IP历史记录表';

-- 自动化编排任务表
CREATE TABLE IF NOT EXISTS `net_orchestration` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '编排ID',
    `name` VARCHAR(100) NOT NULL COMMENT '编排名称',
    `description` TEXT COMMENT '描述',
    `category` VARCHAR(30) COMMENT '分类: provisioning, maintenance, troubleshooting, migration',
    `workflow_steps` LONGTEXT NOT NULL COMMENT '工作流步骤(JSON)',
    `input_schema` TEXT COMMENT '输入参数定义(JSON)',
    `output_schema` TEXT COMMENT '输出定义(JSON)',
    `timeout_seconds` INT DEFAULT 3600 COMMENT '超时时间(秒)',
    `retry_count` INT DEFAULT 0 COMMENT '重试次数',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `version` INT DEFAULT 1 COMMENT '版本号',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_category` (`category`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='自动化编排任务表';

-- 编排执行记录表
CREATE TABLE IF NOT EXISTS `net_orchestration_run` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '执行ID',
    `orchestration_id` INT NOT NULL COMMENT '编排ID',
    `run_name` VARCHAR(100) COMMENT '执行名称',
    `input_data` TEXT COMMENT '输入数据(JSON)',
    `output_data` TEXT COMMENT '输出数据(JSON)',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, running, completed, failed, cancelled',
    `current_step` INT DEFAULT 0 COMMENT '当前步骤',
    `total_steps` INT COMMENT '总步骤数',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `error_msg` TEXT COMMENT '错误信息',
    `execute_by` VARCHAR(64) COMMENT '执行人',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_orchestration` (`orchestration_id`),
    INDEX `idx_status` (`status`),
    FOREIGN KEY (`orchestration_id`) REFERENCES `net_orchestration`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='编排执行记录表';

-- 编排步骤执行详情表
CREATE TABLE IF NOT EXISTS `net_orchestration_step_run` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '详情ID',
    `run_id` INT NOT NULL COMMENT '执行ID',
    `step_index` INT NOT NULL COMMENT '步骤序号',
    `step_name` VARCHAR(100) COMMENT '步骤名称',
    `step_type` VARCHAR(30) COMMENT '步骤类型',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态',
    `input_data` TEXT COMMENT '输入数据',
    `output_data` TEXT COMMENT '输出数据',
    `error_msg` TEXT COMMENT '错误信息',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(毫秒)',
    INDEX `idx_run` (`run_id`),
    FOREIGN KEY (`run_id`) REFERENCES `net_orchestration_run`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='编排步骤执行详情表';

-- 插入默认安全策略
INSERT INTO `net_security_policy` (`name`, `policy_type`, `priority`, `source_zone`, `dest_zone`, `source_address`, `dest_address`, `service`, `action`, `logging`, `description`) VALUES
('允许办公区访问互联网', 'firewall', 10, 'trust', 'untrust', '["192.168.3.0/24"]', '["any"]', '["any"]', 'allow', TRUE, '允许办公区用户访问互联网'),
('拒绝访客访问服务器区', 'firewall', 20, 'guest', 'server', '["any"]', '["any"]', '["any"]', 'deny', TRUE, '禁止访客网络访问服务器区'),
('允许服务器区对外提供服务', 'firewall', 30, 'server', 'untrust', '["192.168.2.10"]', '["any"]', '["tcp/80","tcp/443"]', 'allow', TRUE, '允许Web服务器对外提供HTTP/HTTPS服务'),
('允许管理区访问所有设备', 'firewall', 5, 'manage', 'any', '["192.168.1.0/24"]', '["any"]', '["tcp/22","tcp/23","tcp/161"]', 'allow', TRUE, '允许管理网段SSH/Telnet/SNMP访问所有设备'),
('拒绝所有其他流量', 'firewall', 100, 'any', 'any', '["any"]', '["any"]', '["any"]', 'deny', TRUE, '默认拒绝所有流量');

-- 插入默认合规规则
INSERT INTO `net_compliance_policy` (`name`, `category`, `severity`, `check_type`, `check_command`, `expected_result`, `remediation`, `auto_remediate`) VALUES
('SNMP Community强度', 'security', 'high', 'command_output', 'display current-configuration | include snmp-agent community', NULL, '修改SNMP Community为强密码', FALSE),
('启用SSH禁用Telnet', 'security', 'high', 'command_output', 'display current-configuration | include telnet', NULL, '启用SSH，禁用Telnet', FALSE),
('密码复杂度策略', 'security', 'high', 'command_output', 'display current-configuration | include password', NULL, '配置密码复杂度策略', FALSE),
('启用日志服务器', 'logging', 'medium', 'command_output', 'display current-configuration | include info-center loghost', 'info-center loghost', '配置日志服务器', FALSE),
('配置NTP服务器', 'configuration', 'medium', 'command_output', 'display current-configuration | include ntp-service', 'ntp-service', '配置NTP服务器保证时间同步', FALSE),
('启用STP保护', 'protocol', 'medium', 'command_output', 'display stp | include Protection', NULL, '启用BPDU保护和根保护', FALSE),
('接口安全配置', 'access', 'high', 'command_output', 'display port-security', NULL, '启用端口安全防止MAC泛洪', FALSE),
('ACL配置完整性', 'access', 'medium', 'command_output', 'display acl all', NULL, '根据安全策略完善ACL配置', FALSE),
('VLAN划分合理性', 'configuration', 'low', 'command_output', 'display vlan', NULL, '检查VLAN划分是否合理', FALSE),
('路由协议安全', 'security', 'high', 'command_output', 'display current-configuration | include ospf', NULL, '配置OSPF认证', FALSE);

-- 插入默认策略组
INSERT INTO `net_policy_group` (`name`, `description`, `policy_count`) VALUES
('办公网络安全策略', '办公网络相关的安全策略', 2),
('服务器区安全策略', '服务器区的安全策略', 2),
('管理区安全策略', '管理区的安全策略', 1);

-- 插入默认自动化编排
INSERT INTO `net_orchestration` (`name`, `description`, `category`, `workflow_steps`, `input_schema`, `timeout_seconds`) VALUES
('新设备上线流程', '新设备接入网络的标准化配置流程', 'provisioning', '[{"name":"设备发现","type":"discovery","config":{"scan_type":"ping"}},{"name":"基本信息收集","type":"snmp_query","config":{"oids":["sysName","sysDescr"]}},{"name":"备份初始配置","type":"backup_config","config":{}},{"name":"应用基础配置","type":"apply_config","config":{"template":"basic"}},{"name":"配置SNMP","type":"send_command","config":{"commands":["snmp-agent community read {{community}}"]}},{"name":"配置NTP","type":"send_command","config":{"commands":["ntp-service unicast-server {{ntp_server}}"]}},{"name":"保存配置","type":"send_command","config":{"commands":["save"]}},{"name":"验证连通性","type":"ping_test","config":{}}]', '{"device_ip":"string","community":"string","ntp_server":"string"}', 1800),
('设备健康检查', '全面检查设备健康状态', 'maintenance', '[{"name":"检查CPU","type":"snmp_query","config":{"metric":"cpu"}},{"name":"检查内存","type":"snmp_query","config":{"metric":"memory"}},{"name":"检查接口状态","type":"send_command","config":{"commands":["display interface brief"]}},{"name":"检查温度","type":"snmp_query","config":{"metric":"temperature"}},{"name":"检查风扇","type":"send_command","config":{"commands":["display fan"]}},{"name":"检查电源","type":"send_command","config":{"commands":["display power"]}},{"name":"备份配置","type":"backup_config","config":{}},{"name":"生成报告","type":"generate_report","config":{}}]', '{"device_id":"number"}', 600),
('故障自动排查', '设备故障时自动排查', 'troubleshooting', '[{"name":"Ping测试","type":"ping_test","config":{}},{"name":"检查接口状态","type":"send_command","config":{"commands":["display interface brief"]}},{"name":"检查路由表","type":"send_command","config":{"commands":["display ip routing-table"]}},{"name":"检查ARP表","type":"send_command","config":{"commands":["display arp"]}},{"name":"检查MAC表","type":"send_command","config":{"commands":["display mac-address"]}},{"name":"检查日志","type":"send_command","config":{"commands":["display logbuffer size 50"]}}]', '{"device_id":"number","issue_description":"string"}', 300);

-- 插入默认IP生命周期记录
INSERT INTO `net_ip_lifecycle` (`ip_address`, `mac_address`, `hostname`, `lifecycle_stage`, `assignment_type`, `assigned_to`, `department`, `first_seen`, `last_seen`) VALUES
('192.168.1.1', '00:1a:2b:3c:4d:5e', 'Core-SW-01', 'active', 'static', '网络管理员', 'IT部', '2024-01-01 00:00:00', '2026-06-11 00:00:00'),
('192.168.1.2', '00:1a:2b:3c:4d:5f', 'Agg-SW-01', 'active', 'static', '网络管理员', 'IT部', '2024-01-01 00:00:00', '2026-06-11 00:00:00'),
('192.168.2.10', '00:0c:29:12:34:56', 'Web-Server-01', 'active', 'static', '张三', '开发部', '2024-03-15 00:00:00', '2026-06-11 00:00:00'),
('192.168.3.100', '00:0c:29:78:9a:bc', 'PC-ZhangSan', 'active', 'dynamic', '张三', '市场部', '2026-06-10 09:00:00', '2026-06-11 08:30:00'),
('192.168.4.50', NULL, NULL, 'reserved', 'reserved', NULL, NULL, NULL, NULL);
