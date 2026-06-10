SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 设备类型插件表（定义不同厂商/型号的命令集）
CREATE TABLE IF NOT EXISTS `net_device_plugin` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '插件ID',
    `name` VARCHAR(100) NOT NULL COMMENT '插件名称',
    `code` VARCHAR(50) NOT NULL UNIQUE COMMENT '插件编码',
    `vendor` VARCHAR(100) COMMENT '厂商',
    `device_type` VARCHAR(50) COMMENT '设备类型: switch, router, firewall',
    `model_pattern` VARCHAR(200) COMMENT '型号匹配模式(正则)',
    `description` TEXT COMMENT '描述',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_code` (`code`),
    INDEX `idx_vendor` (`vendor`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备类型插件表';

-- 命令模板表（每个插件可配置的命令）
CREATE TABLE IF NOT EXISTS `net_command_template` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '模板ID',
    `plugin_id` INT NOT NULL COMMENT '所属插件ID',
    `command_key` VARCHAR(50) NOT NULL COMMENT '命令键(如: show_mac, show_arp, backup_config)',
    `command_name` VARCHAR(100) NOT NULL COMMENT '命令名称',
    `command_text` TEXT NOT NULL COMMENT '命令内容(支持多行)',
    `command_type` VARCHAR(20) DEFAULT 'query' COMMENT '命令类型: query(查询), config(配置), backup(备份)',
    `expect_output` TEXT COMMENT '期望输出关键字(用于判断成功)',
    `parse_regex` TEXT COMMENT '输出解析正则(JSON格式)',
    `timeout` INT DEFAULT 30 COMMENT '超时时间(秒)',
    `sort_order` INT DEFAULT 0 COMMENT '排序',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY `uk_plugin_key` (`plugin_id`, `command_key`),
    INDEX `idx_command_key` (`command_key`),
    FOREIGN KEY (`plugin_id`) REFERENCES `net_device_plugin`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='命令模板表';

-- 设备插件绑定表（设备使用哪个插件）
CREATE TABLE IF NOT EXISTS `net_device_plugin_bind` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '绑定ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `plugin_id` INT NOT NULL COMMENT '插件ID',
    `override_config` TEXT COMMENT '覆盖配置(JSON)',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    UNIQUE KEY `uk_device` (`device_id`),
    FOREIGN KEY (`plugin_id`) REFERENCES `net_device_plugin`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备插件绑定表';

-- 命令映射表（统一命令名到各插件命令的映射）
CREATE TABLE IF NOT EXISTS `net_command_mapping` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '映射ID',
    `unified_key` VARCHAR(50) NOT NULL COMMENT '统一命令键',
    `unified_name` VARCHAR(100) NOT NULL COMMENT '统一命令名称',
    `description` TEXT COMMENT '描述',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_unified_key` (`unified_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='命令映射表';

-- 交换机配置备份表
CREATE TABLE IF NOT EXISTS `net_config_backup` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '备份ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `backup_type` VARCHAR(20) DEFAULT 'auto' COMMENT '备份类型: auto(自动), manual(手动)',
    `config_content` LONGTEXT COMMENT '配置内容',
    `config_hash` VARCHAR(64) COMMENT '配置哈希(MD5)',
    `file_path` VARCHAR(500) COMMENT '备份文件路径',
    `file_size` INT COMMENT '文件大小(字节)',
    `status` VARCHAR(20) DEFAULT 'success' COMMENT '状态: success, failed',
    `error_msg` TEXT COMMENT '错误信息',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='交换机配置备份表';

-- 巡检任务表
CREATE TABLE IF NOT EXISTS `net_inspection_task` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '任务ID',
    `name` VARCHAR(100) NOT NULL COMMENT '任务名称',
    `task_type` VARCHAR(20) NOT NULL COMMENT '任务类型: health_check, config_backup, port_scan, traffic_collect',
    `device_ids` TEXT COMMENT '设备ID列表(JSON数组)',
    `cron_expression` VARCHAR(50) COMMENT 'Cron表达式',
    `command_keys` TEXT COMMENT '执行的命令键列表(JSON数组)',
    `notify_on_error` BOOLEAN DEFAULT TRUE COMMENT '错误时通知',
    `notify_users` TEXT COMMENT '通知用户ID列表(JSON数组)',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `last_run_time` DATETIME COMMENT '上次执行时间',
    `next_run_time` DATETIME COMMENT '下次执行时间',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='巡检任务表';

-- 巡检记录表
CREATE TABLE IF NOT EXISTS `net_inspection_record` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `task_id` INT COMMENT '任务ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `command_key` VARCHAR(50) COMMENT '执行的命令键',
    `command_text` TEXT COMMENT '执行的命令',
    `output` LONGTEXT COMMENT '命令输出',
    `status` VARCHAR(20) DEFAULT 'success' COMMENT '状态: success, failed, timeout',
    `error_msg` TEXT COMMENT '错误信息',
    `duration` INT COMMENT '执行耗时(毫秒)',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_task` (`task_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='巡检记录表';

-- 端口流量数据表
CREATE TABLE IF NOT EXISTS `net_port_traffic` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `interface_name` VARCHAR(100) NOT NULL COMMENT '接口名称',
    `in_octets` BIGINT COMMENT '入方向字节数',
    `out_octets` BIGINT COMMENT '出方向字节数',
    `in_packets` BIGINT COMMENT '入方向包数',
    `out_packets` BIGINT COMMENT '出方向包数',
    `in_errors` BIGINT COMMENT '入方向错误数',
    `out_errors` BIGINT COMMENT '出方向错误数',
    `in_speed` DECIMAL(20,2) COMMENT '入速率(bps)',
    `out_speed` DECIMAL(20,2) COMMENT '出速率(bps)',
    `bandwidth_usage` DECIMAL(5,2) COMMENT '带宽使用率(%)',
    `collect_time` DATETIME NOT NULL COMMENT '采集时间',
    INDEX `idx_device_interface` (`device_id`, `interface_name`),
    INDEX `idx_collect_time` (`collect_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='端口流量数据表';

-- Web SSH 会话表
CREATE TABLE IF NOT EXISTS `net_ssh_session` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '会话ID',
    `session_id` VARCHAR(100) NOT NULL UNIQUE COMMENT '会话ID(UUID)',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `user_id` INT COMMENT '用户ID',
    `user_name` VARCHAR(64) COMMENT '用户名',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, closed, expired',
    `start_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '会话时长(秒)',
    `command_count` INT DEFAULT 0 COMMENT '命令执行次数',
    INDEX `idx_session_id` (`session_id`),
    INDEX `idx_device` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Web SSH会话表';

-- SSH 命令审计表
CREATE TABLE IF NOT EXISTS `net_ssh_audit` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '审计ID',
    `session_id` VARCHAR(100) NOT NULL COMMENT '会话ID',
    `device_id` INT COMMENT '设备ID',
    `user_id` INT COMMENT '用户ID',
    `user_name` VARCHAR(64) COMMENT '用户名',
    `command` TEXT COMMENT '执行的命令',
    `output` LONGTEXT COMMENT '命令输出',
    `execute_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '执行时间',
    INDEX `idx_session` (`session_id`),
    INDEX `idx_execute_time` (`execute_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='SSH命令审计表';

-- ==================== 插入默认插件数据 ====================

-- 华为交换机插件
INSERT INTO `net_device_plugin` (`name`, `code`, `vendor`, `device_type`, `model_pattern`, `description`) VALUES
('华为交换机', 'huawei_switch', 'Huawei', 'switch', 'S[0-9]+|CE[0-9]+|AR[0-9]+', '华为系列交换机命令集');

SET @huawei_plugin_id = LAST_INSERT_ID();

-- H3C交换机插件
INSERT INTO `net_device_plugin` (`name`, `code`, `vendor`, `device_type`, `model_pattern`, `description`) VALUES
('H3C交换机', 'h3c_switch', 'H3C', 'switch', 'S[0-9]+|MSR[0-9]+', 'H3C系列交换机命令集');

SET @h3c_plugin_id = LAST_INSERT_ID();

-- Cisco交换机插件
INSERT INTO `net_device_plugin` (`name`, `code`, `vendor`, `device_type`, `model_pattern`, `description`) VALUES
('Cisco交换机', 'cisco_switch', 'Cisco', 'switch', 'Catalyst|ISR|Nexus', 'Cisco系列交换机命令集');

SET @cisco_plugin_id = LAST_INSERT_ID();

-- 锐捷交换机插件
INSERT INTO `net_device_plugin` (`name`, `code`, `vendor`, `device_type`, `model_pattern`, `description`) VALUES
('锐捷交换机', 'ruijie_switch', 'Ruijie', 'switch', 'RG-S[0-9]+|RG-NBS[0-9]+', '锐捷系列交换机命令集');

SET @ruijie_plugin_id = LAST_INSERT_ID();

-- ==================== 华为交换机命令模板 ====================
INSERT INTO `net_command_template` (`plugin_id`, `command_key`, `command_name`, `command_text`, `command_type`, `timeout`, `sort_order`) VALUES
(@huawei_plugin_id, 'show_version', '查看版本', 'display version', 'query', 30, 1),
(@huawei_plugin_id, 'show_mac', '查看MAC地址表', 'display mac-address', 'query', 30, 2),
(@huawei_plugin_id, 'show_arp', '查看ARP表', 'display arp', 'query', 30, 3),
(@huawei_plugin_id, 'show_interface', '查看接口信息', 'display interface brief', 'query', 30, 4),
(@huawei_plugin_id, 'show_vlan', '查看VLAN信息', 'display vlan', 'query', 30, 5),
(@huawei_plugin_id, 'show_ip_interface', '查看IP接口', 'display ip interface brief', 'query', 30, 6),
(@huawei_plugin_id, 'show_running', '查看运行配置', 'display current-configuration', 'query', 60, 7),
(@huawei_plugin_id, 'show_cpu', '查看CPU使用率', 'display cpu-usage', 'query', 30, 8),
(@huawei_plugin_id, 'show_memory', '查看内存使用率', 'display memory', 'query', 30, 9),
(@huawei_plugin_id, 'show_log', '查看日志', 'display logbuffer', 'query', 30, 10),
(@huawei_plugin_id, 'show_power', '查看电源状态', 'display power', 'query', 30, 11),
(@huawei_plugin_id, 'show_fan', '查看风扇状态', 'display fan', 'query', 30, 12),
(@huawei_plugin_id, 'show_temperature', '查看温度', 'display temperature all', 'query', 30, 13),
(@huawei_plugin_id, 'backup_config', '备份配置', 'display current-configuration', 'backup', 120, 14),
(@huawei_plugin_id, 'show_port_traffic', '查看端口流量', 'display interface {{interface}}', 'query', 30, 15),
(@huawei_plugin_id, 'show_mac_by_port', '查看端口MAC', 'display mac-address interface {{interface}}', 'query', 30, 16),
(@huawei_plugin_id, 'show_stp', '查看STP信息', 'display stp brief', 'query', 30, 17),
(@huawei_plugin_id, 'show_ospf', '查看OSPF信息', 'display ospf peer brief', 'query', 30, 18),
(@huawei_plugin_id, 'show_route', '查看路由表', 'display ip routing-table', 'query', 30, 19);

-- ==================== H3C交换机命令模板 ====================
INSERT INTO `net_command_template` (`plugin_id`, `command_key`, `command_name`, `command_text`, `command_type`, `timeout`, `sort_order`) VALUES
(@h3c_plugin_id, 'show_version', '查看版本', 'display version', 'query', 30, 1),
(@h3c_plugin_id, 'show_mac', '查看MAC地址表', 'display mac-address', 'query', 30, 2),
(@h3c_plugin_id, 'show_arp', '查看ARP表', 'display arp', 'query', 30, 3),
(@h3c_plugin_id, 'show_interface', '查看接口信息', 'display interface brief', 'query', 30, 4),
(@h3c_plugin_id, 'show_vlan', '查看VLAN信息', 'display vlan', 'query', 30, 5),
(@h3c_plugin_id, 'show_ip_interface', '查看IP接口', 'display ip interface brief', 'query', 30, 6),
(@h3c_plugin_id, 'show_running', '查看运行配置', 'display current-configuration', 'query', 60, 7),
(@h3c_plugin_id, 'show_cpu', '查看CPU使用率', 'display cpu-usage', 'query', 30, 8),
(@h3c_plugin_id, 'show_memory', '查看内存使用率', 'display memory', 'query', 30, 9),
(@h3c_plugin_id, 'backup_config', '备份配置', 'display current-configuration', 'backup', 120, 10),
(@h3c_plugin_id, 'show_port_traffic', '查看端口流量', 'display interface {{interface}}', 'query', 30, 11),
(@h3c_plugin_id, 'show_mac_by_port', '查看端口MAC', 'display mac-address interface {{interface}}', 'query', 30, 12),
(@h3c_plugin_id, 'show_route', '查看路由表', 'display ip routing-table', 'query', 30, 13);

-- ==================== Cisco交换机命令模板 ====================
INSERT INTO `net_command_template` (`plugin_id`, `command_key`, `command_name`, `command_text`, `command_type`, `timeout`, `sort_order`) VALUES
(@cisco_plugin_id, 'show_version', '查看版本', 'show version', 'query', 30, 1),
(@cisco_plugin_id, 'show_mac', '查看MAC地址表', 'show mac address-table', 'query', 30, 2),
(@cisco_plugin_id, 'show_arp', '查看ARP表', 'show arp', 'query', 30, 3),
(@cisco_plugin_id, 'show_interface', '查看接口信息', 'show ip interface brief', 'query', 30, 4),
(@cisco_plugin_id, 'show_vlan', '查看VLAN信息', 'show vlan brief', 'query', 30, 5),
(@cisco_plugin_id, 'show_running', '查看运行配置', 'show running-config', 'query', 60, 6),
(@cisco_plugin_id, 'show_cpu', '查看CPU使用率', 'show processes cpu', 'query', 30, 7),
(@cisco_plugin_id, 'show_memory', '查看内存使用率', 'show memory statistics', 'query', 30, 8),
(@cisco_plugin_id, 'backup_config', '备份配置', 'show running-config', 'backup', 120, 9),
(@cisco_plugin_id, 'show_port_traffic', '查看端口流量', 'show interface {{interface}}', 'query', 30, 10),
(@cisco_plugin_id, 'show_mac_by_port', '查看端口MAC', 'show mac address-table interface {{interface}}', 'query', 30, 11),
(@cisco_plugin_id, 'show_stp', '查看STP信息', 'show spanning-tree brief', 'query', 30, 12),
(@cisco_plugin_id, 'show_route', '查看路由表', 'show ip route', 'query', 30, 13);

-- ==================== 锐捷交换机命令模板 ====================
INSERT INTO `net_command_template` (`plugin_id`, `command_key`, `command_name`, `command_text`, `command_type`, `timeout`, `sort_order`) VALUES
(@ruijie_plugin_id, 'show_version', '查看版本', 'show version', 'query', 30, 1),
(@ruijie_plugin_id, 'show_mac', '查看MAC地址表', 'show mac address-table', 'query', 30, 2),
(@ruijie_plugin_id, 'show_arp', '查看ARP表', 'show arp', 'query', 30, 3),
(@ruijie_plugin_id, 'show_interface', '查看接口信息', 'show interface status', 'query', 30, 4),
(@ruijie_plugin_id, 'show_vlan', '查看VLAN信息', 'show vlan', 'query', 30, 5),
(@ruijie_plugin_id, 'show_running', '查看运行配置', 'show running-config', 'query', 60, 6),
(@ruijie_plugin_id, 'backup_config', '备份配置', 'show running-config', 'backup', 120, 7),
(@ruijie_plugin_id, 'show_port_traffic', '查看端口流量', 'show interface {{interface}}', 'query', 30, 8),
(@ruijie_plugin_id, 'show_route', '查看路由表', 'show ip route', 'query', 30, 9);

-- ==================== 命令映射 ====================
INSERT INTO `net_command_mapping` (`unified_key`, `unified_name`, `description`) VALUES
('show_version', '查看设备版本', '获取设备型号、版本、运行时间等信息'),
('show_mac', '查看MAC地址表', '获取设备MAC地址表'),
('show_arp', '查看ARP表', '获取设备ARP表'),
('show_interface', '查看接口信息', '获取所有接口状态信息'),
('show_vlan', '查看VLAN信息', '获取VLAN配置信息'),
('show_ip_interface', '查看IP接口', '获取接口IP地址信息'),
('show_running', '查看运行配置', '获取设备当前运行配置'),
('show_cpu', '查看CPU使用率', '获取设备CPU使用情况'),
('show_memory', '查看内存使用率', '获取设备内存使用情况'),
('show_log', '查看系统日志', '获取设备系统日志'),
('show_power', '查看电源状态', '获取电源模块状态'),
('show_fan', '查看风扇状态', '获取风扇模块状态'),
('show_temperature', '查看温度', '获取设备温度信息'),
('backup_config', '备份配置', '备份设备运行配置'),
('show_port_traffic', '查看端口流量', '获取指定端口的流量统计'),
('show_mac_by_port', '查看端口MAC', '获取指定端口的MAC地址'),
('show_stp', '查看STP信息', '获取生成树协议信息'),
('show_ospf', '查看OSPF信息', '获取OSPF邻居信息'),
('show_route', '查看路由表', '获取IP路由表');
