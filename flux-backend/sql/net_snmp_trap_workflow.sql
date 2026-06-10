SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- SNMP Trap 接收记录表
CREATE TABLE IF NOT EXISTS `net_snmp_trap` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `source_ip` VARCHAR(50) NOT NULL COMMENT '来源IP',
    `trap_oid` VARCHAR(200) COMMENT 'Trap OID',
    `trap_type` VARCHAR(50) COMMENT 'Trap类型',
    `severity` VARCHAR(20) DEFAULT 'info' COMMENT '严重程度',
    `community` VARCHAR(100) COMMENT 'Community',
    `timestamp` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '接收时间',
    `raw_data` TEXT COMMENT '原始数据',
    `parsed_data` TEXT COMMENT '解析数据(JSON)',
    `device_id` INT COMMENT '关联设备ID',
    `is_processed` BOOLEAN DEFAULT FALSE COMMENT '是否已处理',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_source_ip` (`source_ip`),
    INDEX `idx_trap_type` (`trap_type`),
    INDEX `idx_timestamp` (`timestamp`),
    INDEX `idx_device` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='SNMP Trap记录表';

-- 配置模板表
CREATE TABLE IF NOT EXISTS `net_config_template` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '模板ID',
    `name` VARCHAR(100) NOT NULL COMMENT '模板名称',
    `template_type` VARCHAR(30) NOT NULL COMMENT '模板类型: vlan, interface, acl, routing, other',
    `device_type` VARCHAR(50) COMMENT '适用设备类型',
    `plugin_id` INT COMMENT '关联插件ID',
    `content` TEXT NOT NULL COMMENT '模板内容',
    `variables` TEXT COMMENT '变量定义(JSON)',
    `description` TEXT COMMENT '描述',
    `is_public` BOOLEAN DEFAULT TRUE COMMENT '是否公开',
    `use_count` INT DEFAULT 0 COMMENT '使用次数',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_template_type` (`template_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置模板表';

-- 自动化工作流表
CREATE TABLE IF NOT EXISTS `net_workflow` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '工作流ID',
    `name` VARCHAR(100) NOT NULL COMMENT '工作流名称',
    `description` TEXT COMMENT '描述',
    `trigger_type` VARCHAR(20) NOT NULL COMMENT '触发类型: manual, schedule, event',
    `trigger_config` TEXT COMMENT '触发配置(JSON)',
    `steps` TEXT NOT NULL COMMENT '步骤定义(JSON)',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `last_run_time` DATETIME COMMENT '上次执行时间',
    `run_count` INT DEFAULT 0 COMMENT '执行次数',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='自动化工作流表';

-- 工作流执行记录表
CREATE TABLE IF NOT EXISTS `net_workflow_run` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '执行ID',
    `workflow_id` INT NOT NULL COMMENT '工作流ID',
    `status` VARCHAR(20) DEFAULT 'running' COMMENT '状态: running, completed, failed',
    `start_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `trigger_type` VARCHAR(20) COMMENT '触发类型',
    `trigger_by` VARCHAR(64) COMMENT '触发人',
    `result_data` TEXT COMMENT '执行结果(JSON)',
    `error_msg` TEXT COMMENT '错误信息',
    INDEX `idx_workflow` (`workflow_id`),
    INDEX `idx_start_time` (`start_time`),
    FOREIGN KEY (`workflow_id`) REFERENCES `net_workflow`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='工作流执行记录表';

-- 工作流步骤执行详情表
CREATE TABLE IF NOT EXISTS `net_workflow_step_run` (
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
    FOREIGN KEY (`run_id`) REFERENCES `net_workflow_run`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='工作流步骤执行详情表';

-- 性能监控数据表
CREATE TABLE IF NOT EXISTS `net_performance_data` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `metric_type` VARCHAR(30) NOT NULL COMMENT '指标类型: cpu, memory, bandwidth, latency, packet_loss',
    `metric_value` DECIMAL(20,4) COMMENT '指标值',
    `metric_unit` VARCHAR(20) COMMENT '单位',
    `collect_time` DATETIME NOT NULL COMMENT '采集时间',
    INDEX `idx_device_metric` (`device_id`, `metric_type`),
    INDEX `idx_collect_time` (`collect_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='性能监控数据表';

-- 网络事件日志表
CREATE TABLE IF NOT EXISTS `net_event_log` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    `event_type` VARCHAR(30) NOT NULL COMMENT '事件类型',
    `event_source` VARCHAR(50) COMMENT '事件来源',
    `device_id` INT COMMENT '设备ID',
    `device_ip` VARCHAR(50) COMMENT '设备IP',
    `title` VARCHAR(200) COMMENT '事件标题',
    `content` TEXT COMMENT '事件内容',
    `severity` VARCHAR(20) DEFAULT 'info' COMMENT '严重程度',
    `is_read` BOOLEAN DEFAULT FALSE COMMENT '是否已读',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_event_type` (`event_type`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络事件日志表';

-- 插入默认配置模板
INSERT INTO `net_config_template` (`name`, `template_type`, `device_type`, `content`, `variables`, `description`, `is_public`) VALUES
('VLAN配置模板', 'vlan', 'switch', 'vlan {{vlan_id}}\n name {{vlan_name}}\n description {{description}}', '[{"name":"vlan_id","label":"VLAN ID","type":"number","required":true},{"name":"vlan_name","label":"VLAN名称","type":"text","required":true},{"name":"description","label":"描述","type":"text","required":false}]', '标准VLAN配置模板', TRUE),
('接口配置模板', 'interface', 'switch', 'interface {{interface_name}}\n description {{description}}\n switchport mode {{mode}}\n switchport access vlan {{vlan_id}}\n no shutdown', '[{"name":"interface_name","label":"接口名称","type":"text","required":true},{"name":"description","label":"描述","type":"text","required":false},{"name":"mode","label":"模式","type":"select","options":["access","trunk"],"required":true},{"name":"vlan_id","label":"VLAN ID","type":"number","required":false}]', '标准接口配置模板', TRUE),
('ACL配置模板', 'acl', 'switch', 'acl number {{acl_id}}\n rule {{rule_id}} permit source {{source_ip}} {{wildcard}}', '[{"name":"acl_id","label":"ACL编号","type":"number","required":true},{"name":"rule_id","label":"规则ID","type":"number","required":true},{"name":"source_ip","label":"源IP","type":"text","required":true},{"name":"wildcard","label":"通配符","type":"text","required":true}]', '标准ACL配置模板', TRUE),
('静态路由模板', 'routing', 'router', 'ip route-static {{destination}} {{mask}} {{next_hop}}', '[{"name":"destination","label":"目的地址","type":"text","required":true},{"name":"mask","label":"掩码","type":"text","required":true},{"name":"next_hop","label":"下一跳","type":"text","required":true}]', '静态路由配置模板', TRUE),
('SNMP配置模板', 'other', 'switch', 'snmp-agent\nsnmp-agent community read {{read_community}}\nsnmp-agent community write {{write_community}}\nsnmp-agent sys-info version {{version}}', '[{"name":"read_community","label":"读Community","type":"text","required":true},{"name":"write_community","label":"写Community","type":"text","required":false},{"name":"version","label":"SNMP版本","type":"select","options":["v2c","v3"],"required":true}]', 'SNMP配置模板', TRUE);

-- 插入默认工作流
INSERT INTO `net_workflow` (`name`, `description`, `trigger_type`, `trigger_config`, `steps`, `is_active`) VALUES
('新设备上线流程', '新设备接入网络的标准化配置流程', 'manual', NULL, '[{"name":"设备发现","type":"discovery","config":{"scan_type":"ping"}},{"name":"备份初始配置","type":"backup_config","config":{}},{"name":"下发基础配置","type":"apply_template","config":{"template_id":1}},{"name":"验证连通性","type":"ping_test","config":{}}]', TRUE),
('设备巡检流程', '定期设备健康检查', 'schedule', '{"cron":"0 2 * * *"}', '[{"name":"检查设备状态","type":"check_status","config":{}},{"name":"备份配置","type":"backup_config","config":{}},{"name":"收集性能数据","type":"collect_perf","config":{}},{"name":"生成报告","type":"generate_report","config":{}}]', TRUE),
('故障排查流程', '设备故障自动排查', 'event', '{"event_type":"device_down"}', '[{"name":"Ping测试","type":"ping_test","config":{}},{"name":"检查接口状态","type":"check_interface","config":{}},{"name":"检查日志","type":"check_log","config":{}},{"name":"发送告警","type":"send_alert","config":{}}]', TRUE);
