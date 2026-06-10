SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 网络自动化脚本表
CREATE TABLE IF NOT EXISTS `net_automation_script` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '脚本ID',
    `name` VARCHAR(100) NOT NULL COMMENT '脚本名称',
    `script_type` VARCHAR(30) NOT NULL COMMENT '脚本类型: python, shell, ansible, netmiko',
    `content` LONGTEXT NOT NULL COMMENT '脚本内容',
    `description` TEXT COMMENT '描述',
    `parameters` TEXT COMMENT '参数定义(JSON)',
    `is_public` BOOLEAN DEFAULT TRUE COMMENT '是否公开',
    `use_count` INT DEFAULT 0 COMMENT '使用次数',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_script_type` (`script_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络自动化脚本表';

-- 脚本执行记录表
CREATE TABLE IF NOT EXISTS `net_script_execution` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '执行ID',
    `script_id` INT NOT NULL COMMENT '脚本ID',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `parameters` TEXT COMMENT '执行参数(JSON)',
    `output` LONGTEXT COMMENT '执行输出',
    `status` VARCHAR(20) DEFAULT 'running' COMMENT '状态: running, success, failed, timeout',
    `error_msg` TEXT COMMENT '错误信息',
    `duration` INT COMMENT '耗时(秒)',
    `start_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `execute_by` VARCHAR(64) COMMENT '执行人',
    INDEX `idx_script` (`script_id`),
    INDEX `idx_device` (`device_id`),
    FOREIGN KEY (`script_id`) REFERENCES `net_automation_script`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='脚本执行记录表';

-- 容量规划表
CREATE TABLE IF NOT EXISTS `net_capacity_plan` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '规划ID',
    `name` VARCHAR(100) NOT NULL COMMENT '规划名称',
    `resource_type` VARCHAR(30) NOT NULL COMMENT '资源类型: bandwidth, port, ip, device',
    `current_value` DECIMAL(20,2) COMMENT '当前值',
    `max_value` DECIMAL(20,2) COMMENT '最大值',
    `usage_rate` DECIMAL(5,2) COMMENT '使用率(%)',
    `forecast_date` DATE COMMENT '预测达到上限日期',
    `forecast_value` DECIMAL(20,2) COMMENT '预测值',
    `trend` VARCHAR(20) DEFAULT 'stable' COMMENT '趋势: increasing, decreasing, stable',
    `device_id` INT COMMENT '关联设备ID',
    `interface_name` VARCHAR(100) COMMENT '关联接口',
    `recommendation` TEXT COMMENT '建议',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_resource_type` (`resource_type`),
    INDEX `idx_device` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='容量规划表';

-- 安全扫描任务表
CREATE TABLE IF NOT EXISTS `net_security_scan` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '扫描ID',
    `scan_name` VARCHAR(100) NOT NULL COMMENT '扫描名称',
    `scan_type` VARCHAR(30) NOT NULL COMMENT '扫描类型: vulnerability, compliance, port, config_audit',
    `target_type` VARCHAR(20) NOT NULL COMMENT '目标类型: device, subnet, ip_range',
    `target_value` VARCHAR(200) NOT NULL COMMENT '目标值',
    `scan_config` TEXT COMMENT '扫描配置(JSON)',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, running, completed, failed',
    `total_items` INT DEFAULT 0 COMMENT '扫描项总数',
    `vulnerability_count` INT DEFAULT 0 COMMENT '漏洞数',
    `risk_level` VARCHAR(20) COMMENT '风险等级: low, medium, high, critical',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_status` (`status`),
    INDEX `idx_scan_type` (`scan_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='安全扫描任务表';

