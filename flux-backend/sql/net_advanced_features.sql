SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 设备分组表
CREATE TABLE IF NOT EXISTS `net_device_group` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '分组ID',
    `name` VARCHAR(100) NOT NULL COMMENT '分组名称',
    `code` VARCHAR(50) NOT NULL UNIQUE COMMENT '分组编码',
    `parent_id` INT DEFAULT 0 COMMENT '父分组ID',
    `description` TEXT COMMENT '描述',
    `icon` VARCHAR(50) DEFAULT 'folder' COMMENT '图标',
    `sort_order` INT DEFAULT 0 COMMENT '排序',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_code` (`code`),
    INDEX `idx_parent` (`parent_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备分组表';

-- 设备分组关联表
CREATE TABLE IF NOT EXISTS `net_device_group_rel` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    `group_id` INT NOT NULL COMMENT '分组ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    UNIQUE KEY `uk_group_device` (`group_id`, `device_id`),
    INDEX `idx_device` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备分组关联表';

-- 批量命令执行记录表
CREATE TABLE IF NOT EXISTS `net_batch_command` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `batch_name` VARCHAR(100) COMMENT '批次名称',
    `command_key` VARCHAR(50) COMMENT '命令键',
    `command_text` TEXT COMMENT '命令内容',
    `device_ids` TEXT COMMENT '设备ID列表(JSON)',
    `device_count` INT DEFAULT 0 COMMENT '设备数量',
    `success_count` INT DEFAULT 0 COMMENT '成功数量',
    `failed_count` INT DEFAULT 0 COMMENT '失败数量',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, running, completed, failed',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='批量命令执行记录表';

-- 批量命令执行详情表
CREATE TABLE IF NOT EXISTS `net_batch_command_detail` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '详情ID',
    `batch_id` INT NOT NULL COMMENT '批次ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `device_ip` VARCHAR(50) COMMENT '设备IP',
    `command_text` TEXT COMMENT '执行的命令',
    `output` LONGTEXT COMMENT '命令输出',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, running, success, failed, timeout',
    `error_msg` TEXT COMMENT '错误信息',
    `duration` INT COMMENT '耗时(毫秒)',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    INDEX `idx_batch` (`batch_id`),
    INDEX `idx_device` (`device_id`),
    FOREIGN KEY (`batch_id`) REFERENCES `net_batch_command`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='批量命令执行详情表';

-- 用户自定义命令表
CREATE TABLE IF NOT EXISTS `net_user_command` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '命令ID',
    `user_id` INT COMMENT '用户ID',
    `name` VARCHAR(100) NOT NULL COMMENT '命令名称',
    `command_key` VARCHAR(50) COMMENT '命令键',
    `command_text` TEXT NOT NULL COMMENT '命令内容',
    `command_type` VARCHAR(20) DEFAULT 'query' COMMENT '命令类型',
    `description` TEXT COMMENT '描述',
    `is_public` BOOLEAN DEFAULT FALSE COMMENT '是否公开',
    `use_count` INT DEFAULT 0 COMMENT '使用次数',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_user` (`user_id`),
    INDEX `idx_command_key` (`command_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户自定义命令表';

-- 设备标签表
CREATE TABLE IF NOT EXISTS `net_device_tag` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '标签ID',
    `name` VARCHAR(50) NOT NULL COMMENT '标签名称',
    `color` VARCHAR(20) DEFAULT '#409eff' COMMENT '标签颜色',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备标签表';

-- 设备标签关联表
CREATE TABLE IF NOT EXISTS `net_device_tag_rel` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `tag_id` INT NOT NULL COMMENT '标签ID',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    UNIQUE KEY `uk_device_tag` (`device_id`, `tag_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备标签关联表';

-- 配置版本历史表
CREATE TABLE IF NOT EXISTS `net_config_version` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '版本ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `version_no` INT NOT NULL COMMENT '版本号',
    `config_content` LONGTEXT COMMENT '配置内容',
    `config_hash` VARCHAR(64) COMMENT '配置哈希',
    `change_type` VARCHAR(20) COMMENT '变更类型: auto, manual, backup',
    `change_summary` TEXT COMMENT '变更摘要',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_version` (`device_id`, `version_no`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置版本历史表';

-- 插入默认设备分组
INSERT INTO `net_device_group` (`name`, `code`, `description`, `icon`, `sort_order`) VALUES
('核心交换机', 'core_switch', '核心层交换机', 'switch', 1),
('汇聚交换机', 'agg_switch', '汇聚层交换机', 'switch', 2),
('接入交换机', 'access_switch', '接入层交换机', 'switch', 3),
('路由器', 'router', '路由器设备', 'router', 4),
('防火墙', 'firewall', '防火墙设备', 'lock', 5),
('无线AP', 'wireless_ap', '无线接入点', 'wifi', 6);

-- 插入默认标签
INSERT INTO `net_device_tag` (`name`, `color`) VALUES
('生产环境', '#f56c6c'),
('测试环境', '#e6a23c'),
('办公网络', '#409eff'),
('服务器区', '#67c23a'),
('访客网络', '#909399'),
('重要设备', '#f56c6c');

-- 插入默认用户命令
INSERT INTO `net_user_command` (`user_id`, `name`, `command_key`, `command_text`, `command_type`, `description`, `is_public`) VALUES
(1, '查看所有接口状态', 'show_all_interfaces', 'display interface brief', 'query', '查看所有接口的简要状态', TRUE),
(1, '查看光模块信息', 'show_transceiver', 'display transceiver', 'query', '查看光模块信息', TRUE),
(1, '查看MAC地址数量', 'show_mac_count', 'display mac-address count', 'query', '查看MAC地址表记录数', TRUE),
(1, '查看ARP表数量', 'show_arp_count', 'display arp count', 'query', '查看ARP表记录数', TRUE),
(1, '查看日志缓冲区', 'show_log_buffer', 'display logbuffer size 100', 'query', '查看最近100条日志', TRUE),
(1, '清除接口计数器', 'clear_counters', 'reset counters interface all', 'config', '清除所有接口计数器', TRUE),
(1, '保存配置', 'save_config', 'save', 'config', '保存当前配置', TRUE),
(1, '查看设备运行时间', 'show_uptime', 'display version | include uptime', 'query', '查看设备运行时间', TRUE);
