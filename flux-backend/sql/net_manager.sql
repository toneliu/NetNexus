-- 网络管理模块数据库表

-- 网络设备表
CREATE TABLE IF NOT EXISTS `net_device` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '设备ID',
    `name` VARCHAR(100) NOT NULL COMMENT '设备名称',
    `ip_address` VARCHAR(50) NOT NULL UNIQUE COMMENT 'IP地址',
    `mac_address` VARCHAR(50) UNIQUE COMMENT 'MAC地址',
    `device_type` VARCHAR(50) NOT NULL COMMENT '设备类型: switch, router, firewall, ap等',
    `model` VARCHAR(100) NOT NULL COMMENT '设备型号',
    `vendor` VARCHAR(100) COMMENT '设备厂商',
    `os_version` VARCHAR(100) COMMENT '操作系统版本',
    `location` VARCHAR(200) COMMENT '设备位置',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否在线',
    `last_seen` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '最后在线时间',
    `username` VARCHAR(100) COMMENT '登录用户名',
    `password` VARCHAR(200) COMMENT '登录密码',
    `enable_password` VARCHAR(200) COMMENT 'Enable密码',
    `snmp_community` VARCHAR(100) COMMENT 'SNMP Community',
    `snmp_version` VARCHAR(10) COMMENT 'SNMP版本',
    `description` TEXT COMMENT '设备描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    `del_flag` VARCHAR(1) DEFAULT '0' COMMENT '删除标志',
    INDEX `idx_device_type` (`device_type`),
    INDEX `idx_is_active` (`is_active`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络设备表';

-- 网络接口表
CREATE TABLE IF NOT EXISTS `net_interface` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '接口ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `name` VARCHAR(100) NOT NULL COMMENT '接口名称',
    `description` VARCHAR(200) COMMENT '接口描述',
    `mac_address` VARCHAR(50) COMMENT 'MAC地址',
    `ip_address` VARCHAR(50) COMMENT 'IP地址',
    `status` BOOLEAN DEFAULT TRUE COMMENT '接口状态: up/down',
    `speed` INT COMMENT '接口速率(Mbps)',
    `duplex` VARCHAR(20) COMMENT '双工模式',
    `vlan_id` INT COMMENT 'VLAN ID',
    `interface_type` INT COMMENT '接口类型',
    `admin_status` INT COMMENT '管理状态',
    FOREIGN KEY (`device_id`) REFERENCES `net_device`(`id`) ON DELETE CASCADE,
    INDEX `idx_device_id` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络接口表';

-- VLAN表
CREATE TABLE IF NOT EXISTS `net_vlan` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'VLAN记录ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `vlan_id` INT NOT NULL COMMENT 'VLAN ID',
    `name` VARCHAR(100) NOT NULL COMMENT 'VLAN名称',
    `description` VARCHAR(200) COMMENT 'VLAN描述',
    FOREIGN KEY (`device_id`) REFERENCES `net_device`(`id`) ON DELETE CASCADE,
    INDEX `idx_device_id` (`device_id`),
    INDEX `idx_vlan_id` (`vlan_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='VLAN表';

-- 设备连接关系表
CREATE TABLE IF NOT EXISTS `net_device_connection` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '连接ID',
    `source_device_id` INT NOT NULL COMMENT '源设备ID',
    `target_device_id` INT NOT NULL COMMENT '目标设备ID',
    `source_interface` VARCHAR(100) COMMENT '源设备接口',
    `target_interface` VARCHAR(100) COMMENT '目标设备接口',
    `connection_type` VARCHAR(50) DEFAULT 'ethernet' COMMENT '连接类型',
    `bandwidth` INT COMMENT '带宽(Mbps)',
    `status` BOOLEAN DEFAULT TRUE COMMENT '连接状态',
    `description` VARCHAR(200) COMMENT '连接描述',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (`source_device_id`) REFERENCES `net_device`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`target_device_id`) REFERENCES `net_device`(`id`) ON DELETE CASCADE,
    INDEX `idx_source_device` (`source_device_id`),
    INDEX `idx_target_device` (`target_device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备连接关系表';

-- 终端设备表
CREATE TABLE IF NOT EXISTS `net_host` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '主机ID',
    `ip_address` VARCHAR(50) NOT NULL COMMENT 'IP地址',
    `mac_address` VARCHAR(50) COMMENT 'MAC地址',
    `hostname` VARCHAR(100) COMMENT '主机名',
    `os_type` VARCHAR(50) COMMENT '操作系统类型',
    `is_online` BOOLEAN DEFAULT TRUE COMMENT '是否在线',
    `first_seen` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '首次发现时间',
    `last_seen` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '最后在线时间',
    `gateway_device_id` INT COMMENT '网关设备ID',
    `interface_name` VARCHAR(100) COMMENT '接入接口',
    `vlan_id` INT COMMENT 'VLAN ID',
    `description` VARCHAR(200) COMMENT '备注',
    INDEX `idx_ip_address` (`ip_address`),
    INDEX `idx_mac_address` (`mac_address`),
    INDEX `idx_is_online` (`is_online`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='终端设备表';

-- IP地址池表
CREATE TABLE IF NOT EXISTS `net_ip_pool` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '地址池ID',
    `name` VARCHAR(100) NOT NULL COMMENT '地址池名称',
    `network_address` VARCHAR(50) NOT NULL COMMENT '网络地址',
    `subnet_mask` VARCHAR(50) NOT NULL COMMENT '子网掩码',
    `gateway` VARCHAR(50) COMMENT '网关地址',
    `vlan_id` INT COMMENT '关联VLAN',
    `description` VARCHAR(200) COMMENT '描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='IP地址池表';

-- IP冲突记录表
CREATE TABLE IF NOT EXISTS `net_ip_conflict` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `ip_address` VARCHAR(50) NOT NULL COMMENT '冲突IP地址',
    `mac_address1` VARCHAR(50) NOT NULL COMMENT 'MAC地址1',
    `mac_address2` VARCHAR(50) NOT NULL COMMENT 'MAC地址2',
    `device1_id` INT COMMENT '设备1',
    `device2_id` INT COMMENT '设备2',
    `conflict_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '冲突时间',
    `resolved` BOOLEAN DEFAULT FALSE COMMENT '是否已解决',
    `resolved_time` DATETIME COMMENT '解决时间',
    `description` VARCHAR(200) COMMENT '备注',
    INDEX `idx_ip_address` (`ip_address`),
    INDEX `idx_resolved` (`resolved`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='IP冲突记录表';

-- 定时任务表
CREATE TABLE IF NOT EXISTS `net_scheduled_task` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '任务ID',
    `name` VARCHAR(100) NOT NULL UNIQUE COMMENT '任务名称',
    `task_type` VARCHAR(50) NOT NULL COMMENT '任务类型: discovery, backup, monitor等',
    `interval_minutes` INT NOT NULL COMMENT '执行间隔(分钟)',
    `community` VARCHAR(100) COMMENT 'SNMP Community',
    `enabled` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `last_run_time` DATETIME COMMENT '最后执行时间',
    `next_run_time` DATETIME COMMENT '下次执行时间',
    `description` VARCHAR(200) COMMENT '任务描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_enabled` (`enabled`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='定时任务表';

-- 网络拓扑图表
CREATE TABLE IF NOT EXISTS `net_topology` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '拓扑图ID',
    `name` VARCHAR(100) NOT NULL COMMENT '拓扑图名称',
    `topology_type` VARCHAR(50) NOT NULL COMMENT '拓扑类型: physical, logical',
    `description` VARCHAR(200) COMMENT '描述',
    `layout_data` TEXT COMMENT '布局数据(JSON)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络拓扑图表';

-- 系统设置表
CREATE TABLE IF NOT EXISTS `net_system_setting` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '设置ID',
    `setting_key` VARCHAR(100) NOT NULL UNIQUE COMMENT '设置键',
    `setting_value` VARCHAR(500) NOT NULL COMMENT '设置值',
    `description` VARCHAR(200) COMMENT '描述',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统设置表';

-- 插入默认系统设置
INSERT INTO `net_system_setting` (`setting_key`, `setting_value`, `description`) VALUES
('snmp_default_community', 'public', '默认SNMP Community'),
('snmp_default_version', 'v2c', '默认SNMP版本'),
('discovery_timeout', '5', '设备发现超时时间(秒)'),
('monitor_interval', '5', '监控间隔(分钟)');
