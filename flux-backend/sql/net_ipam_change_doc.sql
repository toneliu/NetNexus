SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- IPAM子网管理表
CREATE TABLE IF NOT EXISTS `net_subnet` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '子网ID',
    `name` VARCHAR(100) NOT NULL COMMENT '子网名称',
    `network_address` VARCHAR(50) NOT NULL COMMENT '网络地址',
    `prefix_length` INT NOT NULL COMMENT '前缀长度',
    `subnet_mask` VARCHAR(50) NOT NULL COMMENT '子网掩码',
    `gateway` VARCHAR(50) COMMENT '网关地址',
    `vlan_id` INT COMMENT '关联VLAN',
    `parent_id` INT COMMENT '父子网ID',
    `description` TEXT COMMENT '描述',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态',
    `used_count` INT DEFAULT 0 COMMENT '已使用IP数',
    `total_count` INT COMMENT '总IP数',
    `usage_rate` DECIMAL(5,2) DEFAULT 0 COMMENT '使用率(%)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_network` (`network_address`, `prefix_length`),
    INDEX `idx_parent` (`parent_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='IPAM子网管理表';

-- IP地址分配表
CREATE TABLE IF NOT EXISTS `net_ip_allocation` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '分配ID',
    `subnet_id` INT NOT NULL COMMENT '子网ID',
    `ip_address` VARCHAR(50) NOT NULL COMMENT 'IP地址',
    `hostname` VARCHAR(100) COMMENT '主机名',
    `mac_address` VARCHAR(50) COMMENT 'MAC地址',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `assignment_type` VARCHAR(20) DEFAULT 'static' COMMENT '分配类型: static, dynamic, reserved',
    `status` VARCHAR(20) DEFAULT 'allocated' COMMENT '状态: allocated, available, reserved',
    `assigned_to` VARCHAR(100) COMMENT '分配给',
    `department` VARCHAR(100) COMMENT '部门',
    `description` TEXT COMMENT '描述',
    `lease_start` DATETIME COMMENT '租约开始',
    `lease_end` DATETIME COMMENT '租约结束',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY `uk_ip` (`ip_address`),
    INDEX `idx_subnet` (`subnet_id`),
    INDEX `idx_status` (`status`),
    FOREIGN KEY (`subnet_id`) REFERENCES `net_subnet`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='IP地址分配表';

-- 变更管理表
CREATE TABLE IF NOT EXISTS `net_change_request` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '变更ID',
    `change_no` VARCHAR(50) NOT NULL UNIQUE COMMENT '变更编号',
    `title` VARCHAR(200) NOT NULL COMMENT '变更标题',
    `change_type` VARCHAR(30) NOT NULL COMMENT '变更类型: config, hardware, software, topology, security',
    `priority` VARCHAR(10) DEFAULT 'medium' COMMENT '优先级: low, medium, high, critical',
    `device_id` INT COMMENT '关联设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `current_config` TEXT COMMENT '当前配置',
    `proposed_config` TEXT COMMENT '变更后配置',
    `change_reason` TEXT COMMENT '变更原因',
    `impact_analysis` TEXT COMMENT '影响分析',
    `rollback_plan` TEXT COMMENT '回滚计划',
    `status` VARCHAR(20) DEFAULT 'draft' COMMENT '状态: draft, pending, approved, rejected, implementing, completed, rolled_back',
    `request_user_id` INT COMMENT '申请人ID',
    `request_user_name` VARCHAR(64) COMMENT '申请人',
    `request_time` DATETIME COMMENT '申请时间',
    `approve_user_id` INT COMMENT '审批人ID',
    `approve_user_name` VARCHAR(64) COMMENT '审批人',
    `approve_time` DATETIME COMMENT '审批时间',
    `approve_remark` TEXT COMMENT '审批备注',
    `implement_time` DATETIME COMMENT '实施时间',
    `implement_by` VARCHAR(64) COMMENT '实施人',
    `complete_time` DATETIME COMMENT '完成时间',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_change_no` (`change_no`),
    INDEX `idx_status` (`status`),
    INDEX `idx_device` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='变更管理表';

-- 变更审批流程表
CREATE TABLE IF NOT EXISTS `net_change_approval` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '审批ID',
    `change_id` INT NOT NULL COMMENT '变更ID',
    `approve_order` INT NOT NULL COMMENT '审批顺序',
    `approve_user_id` INT COMMENT '审批人ID',
    `approve_user_name` VARCHAR(64) COMMENT '审批人',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, approved, rejected',
    `approve_time` DATETIME COMMENT '审批时间',
    `remark` TEXT COMMENT '备注',
    INDEX `idx_change` (`change_id`),
    FOREIGN KEY (`change_id`) REFERENCES `net_change_request`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='变更审批流程表';

-- 网络文档表
CREATE TABLE IF NOT EXISTS `net_document` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '文档ID',
    `title` VARCHAR(200) NOT NULL COMMENT '文档标题',
    `category` VARCHAR(50) NOT NULL COMMENT '分类: topology, config, procedure, troubleshooting, faq',
    `content` LONGTEXT COMMENT '文档内容',
    `tags` VARCHAR(500) COMMENT '标签(逗号分隔)',
    `author` VARCHAR(64) COMMENT '作者',
    `view_count` INT DEFAULT 0 COMMENT '查看次数',
    `is_published` BOOLEAN DEFAULT TRUE COMMENT '是否发布',
    `is_pinned` BOOLEAN DEFAULT FALSE COMMENT '是否置顶',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_category` (`category`),
    FULLTEXT INDEX `ft_content` (`title`, `content`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络文档表';

-- 文档版本表
CREATE TABLE IF NOT EXISTS `net_document_version` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '版本ID',
    `document_id` INT NOT NULL COMMENT '文档ID',
    `version_no` INT NOT NULL COMMENT '版本号',
    `content` LONGTEXT COMMENT '文档内容',
    `change_summary` VARCHAR(500) COMMENT '变更摘要',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_document` (`document_id`),
    FOREIGN KEY (`document_id`) REFERENCES `net_document`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文档版本表';

-- 设备配置快照表（用于差异对比）
CREATE TABLE IF NOT EXISTS `net_config_snapshot` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '快照ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `snapshot_name` VARCHAR(100) COMMENT '快照名称',
    `config_content` LONGTEXT COMMENT '配置内容',
    `config_hash` VARCHAR(64) COMMENT '配置哈希',
    `snapshot_type` VARCHAR(20) DEFAULT 'manual' COMMENT '快照类型: manual, auto, before_change, after_change',
    `change_id` INT COMMENT '关联变更ID',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_hash` (`config_hash`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备配置快照表';

-- 仪表板配置表
CREATE TABLE IF NOT EXISTS `net_dashboard_widget` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '组件ID',
    `user_id` INT COMMENT '用户ID',
    `widget_type` VARCHAR(30) NOT NULL COMMENT '组件类型: chart, table, metric, map, alert',
    `widget_name` VARCHAR(100) NOT NULL COMMENT '组件名称',
    `config` TEXT COMMENT '组件配置(JSON)',
    `position_x` INT DEFAULT 0 COMMENT 'X坐标',
    `position_y` INT DEFAULT 0 COMMENT 'Y坐标',
    `width` INT DEFAULT 6 COMMENT '宽度(1-12)',
    `height` INT DEFAULT 4 COMMENT '高度',
    `is_visible` BOOLEAN DEFAULT TRUE COMMENT '是否可见',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_user` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='仪表板配置表';

-- 插入默认子网
INSERT INTO `net_subnet` (`name`, `network_address`, `prefix_length`, `subnet_mask`, `gateway`, `description`, `total_count`) VALUES
('管理网络', '192.168.1.0', 24, '255.255.255.0', '192.168.1.1', '网络设备管理网络', 254),
('服务器网络', '192.168.2.0', 24, '255.255.255.0', '192.168.2.1', '服务器区网络', 254),
('办公网络', '192.168.3.0', 24, '255.255.255.0', '192.168.3.1', '办公区网络', 254),
('访客网络', '192.168.4.0', 24, '255.255.255.0', '192.168.4.1', '访客网络', 254),
('DMZ网络', '192.168.5.0', 24, '255.255.255.0', '192.168.5.1', 'DMZ区域网络', 254);

-- 插入默认网络文档
INSERT INTO `net_document` (`title`, `category`, `content`, `tags`, `author`, `is_published`) VALUES
('网络拓扑说明', 'topology', '# 网络拓扑说明\n\n## 核心层\n核心交换机：Cisco Catalyst 9300\n\n## 汇聚层\n汇聚交换机：Huawei S6720\n\n## 接入层\n接入交换机：Huawei S5720', '拓扑,核心,汇聚,接入', 'admin', TRUE),
('交换机配置规范', 'config', '# 交换机配置规范\n\n## 命名规范\n- 核心交换机：CORE-SW-01\n- 汇聚交换机：AGG-SW-01\n- 接入交换机：ACC-SW-01\n\n## VLAN规划\n- VLAN 10: 管理VLAN\n- VLAN 20: 服务器VLAN\n- VLAN 30: 办公VLAN', '配置,规范,命名', 'admin', TRUE),
('故障排查手册', 'troubleshooting', '# 故障排查手册\n\n## 网络不通\n1. 检查物理连接\n2. 检查接口状态\n3. 检查VLAN配置\n4. 检查路由表\n\n## 网络慢\n1. 检查带宽使用率\n2. 检查错误包\n3. 检查CPU使用率', '故障,排查,手册', 'admin', TRUE),
('变更管理流程', 'procedure', '# 变更管理流程\n\n## 1. 提交变更\n填写变更申请单\n\n## 2. 审批变更\n技术负责人审批\n\n## 3. 实施变更\n按计划实施\n\n## 4. 验证变更\n验证变更效果\n\n## 5. 关闭变更\n记录变更结果', '变更,流程,管理', 'admin', TRUE);

-- 插入默认仪表板组件
INSERT INTO `net_dashboard_widget` (`user_id`, `widget_type`, `widget_name`, `config`, `position_x`, `position_y`, `width`, `height`) VALUES
(1, 'metric', '设备总数', '{"metric":"device_total","icon":"server","color":"#409eff"}', 0, 0, 3, 2),
(1, 'metric', '在线设备', '{"metric":"device_online","icon":"check","color":"#67c23a"}', 3, 0, 3, 2),
(1, 'metric', '离线设备', '{"metric":"device_offline","icon":"close","color":"#f56c6c"}', 6, 0, 3, 2),
(1, 'metric', '告警数量', '{"metric":"alert_count","icon":"warning","color":"#e6a23c"}', 9, 0, 3, 2),
(1, 'chart', '设备状态分布', '{"chartType":"pie","dataSource":"device_status"}', 0, 2, 6, 4),
(1, 'chart', '带宽使用趋势', '{"chartType":"line","dataSource":"bandwidth_trend","hours":24}', 6, 2, 6, 4),
(1, 'table', '最近告警', '{"dataSource":"recent_alerts","limit":10}', 0, 6, 6, 4),
(1, 'table', '最近变更', '{"dataSource":"recent_changes","limit":10}', 6, 6, 6, 4);
