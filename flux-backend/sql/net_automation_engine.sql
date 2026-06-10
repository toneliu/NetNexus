SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 自动化脚本引擎表
CREATE TABLE IF NOT EXISTS `net_automation_engine` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '引擎ID',
    `name` VARCHAR(100) NOT NULL COMMENT '引擎名称',
    `engine_type` VARCHAR(20) NOT NULL COMMENT '引擎类型: python, ansible, netmiko, napalm',
    `version` VARCHAR(20) COMMENT '引擎版本',
    `config` TEXT COMMENT '引擎配置(JSON)',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='自动化脚本引擎表';

-- 自动化任务表
CREATE TABLE IF NOT EXISTS `net_automation_task` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '任务ID',
    `name` VARCHAR(100) NOT NULL COMMENT '任务名称',
    `task_type` VARCHAR(30) NOT NULL COMMENT '任务类型: script, playbook, workflow',
    `engine_id` INT COMMENT '引擎ID',
    `script_content` LONGTEXT COMMENT '脚本内容',
    `parameters` TEXT COMMENT '参数定义(JSON)',
    `device_filter` TEXT COMMENT '设备筛选条件(JSON)',
    `schedule` VARCHAR(50) COMMENT '定时表达式',
    `timeout_seconds` INT DEFAULT 300 COMMENT '超时时间',
    `retry_count` INT DEFAULT 0 COMMENT '重试次数',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_task_type` (`task_type`),
    FOREIGN KEY (`engine_id`) REFERENCES `net_automation_engine`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='自动化任务表';

-- 自动化执行记录表
CREATE TABLE IF NOT EXISTS `net_automation_execution` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '执行ID',
    `task_id` INT COMMENT '任务ID',
    `task_name` VARCHAR(100) COMMENT '任务名称',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `status` VARCHAR(20) DEFAULT 'running' COMMENT '状态: running, success, failed, timeout',
    `input_params` TEXT COMMENT '输入参数(JSON)',
    `output` LONGTEXT COMMENT '执行输出',
    `error_msg` TEXT COMMENT '错误信息',
    `start_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `execute_by` VARCHAR(64) COMMENT '执行人',
    INDEX `idx_task` (`task_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_status` (`status`),
    FOREIGN KEY (`task_id`) REFERENCES `net_automation_task`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='自动化执行记录表';

-- 设备配置模板表
CREATE TABLE IF NOT EXISTS `net_device_config_template` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '模板ID',
    `name` VARCHAR(100) NOT NULL COMMENT '模板名称',
    `vendor` VARCHAR(50) COMMENT '厂商',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `template_type` VARCHAR(30) NOT NULL COMMENT '模板类型: full, partial, snippet',
    `config_content` LONGTEXT NOT NULL COMMENT '配置内容',
    `variables` TEXT COMMENT '变量定义(JSON)',
    `description` TEXT COMMENT '描述',
    `version` INT DEFAULT 1 COMMENT '版本号',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_vendor` (`vendor`),
    INDEX `idx_template_type` (`template_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备配置模板表';

-- 配置部署记录表
CREATE TABLE IF NOT EXISTS `net_config_deployment` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '部署ID',
    `template_id` INT COMMENT '模板ID',
    `template_name` VARCHAR(100) COMMENT '模板名称',
    `device_ids` TEXT COMMENT '设备ID列表(JSON)',
    `device_count` INT DEFAULT 0 COMMENT '设备数量',
    `success_count` INT DEFAULT 0 COMMENT '成功数量',
    `failed_count` INT DEFAULT 0 COMMENT '失败数量',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, deploying, completed, failed',
    `deploy_config` TEXT COMMENT '部署配置(JSON)',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_template` (`template_id`),
    INDEX `idx_status` (`status`),
    FOREIGN KEY (`template_id`) REFERENCES `net_device_config_template`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置部署记录表';

-- 部署详情表
CREATE TABLE IF NOT EXISTS `net_config_deployment_detail` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '详情ID',
    `deployment_id` INT NOT NULL COMMENT '部署ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, deploying, success, failed',
    `config_applied` TEXT COMMENT '应用的配置',
    `output` TEXT COMMENT '执行输出',
    `error_msg` TEXT COMMENT '错误信息',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    INDEX `idx_deployment` (`deployment_id`),
    INDEX `idx_device` (`device_id`),
    FOREIGN KEY (`deployment_id`) REFERENCES `net_config_deployment`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='部署详情表';

-- 性能报告模板表
CREATE TABLE IF NOT EXISTS `net_performance_report_template` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '模板ID',
    `name` VARCHAR(100) NOT NULL COMMENT '模板名称',
    `report_type` VARCHAR(30) NOT NULL COMMENT '报告类型: daily, weekly, monthly, custom',
    `metrics` TEXT COMMENT '包含指标(JSON)',
    `sections` TEXT COMMENT '报告段落(JSON)',
    `chart_types` TEXT COMMENT '图表类型(JSON)',
    `output_format` VARCHAR(20) DEFAULT 'pdf' COMMENT '输出格式',
    `schedule` VARCHAR(50) COMMENT '定时表达式',
    `recipients` TEXT COMMENT '接收人(JSON)',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_report_type` (`report_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='性能报告模板表';

-- 性能报告记录表
CREATE TABLE IF NOT EXISTS `net_performance_report` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '报告ID',
    `template_id` INT COMMENT '模板ID',
    `report_name` VARCHAR(200) NOT NULL COMMENT '报告名称',
    `report_type` VARCHAR(30) COMMENT '报告类型',
    `report_period_start` DATE COMMENT '报告期开始',
    `report_period_end` DATE COMMENT '报告期结束',
    `content` LONGTEXT COMMENT '报告内容',
    `summary` TEXT COMMENT '报告摘要',
    `file_path` VARCHAR(500) COMMENT '文件路径',
    `file_size` BIGINT COMMENT '文件大小',
    `status` VARCHAR(20) DEFAULT 'generated' COMMENT '状态',
    `generate_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '生成时间',
    `generate_by` VARCHAR(64) COMMENT '生成者',
    INDEX `idx_template` (`template_id`),
    INDEX `idx_generate_time` (`generate_time`),
    FOREIGN KEY (`template_id`) REFERENCES `net_performance_report_template`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='性能报告记录表';

-- 固件升级任务表
CREATE TABLE IF NOT EXISTS `net_firmware_upgrade_task` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '任务ID',
    `name` VARCHAR(100) NOT NULL COMMENT '任务名称',
    `firmware_id` INT COMMENT '固件ID',
    `firmware_version` VARCHAR(50) COMMENT '固件版本',
    `device_ids` TEXT COMMENT '设备ID列表(JSON)',
    `device_count` INT DEFAULT 0 COMMENT '设备数量',
    `upgrade_strategy` VARCHAR(20) DEFAULT 'sequential' COMMENT '升级策略: sequential, parallel, rolling',
    `pre_check` BOOLEAN DEFAULT TRUE COMMENT '是否预检查',
    `auto_rollback` BOOLEAN DEFAULT TRUE COMMENT '是否自动回滚',
    `rollback_timeout` INT DEFAULT 300 COMMENT '回滚超时(秒)',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, pre_checking, upgrading, completed, failed, rolled_back',
    `success_count` INT DEFAULT 0 COMMENT '成功数量',
    `failed_count` INT DEFAULT 0 COMMENT '失败数量',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='固件升级任务表';

-- 固件升级详情表
CREATE TABLE IF NOT EXISTS `net_firmware_upgrade_detail` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '详情ID',
    `task_id` INT NOT NULL COMMENT '任务ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `current_version` VARCHAR(50) COMMENT '当前版本',
    `target_version` VARCHAR(50) COMMENT '目标版本',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, pre_check, uploading, upgrading, verifying, success, failed, rolled_back',
    `progress` INT DEFAULT 0 COMMENT '进度(0-100)',
    `pre_check_result` TEXT COMMENT '预检查结果(JSON)',
    `upgrade_output` TEXT COMMENT '升级输出',
    `error_msg` TEXT COMMENT '错误信息',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    INDEX `idx_task` (`task_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_status` (`status`),
    FOREIGN KEY (`task_id`) REFERENCES `net_firmware_upgrade_task`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='固件升级详情表';

-- 安全审计规则表
CREATE TABLE IF NOT EXISTS `net_security_audit_rule` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '规则ID',
    `name` VARCHAR(100) NOT NULL COMMENT '规则名称',
    `category` VARCHAR(30) NOT NULL COMMENT '类别: access, authentication, encryption, logging, protocol',
    `severity` VARCHAR(20) DEFAULT 'medium' COMMENT '严重程度',
    `check_type` VARCHAR(20) NOT NULL COMMENT '检查类型: config, snmp, command',
    `check_content` TEXT COMMENT '检查内容',
    `expected_result` TEXT COMMENT '期望结果',
    `remediation` TEXT COMMENT '修复建议',
    `compliance_standard` VARCHAR(50) COMMENT '合规标准: iso27001, pci-dss, hipaa, custom',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_category` (`category`),
    INDEX `idx_compliance_standard` (`compliance_standard`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='安全审计规则表';

-- 安全审计任务表
CREATE TABLE IF NOT EXISTS `net_security_audit_task` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '任务ID',
    `name` VARCHAR(100) NOT NULL COMMENT '任务名称',
    `audit_type` VARCHAR(20) NOT NULL COMMENT '审计类型: full, quick, custom',
    `device_ids` TEXT COMMENT '设备ID列表(JSON)',
    `rule_ids` TEXT COMMENT '规则ID列表(JSON)',
    `compliance_standard` VARCHAR(50) COMMENT '合规标准',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, auditing, completed, failed',
    `total_checks` INT DEFAULT 0 COMMENT '总检查数',
    `passed_count` INT DEFAULT 0 COMMENT '通过数',
    `failed_count` INT DEFAULT 0 COMMENT '失败数',
    `compliance_score` DECIMAL(5,2) COMMENT '合规分数',
    `risk_level` VARCHAR(20) COMMENT '风险等级',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_audit_type` (`audit_type`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='安全审计任务表';

-- 安全审计结果表
CREATE TABLE IF NOT EXISTS `net_security_audit_result` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '结果ID',
    `task_id` INT NOT NULL COMMENT '任务ID',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `rule_id` INT COMMENT '规则ID',
    `rule_name` VARCHAR(100) COMMENT '规则名称',
    `category` VARCHAR(30) COMMENT '类别',
    `severity` VARCHAR(20) COMMENT '严重程度',
    `check_result` VARCHAR(20) NOT NULL COMMENT '检查结果: pass, fail, error',
    `actual_value` TEXT COMMENT '实际值',
    `expected_value` TEXT COMMENT '期望值',
    `evidence` TEXT COMMENT '证据',
    `remediation` TEXT COMMENT '修复建议',
    `check_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '检查时间',
    INDEX `idx_task` (`task_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_check_result` (`check_result`),
    FOREIGN KEY (`task_id`) REFERENCES `net_security_audit_task`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='安全审计结果表';

-- 网络基线配置表
CREATE TABLE IF NOT EXISTS `net_network_baseline` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '基线ID',
    `name` VARCHAR(100) NOT NULL COMMENT '基线名称',
    `baseline_type` VARCHAR(30) NOT NULL COMMENT '基线类型: security, performance, configuration',
    `vendor` VARCHAR(50) COMMENT '厂商',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `rules` TEXT NOT NULL COMMENT '基线规则(JSON)',
    `description` TEXT COMMENT '描述',
    `version` INT DEFAULT 1 COMMENT '版本号',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_baseline_type` (`baseline_type`),
    INDEX `idx_vendor` (`vendor`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络基线配置表';

-- 基线检查记录表
CREATE TABLE IF NOT EXISTS `net_baseline_check` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '检查ID',
    `baseline_id` INT NOT NULL COMMENT '基线ID',
    `baseline_name` VARCHAR(100) COMMENT '基线名称',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `total_rules` INT DEFAULT 0 COMMENT '总规则数',
    `compliant_count` INT DEFAULT 0 COMMENT '合规数',
    `non_compliant_count` INT DEFAULT 0 COMMENT '不合规数',
    `compliance_rate` DECIMAL(5,2) COMMENT '合规率(%)',
    `check_result` TEXT COMMENT '检查结果(JSON)',
    `check_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '检查时间',
    `check_by` VARCHAR(64) COMMENT '检查者',
    INDEX `idx_baseline` (`baseline_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_check_time` (`check_time`),
    FOREIGN KEY (`baseline_id`) REFERENCES `net_network_baseline`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='基线检查记录表';

-- 插入默认自动化引擎
INSERT INTO `net_automation_engine` (`name`, `engine_type`, `version`, `config`) VALUES
('Python脚本引擎', 'python', '3.11', '{"timeout":300,"max_memory":"512m"}'),
('Ansible引擎', 'ansible', '2.9', '{"forks":10,"timeout":300}'),
('Netmiko引擎', 'netmiko', '4.0', '{"timeout":30,"conn_timeout":10}'),
('NAPALM引擎', 'napalm', '4.0', '{"timeout":60}');

-- 插入默认自动化任务
INSERT INTO `net_automation_task` (`name`, `task_type`, `engine_id`, `script_content`, `parameters`, `timeout_seconds`) VALUES
('批量备份配置', 'script', 1, 'import netmiko\nimport json\n\ndef backup_config(devices, username, password):\n    results = []\n    for device in devices:\n        try:\n            conn = netmiko.ConnectHandler(\n                device_type=device["device_type"],\n                ip=device["ip"],\n                username=username,\n                password=password\n            )\n            config = conn.send_command("display current-configuration")\n            conn.disconnect()\n            results.append({"device": device["ip"], "status": "success", "config": config})\n        except Exception as e:\n            results.append({"device": device["ip"], "status": "failed", "error": str(e)})\n    return results', '[{"name":"devices","type":"json","required":true},{"name":"username","type":"string","required":true},{"name":"password","type":"string","required":true}]', 600),
('批量检查设备状态', 'script', 1, 'import ping3\nimport json\n\ndef check_status(devices):\n    results = []\n    for device in devices:\n        try:\n            response_time = ping3.ping(device["ip"], timeout=2)\n            results.append({"device": device["ip"], "status": "online" if response_time else "offline", "latency": response_time})\n        except:\n            results.append({"device": device["ip"], "status": "error"})\n    return results', '[{"name":"devices","type":"json","required":true}]', 120),
('批量配置VLAN', 'script', 2, '---\n- name: Configure VLANs\n  hosts: all\n  gather_facts: no\n  tasks:\n    - name: Create VLAN\n      ios_vlans:\n        config:\n          - vlan_id: "{{ vlan_id }}"\n            name: "{{ vlan_name }}"\n        state: merged', '[{"name":"vlan_id","type":"number","required":true},{"name":"vlan_name","type":"string","required":true}]', 300);

-- 插入默认设备配置模板
INSERT INTO `net_device_config_template` (`name`, `vendor`, `device_type`, `template_type`, `config_content`, `variables`, `description`) VALUES
('华为交换机基础配置', 'Huawei', 'switch', 'full', '# 基础配置\nsysname {{ hostname }}\n\n# 管理VLAN\nvlan 10\n name Management\ninterface Vlanif10\n ip address {{ management_ip }} {{ subnet_mask }}\n\n# SNMP配置\nsnmp-agent\nsnmp-agent community read {{ snmp_community }}\nsnmp-agent sys-info version v2c\n\n# NTP配置\nntp-service unicast-server {{ ntp_server }}\n\n# 日志配置\ninfo-center loghost {{ syslog_server }}\n\n# SSH配置\nstelnet server enable\n\n# 保存配置\nsave', '[{"name":"hostname","label":"主机名","type":"text","required":true},{"name":"management_ip","label":"管理IP","type":"ip","required":true},{"name":"subnet_mask","label":"子网掩码","type":"ip","required":true},{"name":"snmp_community","label":"SNMP Community","type":"text","required":true},{"name":"ntp_server","label":"NTP服务器","type":"ip","required":true},{"name":"syslog_server","label":"日志服务器","type":"ip","required":true}]', '华为交换机标准基础配置模板'),
('Cisco交换机基础配置', 'Cisco', 'switch', 'full', 'hostname {{ hostname }}\n\n! 管理接口\ninterface Vlan10\n ip address {{ management_ip }} {{ subnet_mask }}\n no shutdown\n\n! SNMP配置\nsnmp-server community {{ snmp_community }} RO\nsnmp-server version 2c\n\n! NTP配置\nntp server {{ ntp_server }}\n\n! 日志配置\nlogging host {{ syslog_server }}\n\n! SSH配置\nip domain-name example.com\ncrypto key generate rsa\nip ssh version 2\n\n! 保存配置\nwrite memory', '[{"name":"hostname","label":"主机名","type":"text","required":true},{"name":"management_ip","label":"管理IP","type":"ip","required":true},{"name":"subnet_mask","label":"子网掩码","type":"ip","required":true},{"name":"snmp_community","label":"SNMP Community","type":"text","required":true},{"name":"ntp_server","label":"NTP服务器","type":"ip","required":true},{"name":"syslog_server","label":"日志服务器","type":"ip","required":true}]', 'Cisco交换机标准基础配置模板'),
('VLAN批量配置', NULL, 'switch', 'snippet', 'vlan {{ vlan_id }}\n name {{ vlan_name }}\n description {{ description }}', '[{"name":"vlan_id","label":"VLAN ID","type":"number","required":true},{"name":"vlan_name","label":"VLAN名称","type":"text","required":true},{"name":"description","label":"描述","type":"text","required":false}]', 'VLAN批量配置片段');

-- 插入默认安全审计规则
INSERT INTO `net_security_audit_rule` (`name`, `category`, `severity`, `check_type`, `check_content`, `expected_result`, `remediation`, `compliance_standard`) VALUES
('默认SNMP Community检查', 'authentication', 'high', 'config', 'snmp-agent community read public', NULL, '修改SNMP Community为强密码', 'iso27001'),
('Telnet服务检查', 'access', 'high', 'config', 'telnet server enable', NULL, '禁用Telnet，使用SSH', 'iso27001'),
('SSH服务检查', 'encryption', 'high', 'config', 'stelnet server enable', 'stelnet server enable', '启用SSH服务', 'iso27001'),
('密码复杂度检查', 'authentication', 'high', 'config', 'password complexity', NULL, '配置密码复杂度策略', 'pci-dss'),
('日志服务器检查', 'logging', 'medium', 'config', 'info-center loghost', 'info-center loghost', '配置日志服务器', 'iso27001'),
('NTP服务器检查', 'protocol', 'medium', 'config', 'ntp-service', 'ntp-service', '配置NTP服务器', 'iso27001'),
('ACL配置检查', 'access', 'medium', 'config', 'acl number', NULL, '配置访问控制列表', 'pci-dss'),
('Banner配置检查', 'access', 'low', 'config', 'header shell', NULL, '配置登录Banner', 'iso27001'),
('密码加密存储检查', 'encryption', 'high', 'config', 'service password-encryption', 'service password-encryption', '启用密码加密', 'pci-dss'),
('日志时间戳检查', 'logging', 'medium', 'config', 'service timestamps log datetime', 'service timestamps log datetime', '配置日志时间戳', 'iso27001');

-- 插入默认网络基线
INSERT INTO `net_network_baseline` (`name`, `baseline_type`, `vendor`, `device_type`, `rules`, `description`) VALUES
('华为交换机安全基线', 'security', 'Huawei', 'switch', '{"rules":[{"name":"SNMP安全","check":"must_not_match","pattern":"snmp-agent community read public","severity":"high"},{"name":"SSH启用","check":"must_exist","pattern":"stelnet server enable","severity":"high"},{"name":"Telnet禁用","check":"must_not_exist","pattern":"telnet server enable","severity":"high"},{"name":"日志配置","check":"must_exist","pattern":"info-center loghost","severity":"medium"},{"name":"NTP配置","check":"must_exist","pattern":"ntp-service","severity":"medium"}]}', '华为交换机安全配置基线'),
('Cisco交换机安全基线', 'security', 'Cisco', 'switch', '{"rules":[{"name":"SNMP安全","check":"must_not_match","pattern":"snmp-server community public","severity":"high"},{"name":"SSH启用","check":"must_exist","pattern":"ip ssh version 2","severity":"high"},{"name":"密码加密","check":"must_exist","pattern":"service password-encryption","severity":"high"},{"name":"日志配置","check":"must_exist","pattern":"logging host","severity":"medium"}]}', 'Cisco交换机安全配置基线'),
('网络性能基线', 'performance', NULL, NULL, '{"rules":[{"name":"CPU使用率","metric":"cpu","warning":70,"critical":90},{"name":"内存使用率","metric":"memory","warning":70,"critical":90},{"name":"接口错误率","metric":"interface_errors","warning":100,"critical":1000},{"name":"丢包率","metric":"packet_loss","warning":1,"critical":5}]}', '网络设备性能基线');
