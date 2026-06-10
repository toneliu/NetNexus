SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 配置对比记录表
CREATE TABLE IF NOT EXISTS `net_config_diff` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '对比ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `config_a_id` INT COMMENT '配置A ID',
    `config_b_id` INT COMMENT '配置B ID',
    `config_a_name` VARCHAR(100) COMMENT '配置A名称',
    `config_b_name` VARCHAR(100) COMMENT '配置B名称',
    `diff_type` VARCHAR(20) NOT NULL COMMENT '对比类型: version, snapshot, baseline',
    `total_lines_a` INT COMMENT '配置A总行数',
    `total_lines_b` INT COMMENT '配置B总行数',
    `added_lines` INT DEFAULT 0 COMMENT '新增行数',
    `removed_lines` INT DEFAULT 0 COMMENT '删除行数',
    `changed_lines` INT DEFAULT 0 COMMENT '修改行数',
    `similarity` DECIMAL(5,2) COMMENT '相似度(%)',
    `diff_content` LONGTEXT COMMENT '差异内容(JSON)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_diff_type` (`diff_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置对比记录表';

-- 批量操作任务表
CREATE TABLE IF NOT EXISTS `net_batch_operation` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '任务ID',
    `operation_name` VARCHAR(100) NOT NULL COMMENT '操作名称',
    `operation_type` VARCHAR(30) NOT NULL COMMENT '操作类型: reboot, backup, config, firmware, ping, discover',
    `device_ids` TEXT NOT NULL COMMENT '设备ID列表(JSON)',
    `device_count` INT DEFAULT 0 COMMENT '设备数量',
    `parameters` TEXT COMMENT '操作参数(JSON)',
    `execution_mode` VARCHAR(20) DEFAULT 'parallel' COMMENT '执行模式: parallel, sequential',
    `max_concurrent` INT DEFAULT 10 COMMENT '最大并发数',
    `timeout_seconds` INT DEFAULT 300 COMMENT '超时时间(秒)',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, running, completed, failed, cancelled',
    `success_count` INT DEFAULT 0 COMMENT '成功数',
    `failed_count` INT DEFAULT 0 COMMENT '失败数',
    `skip_count` INT DEFAULT 0 COMMENT '跳过数',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_operation_type` (`operation_type`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='批量操作任务表';

-- 批量操作详情表
CREATE TABLE IF NOT EXISTS `net_batch_operation_detail` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '详情ID',
    `operation_id` INT NOT NULL COMMENT '操作ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `device_ip` VARCHAR(50) COMMENT '设备IP',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, running, success, failed, skipped, timeout',
    `output` TEXT COMMENT '执行输出',
    `error_msg` TEXT COMMENT '错误信息',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    INDEX `idx_operation` (`operation_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_status` (`status`),
    FOREIGN KEY (`operation_id`) REFERENCES `net_batch_operation`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='批量操作详情表';

-- 网络诊断工具记录表
CREATE TABLE IF NOT EXISTS `net_diagnostic_tool` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '诊断ID',
    `tool_type` VARCHAR(20) NOT NULL COMMENT '工具类型: ping, traceroute, dns, port_scan, snmp_test, ssh_test',
    `target` VARCHAR(200) NOT NULL COMMENT '目标(主机名/IP)',
    `parameters` TEXT COMMENT '参数(JSON)',
    `result` TEXT COMMENT '结果(JSON)',
    `status` VARCHAR(20) DEFAULT 'success' COMMENT '状态: success, failed, timeout',
    `duration` INT COMMENT '耗时(ms)',
    `execute_by` VARCHAR(64) COMMENT '执行者',
    `execute_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '执行时间',
    INDEX `idx_tool_type` (`tool_type`),
    INDEX `idx_execute_time` (`execute_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络诊断工具记录表';

-- 设备资产表（增强版）
CREATE TABLE IF NOT EXISTS `net_asset` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '资产ID',
    `asset_code` VARCHAR(50) NOT NULL UNIQUE COMMENT '资产编号',
    `asset_name` VARCHAR(200) NOT NULL COMMENT '资产名称',
    `asset_type` VARCHAR(30) NOT NULL COMMENT '资产类型: network_device, server, storage, other',
    `device_id` INT COMMENT '关联设备ID',
    `brand` VARCHAR(100) COMMENT '品牌',
    `model` VARCHAR(100) COMMENT '型号',
    `serial_number` VARCHAR(100) COMMENT '序列号',
    `specification` TEXT COMMENT '规格参数',
    `purchase_date` DATE COMMENT '采购日期',
    `purchase_price` DECIMAL(15,2) COMMENT '采购价格',
    `supplier` VARCHAR(200) COMMENT '供应商',
    `purchase_order` VARCHAR(100) COMMENT '采购单号',
    `invoice_number` VARCHAR(100) COMMENT '发票号',
    `warranty_start` DATE COMMENT '保修开始日期',
    `warranty_end` DATE COMMENT '保修结束日期',
    `depreciation_method` VARCHAR(20) DEFAULT 'straight_line' COMMENT '折旧方法: straight_line, declining_balance',
    `depreciation_rate` DECIMAL(5,2) COMMENT '折旧率(%)',
    `salvage_value` DECIMAL(15,2) COMMENT '残值',
    `current_value` DECIMAL(15,2) COMMENT '当前价值',
    `location_type` VARCHAR(20) COMMENT '位置类型: room, cabinet, rack',
    `location_id` INT COMMENT '位置ID',
    `location_detail` VARCHAR(200) COMMENT '位置详情',
    `department` VARCHAR(100) COMMENT '使用部门',
    `responsible_person` VARCHAR(64) COMMENT '负责人',
    `status` VARCHAR(20) DEFAULT 'in_use' COMMENT '状态: in_use, idle, maintenance, scrapped, disposed',
    `scrap_date` DATE COMMENT '报废日期',
    `scrap_reason` TEXT COMMENT '报废原因',
    `description` TEXT COMMENT '描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_asset_code` (`asset_code`),
    INDEX `idx_asset_type` (`asset_type`),
    INDEX `idx_status` (`status`),
    INDEX `idx_device` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备资产表';

-- 资产变更记录表
CREATE TABLE IF NOT EXISTS `net_asset_change` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '变更ID',
    `asset_id` INT NOT NULL COMMENT '资产ID',
    `change_type` VARCHAR(30) NOT NULL COMMENT '变更类型: location, status, value, maintenance, assignment',
    `old_value` TEXT COMMENT '原值',
    `new_value` TEXT COMMENT '新值',
    `change_reason` TEXT COMMENT '变更原因',
    `change_by` VARCHAR(64) COMMENT '变更人',
    `change_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '变更时间',
    INDEX `idx_asset` (`asset_id`),
    INDEX `idx_change_time` (`change_time`),
    FOREIGN KEY (`asset_id`) REFERENCES `net_asset`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='资产变更记录表';

-- 知识库分类表
CREATE TABLE IF NOT EXISTS `net_knowledge_category` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '分类ID',
    `name` VARCHAR(100) NOT NULL COMMENT '分类名称',
    `parent_id` INT DEFAULT 0 COMMENT '父分类ID',
    `icon` VARCHAR(50) COMMENT '图标',
    `sort_order` INT DEFAULT 0 COMMENT '排序',
    `description` TEXT COMMENT '描述',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_parent` (`parent_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='知识库分类表';

-- 知识库文章表（增强版）
CREATE TABLE IF NOT EXISTS `net_knowledge_article` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '文章ID',
    `title` VARCHAR(200) NOT NULL COMMENT '标题',
    `category_id` INT COMMENT '分类ID',
    `content` LONGTEXT COMMENT '内容(Markdown)',
    `content_html` LONGTEXT COMMENT '内容(HTML)',
    `summary` VARCHAR(500) COMMENT '摘要',
    `tags` VARCHAR(500) COMMENT '标签(逗号分隔)',
    `author` VARCHAR(64) COMMENT '作者',
    `status` VARCHAR(20) DEFAULT 'published' COMMENT '状态: draft, published, archived',
    `is_pinned` BOOLEAN DEFAULT FALSE COMMENT '是否置顶',
    `is_featured` BOOLEAN DEFAULT FALSE COMMENT '是否精选',
    `view_count` INT DEFAULT 0 COMMENT '查看次数',
    `like_count` INT DEFAULT 0 COMMENT '点赞次数',
    `comment_count` INT DEFAULT 0 COMMENT '评论次数',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_category` (`category_id`),
    INDEX `idx_status` (`status`),
    INDEX `idx_author` (`author`),
    FOREIGN KEY (`category_id`) REFERENCES `net_knowledge_category`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='知识库文章表';

-- 文章附件表
CREATE TABLE IF NOT EXISTS `net_knowledge_attachment` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '附件ID',
    `article_id` INT NOT NULL COMMENT '文章ID',
    `file_name` VARCHAR(200) NOT NULL COMMENT '文件名',
    `file_path` VARCHAR(500) NOT NULL COMMENT '文件路径',
    `file_size` BIGINT COMMENT '文件大小',
    `file_type` VARCHAR(50) COMMENT '文件类型',
    `download_count` INT DEFAULT 0 COMMENT '下载次数',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_article` (`article_id`),
    FOREIGN KEY (`article_id`) REFERENCES `net_knowledge_article`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文章附件表';

-- 文章评论表
CREATE TABLE IF NOT EXISTS `net_knowledge_comment` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '评论ID',
    `article_id` INT NOT NULL COMMENT '文章ID',
    `parent_id` INT DEFAULT 0 COMMENT '父评论ID',
    `content` TEXT NOT NULL COMMENT '评论内容',
    `user_id` INT COMMENT '用户ID',
    `user_name` VARCHAR(64) COMMENT '用户名',
    `status` VARCHAR(20) DEFAULT 'visible' COMMENT '状态: visible, hidden, deleted',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_article` (`article_id`),
    FOREIGN KEY (`article_id`) REFERENCES `net_knowledge_article`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文章评论表';

-- 网络文档版本表
CREATE TABLE IF NOT EXISTS `net_knowledge_version` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '版本ID',
    `article_id` INT NOT NULL COMMENT '文章ID',
    `version_no` INT NOT NULL COMMENT '版本号',
    `content` LONGTEXT COMMENT '内容',
    `change_summary` VARCHAR(500) COMMENT '变更摘要',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_article` (`article_id`),
    FOREIGN KEY (`article_id`) REFERENCES `net_knowledge_article`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络文档版本表';

-- 网络设备配置片段表
CREATE TABLE IF NOT EXISTS `net_config_snippet` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '片段ID',
    `name` VARCHAR(100) NOT NULL COMMENT '片段名称',
    `category` VARCHAR(30) NOT NULL COMMENT '分类: interface, vlan, acl, routing, snmp, ntp, other',
    `vendor` VARCHAR(50) COMMENT '厂商',
    `config_content` TEXT NOT NULL COMMENT '配置内容',
    `variables` TEXT COMMENT '变量定义(JSON)',
    `description` TEXT COMMENT '描述',
    `is_public` BOOLEAN DEFAULT TRUE COMMENT '是否公开',
    `use_count` INT DEFAULT 0 COMMENT '使用次数',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_category` (`category`),
    INDEX `idx_vendor` (`vendor`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络设备配置片段表';

-- 网络设备配置历史汇总表
CREATE TABLE IF NOT EXISTS `net_config_history_summary` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '汇总ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `total_versions` INT DEFAULT 0 COMMENT '总版本数',
    `latest_version` INT DEFAULT 0 COMMENT '最新版本号',
    `last_backup_time` DATETIME COMMENT '最后备份时间',
    `last_change_time` DATETIME COMMENT '最后变更时间',
    `last_change_by` VARCHAR(64) COMMENT '最后变更人',
    `config_size` BIGINT COMMENT '配置大小(字节)',
    `config_lines` INT COMMENT '配置行数',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY `uk_device` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络设备配置历史汇总表';

-- 插入默认知识库分类
INSERT INTO `net_knowledge_category` (`name`, `parent_id`, `icon`, `sort_order`) VALUES
('网络架构', 0, 'network', 1),
('设备配置', 0, 'settings', 2),
('故障排查', 0, 'bug', 3),
('安全策略', 0, 'security', 4),
('运维手册', 0, 'book', 5),
('最佳实践', 0, 'star', 6),
('核心层设计', 1, 'server', 1),
('汇聚层设计', 1, 'layers', 2),
('接入层设计', 1, 'computer', 3),
('交换机配置', 2, 'switch', 1),
('路由器配置', 2, 'router', 2),
('防火墙配置', 2, 'shield', 3),
('网络不通', 3, 'warning', 1),
('网络慢', 3, 'clock', 2),
('IP冲突', 3, 'alert', 3);

-- 插入默认知识库文章
INSERT INTO `net_knowledge_article` (`title`, `category_id`, `content`, `summary`, `tags`, `author`, `status`) VALUES
('网络拓扑设计原则', 1, '# 网络拓扑设计原则\n\n## 1. 核心层设计\n核心层是网络的骨干，负责高速数据转发。\n\n### 设计要点\n- 高可用性：双机冗余\n- 高性能：万兆/十万兆链路\n- 简单配置：避免复杂策略\n\n## 2. 汇聚层设计\n汇聚层连接核心层和接入层。\n\n### 设计要点\n- VLAN划分\n- ACL策略\n- QoS配置\n\n## 3. 接入层设计\n接入层直接连接终端设备。\n\n### 设计要点\n- 端口安全\n- VLAN分配\n- PoE供电', '网络三层架构设计原则和最佳实践', '网络架构,设计原则,核心层,汇聚层,接入层', 'admin', 'published'),
('交换机基础配置指南', 10, '# 交换机基础配置指南\n\n## 1. 初始化配置\n```\nsysname Switch-01\n```\n\n## 2. 管理IP配置\n```\nvlan 10\n name Management\ninterface Vlanif10\n ip address 192.168.1.1 255.255.255.0\n```\n\n## 3. SNMP配置\n```\nsnmp-agent community read public\nsnmp-agent sys-info version v2c\n```\n\n## 4. SSH配置\n```\nstelnet server enable\naaa\n local-user admin password irreversible-cipher admin123\n local-user admin service-type ssh\n```', '交换机基础配置完整指南', '交换机,配置,华为,初始化', 'admin', 'published'),
('网络故障排查流程', 13, '# 网络故障排查流程\n\n## 1. 故障确认\n- 确认故障现象\n- 确定影响范围\n- 记录故障时间\n\n## 2. 逐层排查\n\n### 物理层\n- 检查网线连接\n- 检查端口状态\n- 检查光模块\n\n### 数据链路层\n- 检查VLAN配置\n- 检查MAC地址表\n- 检查STP状态\n\n### 网络层\n- 检查IP配置\n- 检查路由表\n- 检查ACL\n\n## 3. 故障定位\n使用工具定位故障点\n\n## 4. 故障修复\n实施修复方案\n\n## 5. 验证确认\n验证故障是否解决', '网络故障标准化排查流程', '故障排查,网络故障,排查流程', 'admin', 'published');

-- 插入默认配置片段
INSERT INTO `net_config_snippet` (`name`, `category`, `vendor`, `config_content`, `variables`, `description`) VALUES
('VLAN配置', 'vlan', NULL, 'vlan {{ vlan_id }}\n name {{ vlan_name }}\n description {{ description }}', '[{"name":"vlan_id","label":"VLAN ID","type":"number","required":true},{"name":"vlan_name","label":"VLAN名称","type":"text","required":true},{"name":"description","label":"描述","type":"text","required":false}]', '标准VLAN配置片段'),
('Access接口', 'interface', NULL, 'interface {{ interface_name }}\n description {{ description }}\n switchport mode access\n switchport access vlan {{ vlan_id }}\n no shutdown', '[{"name":"interface_name","label":"接口名称","type":"text","required":true},{"name":"description","label":"描述","type":"text","required":false},{"name":"vlan_id","label":"VLAN ID","type":"number","required":true}]', 'Access接口配置片段'),
('Trunk接口', 'interface', NULL, 'interface {{ interface_name }}\n description {{ description }}\n switchport mode trunk\n switchport trunk allowed vlan {{ allowed_vlans }}\n no shutdown', '[{"name":"interface_name","label":"接口名称","type":"text","required":true},{"name":"description","label":"描述","type":"text","required":false},{"name":"allowed_vlans","label":"允许VLAN","type":"text","required":true}]', 'Trunk接口配置片段'),
('静态路由', 'routing', NULL, 'ip route-static {{ destination }} {{ mask }} {{ next_hop }}', '[{"name":"destination","label":"目的地址","type":"text","required":true},{"name":"mask","label":"掩码","type":"text","required":true},{"name":"next_hop","label":"下一跳","type":"text","required":true}]', '静态路由配置片段'),
('ACL配置', 'acl', NULL, 'acl number {{ acl_id }}\n rule {{ rule_id }} permit source {{ source_ip }} {{ wildcard }}', '[{"name":"acl_id","label":"ACL编号","type":"number","required":true},{"name":"rule_id","label":"规则ID","type":"number","required":true},{"name":"source_ip","label":"源IP","type":"text","required":true},{"name":"wildcard","label":"通配符","type":"text","required":true}]', 'ACL配置片段');