-- 安全漏洞表
CREATE TABLE IF NOT EXISTS `net_vulnerability` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '漏洞ID',
    `scan_id` INT COMMENT '扫描ID',
    `device_id` INT COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `device_ip` VARCHAR(50) COMMENT '设备IP',
    `vuln_type` VARCHAR(50) NOT NULL COMMENT '漏洞类型',
    `vuln_name` VARCHAR(200) NOT NULL COMMENT '漏洞名称',
    `severity` VARCHAR(20) NOT NULL COMMENT '严重程度: low, medium, high, critical',
    `description` TEXT COMMENT '漏洞描述',
    `solution` TEXT COMMENT '修复方案',
    `cve_id` VARCHAR(50) COMMENT 'CVE编号',
    `status` VARCHAR(20) DEFAULT 'open' COMMENT '状态: open, confirmed, fixed, false_positive',
    `found_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '发现时间',
    `fix_time` DATETIME COMMENT '修复时间',
    `fix_by` VARCHAR(64) COMMENT '修复人',
    INDEX `idx_scan` (`scan_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_severity` (`severity`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='安全漏洞表';

-- 网络行为分析表
CREATE TABLE IF NOT EXISTS `net_behavior_analysis` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '分析ID',
    `device_id` INT COMMENT '设备ID',
    `interface_name` VARCHAR(100) COMMENT '接口名称',
    `analysis_type` VARCHAR(30) NOT NULL COMMENT '分析类型: traffic_pattern, anomaly, baseline',
    `metric_name` VARCHAR(50) COMMENT '指标名称',
    `metric_value` DECIMAL(20,4) COMMENT '指标值',
    `baseline_value` DECIMAL(20,4) COMMENT '基线值',
    `deviation_rate` DECIMAL(10,2) COMMENT '偏差率(%)',
    `is_anomaly` BOOLEAN DEFAULT FALSE COMMENT '是否异常',
    `anomaly_score` DECIMAL(5,2) COMMENT '异常分数(0-100)',
    `analysis_time` DATETIME NOT NULL COMMENT '分析时间',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_analysis_time` (`analysis_time`),
    INDEX `idx_is_anomaly` (`is_anomaly`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络行为分析表';

-- API管理表
CREATE TABLE IF NOT EXISTS `net_api_endpoint` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'API ID',
    `name` VARCHAR(100) NOT NULL COMMENT 'API名称',
    `path` VARCHAR(200) NOT NULL COMMENT 'API路径',
    `method` VARCHAR(10) NOT NULL COMMENT '请求方法: GET, POST, PUT, DELETE',
    `description` TEXT COMMENT '描述',
    `request_params` TEXT COMMENT '请求参数(JSON)',
    `response_example` TEXT COMMENT '响应示例(JSON)',
    `auth_type` VARCHAR(20) DEFAULT 'token' COMMENT '认证类型: token, api_key, none',
    `rate_limit` INT DEFAULT 100 COMMENT '速率限制(次/分钟)',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_path` (`path`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='API管理表';

-- API调用日志表
CREATE TABLE IF NOT EXISTS `net_api_log` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    `api_id` INT COMMENT 'API ID',
    `api_path` VARCHAR(200) COMMENT 'API路径',
    `method` VARCHAR(10) COMMENT '请求方法',
    `client_ip` VARCHAR(50) COMMENT '客户端IP',
    `request_params` TEXT COMMENT '请求参数',
    `response_code` INT COMMENT '响应码',
    `response_time` INT COMMENT '响应时间(毫秒)',
    `user_agent` VARCHAR(500) COMMENT 'User-Agent',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_api` (`api_id`),
    INDEX `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='API调用日志表';

-- 插入默认自动化脚本
INSERT INTO `net_automation_script` (`name`, `script_type`, `content`, `description`, `parameters`, `is_public`) VALUES
('批量备份配置', 'netmiko', '# 批量备份设备配置\nfrom netmiko import ConnectHandler\nimport json\n\ndef backup_config(devices):\n    results = []\n    for device in devices:\n        try:\n            conn = ConnectHandler(**device)\n            config = conn.send_command(\"display current-configuration\")\n            conn.disconnect()\n            results.append({\"device\": device[\"ip\"], \"status\": \"success\", \"config\": config})\n        except Exception as e:\n            results.append({\"device\": device[\"ip\"], \"status\": \"failed\", \"error\": str(e)})\n    return results', '批量备份网络设备配置', '[{"name":"devices","label":"设备列表","type":"json","required":true}]', TRUE),
('批量配置VLAN', 'netmiko', '# 批量配置VLAN\nfrom netmiko import ConnectHandler\n\ndef configure_vlan(devices, vlan_id, vlan_name):\n    commands = [f\"vlan {vlan_id}\", f\"name {vlan_name}\"]\n    results = []\n    for device in devices:\n        try:\n            conn = ConnectHandler(**device)\n            output = conn.send_config_set(commands)\n            conn.disconnect()\n            results.append({\"device\": device[\"ip\"], \"status\": \"success\"})\n        except Exception as e:\n            results.append({\"device\": device[\"ip\"], \"status\": \"failed\", \"error\": str(e)})\n    return results', '批量配置VLAN', '[{"name":"devices","label":"设备列表","type":"json","required":true},{"name":"vlan_id","label":"VLAN ID","type":"number","required":true},{"name":"vlan_name","label":"VLAN名称","type":"text","required":true}]', TRUE),
('批量检查接口状态', 'netmiko', '# 批量检查接口状态\nfrom netmiko import ConnectHandler\n\ndef check_interfaces(devices):\n    results = []\n    for device in devices:\n        try:\n            conn = ConnectHandler(**device)\n            output = conn.send_command(\"display interface brief\")\n            conn.disconnect()\n            results.append({\"device\": device[\"ip\"], \"status\": \"success\", \"output\": output})\n        except Exception as e:\n            results.append({\"device\": device[\"ip\"], \"status\": \"failed\", \"error\": str(e)})\n    return results', '批量检查设备接口状态', '[{"name":"devices","label":"设备列表","type":"json","required":true}]', TRUE),
('批量重启设备', 'netmiko', '# 批量重启设备\nfrom netmiko import ConnectHandler\n\ndef reboot_devices(devices, confirm=True):\n    if not confirm:\n        return {\"error\": \"需要确认参数\"}\n    results = []\n    for device in devices:\n        try:\n            conn = ConnectHandler(**device)\n            output = conn.send_command_timing(\"reboot\", delay_factor=2)\n            conn.disconnect()\n            results.append({\"device\": device[\"ip\"], \"status\": \"rebooting\"})\n        except Exception as e:\n            results.append({\"device\": device[\"ip\"], \"status\": \"failed\", \"error\": str(e)})\n    return results', '批量重启网络设备', '[{"name":"devices","label":"设备列表","type":"json","required":true},{"name":"confirm","label":"确认重启","type":"boolean","required":true}]', TRUE),
('批量更新SNMP配置', 'netmiko', '# 批量更新SNMP配置\nfrom netmiko import ConnectHandler\n\ndef update_snmp(devices, community, version=\"v2c\"):\n    commands = [\n        f\"snmp-agent community read {community}\",\n        f\"snmp-agent sys-info version {version}\"\n    ]\n    results = []\n    for device in devices:\n        try:\n            conn = ConnectHandler(**device)\n            output = conn.send_config_set(commands)\n            conn.save_config()\n            conn.disconnect()\n            results.append({\"device\": device[\"ip\"], \"status\": \"success\"})\n        except Exception as e:\n            results.append({\"device\": device[\"ip\"], \"status\": \"failed\", \"error\": str(e)})\n    return results', '批量更新SNMP配置', '[{"name":"devices","label":"设备列表","type":"json","required":true},{"name":"community","label":"SNMP Community","type":"text","required":true},{"name":"version","label":"SNMP版本","type":"text","required":false}]', TRUE);

-- 插入默认API端点
INSERT INTO `net_api_endpoint` (`name`, `path`, `method`, `description`, `auth_type`, `rate_limit`) VALUES
('获取设备列表', '/api/v1/network/devices', 'GET', '获取所有网络设备', 'token', 100),
('获取设备详情', '/api/v1/network/devices/{id}', 'GET', '获取指定设备详情', 'token', 100),
('执行设备命令', '/api/v1/network/devices/{id}/command', 'POST', '执行设备命令', 'token', 30),
('获取流量数据', '/api/v1/network/traffic/{device_id}', 'GET', '获取设备流量数据', 'token', 60),
('获取告警列表', '/api/v1/network/alerts', 'GET', '获取告警列表', 'token', 100),
('创建告警', '/api/v1/network/alerts', 'POST', '创建新告警', 'api_key', 30),
('获取拓扑数据', '/api/v1/network/topology', 'GET', '获取网络拓扑', 'token', 60),
('设备发现扫描', '/api/v1/network/discovery/scan', 'POST', '执行设备发现扫描', 'token', 10),
('获取配置备份', '/api/v1/network/config-backup/{device_id}', 'GET', '获取设备配置备份', 'token', 60),
('Webhook通知', '/api/v1/webhook/notify', 'POST', '接收外部Webhook通知', 'api_key', 200);
