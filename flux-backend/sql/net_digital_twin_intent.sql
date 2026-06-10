SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 网络数字孪生表
CREATE TABLE IF NOT EXISTS `net_digital_twin` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '孪生ID',
    `name` VARCHAR(100) NOT NULL COMMENT '孪生名称',
    `description` TEXT COMMENT '描述',
    `twin_type` VARCHAR(30) NOT NULL COMMENT '孪生类型: network, device, service',
    `source_id` INT COMMENT '源对象ID',
    `source_type` VARCHAR(30) COMMENT '源对象类型',
    `topology_data` LONGTEXT COMMENT '拓扑数据(JSON)',
    `config_data` TEXT COMMENT '配置数据(JSON)',
    `state_data` TEXT COMMENT '状态数据(JSON)',
    `sync_interval` INT DEFAULT 300 COMMENT '同步间隔(秒)',
    `last_sync_time` DATETIME COMMENT '最后同步时间',
    `sync_status` VARCHAR(20) COMMENT '同步状态',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_twin_type` (`twin_type`),
    INDEX `idx_source` (`source_type`, `source_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络数字孪生表';

-- 孪生仿真记录表
CREATE TABLE IF NOT EXISTS `net_twin_simulation` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '仿真ID',
    `twin_id` INT NOT NULL COMMENT '孪生ID',
    `simulation_name` VARCHAR(100) COMMENT '仿真名称',
    `scenario` TEXT COMMENT '仿真场景(JSON)',
    `parameters` TEXT COMMENT '仿真参数(JSON)',
    `result_data` TEXT COMMENT '仿真结果(JSON)',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, running, completed, failed',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_twin` (`twin_id`),
    FOREIGN KEY (`twin_id`) REFERENCES `net_digital_twin`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='孪生仿真记录表';

-- 意图网络表
CREATE TABLE IF NOT EXISTS `net_intent` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '意图ID',
    `name` VARCHAR(100) NOT NULL COMMENT '意图名称',
    `intent_type` VARCHAR(30) NOT NULL COMMENT '意图类型: connectivity, security, performance, availability',
    `priority` VARCHAR(10) DEFAULT 'medium' COMMENT '优先级: low, medium, high, critical',
    `description` TEXT COMMENT '意图描述',
    `intent_expression` TEXT COMMENT '意图表达式(JSON)',
    `target_state` TEXT COMMENT '目标状态(JSON)',
    `current_state` TEXT COMMENT '当前状态(JSON)',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, achieved, violated, inactive',
    `compliance_rate` DECIMAL(5,2) COMMENT '合规率(%)',
    `last_check_time` DATETIME COMMENT '最后检查时间',
    `violation_count` INT DEFAULT 0 COMMENT '违规次数',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_intent_type` (`intent_type`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='意图网络表';

-- 意图执行记录表
CREATE TABLE IF NOT EXISTS `net_intent_execution` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '执行ID',
    `intent_id` INT NOT NULL COMMENT '意图ID',
    `execution_type` VARCHAR(20) NOT NULL COMMENT '执行类型: enforce, verify, remediate',
    `action_taken` TEXT COMMENT '执行的动作',
    `result` VARCHAR(20) COMMENT '结果: success, failed, partial',
    `output` TEXT COMMENT '执行输出',
    `error_msg` TEXT COMMENT '错误信息',
    `execute_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '执行时间',
    `execute_by` VARCHAR(64) COMMENT '执行者',
    INDEX `idx_intent` (`intent_id`),
    FOREIGN KEY (`intent_id`) REFERENCES `net_intent`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='意图执行记录表';

-- 闭环自动化表
CREATE TABLE IF NOT EXISTS `net_closed_loop` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '闭环ID',
    `name` VARCHAR(100) NOT NULL COMMENT '闭环名称',
    `description` TEXT COMMENT '描述',
    `monitor_metric` VARCHAR(50) NOT NULL COMMENT '监控指标',
    `monitor_condition` TEXT COMMENT '监控条件(JSON)',
    `analysis_type` VARCHAR(30) COMMENT '分析类型: threshold, trend, anomaly, ml',
    `analysis_config` TEXT COMMENT '分析配置(JSON)',
    `action_type` VARCHAR(30) NOT NULL COMMENT '动作类型: command, script, workflow, notify',
    `action_config` TEXT COMMENT '动作配置(JSON)',
    `feedback_type` VARCHAR(20) COMMENT '反馈类型: metric, status, manual',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `execution_count` INT DEFAULT 0 COMMENT '执行次数',
    `success_rate` DECIMAL(5,2) DEFAULT 0 COMMENT '成功率(%)',
    `last_execute_time` DATETIME COMMENT '最后执行时间',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='闭环自动化表';

-- 闭环执行记录表
CREATE TABLE IF NOT EXISTS `net_closed_loop_log` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    `loop_id` INT NOT NULL COMMENT '闭环ID',
    `trigger_value` TEXT COMMENT '触发值',
    `analysis_result` TEXT COMMENT '分析结果',
    `action_taken` TEXT COMMENT '执行动作',
    `feedback_value` TEXT COMMENT '反馈值',
    `result` VARCHAR(20) COMMENT '结果: success, failed, skipped',
    `duration` INT COMMENT '耗时(秒)',
    `execute_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '执行时间',
    INDEX `idx_loop` (`loop_id`),
    FOREIGN KEY (`loop_id`) REFERENCES `net_closed_loop`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='闭环执行记录表';

-- 备件管理表
CREATE TABLE IF NOT EXISTS `net_spare_part` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '备件ID',
    `name` VARCHAR(100) NOT NULL COMMENT '备件名称',
    `part_number` VARCHAR(50) COMMENT '备件编号',
    `category` VARCHAR(30) NOT NULL COMMENT '分类: switch, router, firewall, module, cable, power, fan, other',
    `vendor` VARCHAR(100) COMMENT '供应商',
    `model` VARCHAR(100) COMMENT '型号',
    `specification` TEXT COMMENT '规格说明',
    `quantity` INT DEFAULT 0 COMMENT '库存数量',
    `min_quantity` INT DEFAULT 1 COMMENT '最低库存量',
    `location` VARCHAR(200) COMMENT '存放位置',
    `unit_price` DECIMAL(12,2) COMMENT '单价',
    `total_value` DECIMAL(12,2) COMMENT '总价值',
    `status` VARCHAR(20) DEFAULT 'available' COMMENT '状态: available, reserved, damaged, expired',
    `warranty_date` DATE COMMENT '保修到期',
    `purchase_date` DATE COMMENT '采购日期',
    `supplier` VARCHAR(200) COMMENT '供应商信息',
    `description` TEXT COMMENT '描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_category` (`category`),
    INDEX `idx_part_number` (`part_number`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='备件管理表';

-- 备件出入库记录表
CREATE TABLE IF NOT EXISTS `net_spare_part_log` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `part_id` INT NOT NULL COMMENT '备件ID',
    `operation` VARCHAR(20) NOT NULL COMMENT '操作: in, out, adjust',
    `quantity` INT NOT NULL COMMENT '数量',
    `before_quantity` INT COMMENT '操作前数量',
    `after_quantity` INT COMMENT '操作后数量',
    `reason` TEXT COMMENT '原因',
    `related_device_id` INT COMMENT '关联设备ID',
    `related_device_name` VARCHAR(100) COMMENT '关联设备名称',
    `operator` VARCHAR(64) COMMENT '操作人',
    `operate_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    INDEX `idx_part` (`part_id`),
    INDEX `idx_operation` (`operation`),
    FOREIGN KEY (`part_id`) REFERENCES `net_spare_part`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='备件出入库记录表';

-- 供应商管理表
CREATE TABLE IF NOT EXISTS `net_vendor` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '供应商ID',
    `name` VARCHAR(100) NOT NULL COMMENT '供应商名称',
    `code` VARCHAR(50) UNIQUE COMMENT '供应商编码',
    `contact_person` VARCHAR(64) COMMENT '联系人',
    `contact_phone` VARCHAR(20) COMMENT '联系电话',
    `contact_email` VARCHAR(100) COMMENT '联系邮箱',
    `address` VARCHAR(200) COMMENT '地址',
    `website` VARCHAR(200) COMMENT '网站',
    `vendor_type` VARCHAR(30) COMMENT '供应商类型: manufacturer, distributor, integrator, service',
    `product_categories` TEXT COMMENT '产品类别(JSON)',
    `service_level` VARCHAR(20) COMMENT '服务等级: basic, standard, premium',
    `contract_start` DATE COMMENT '合同开始日期',
    `contract_end` DATE COMMENT '合同结束日期',
    `rating` DECIMAL(3,1) COMMENT '评分(1-5)',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, inactive, blacklisted',
    `description` TEXT COMMENT '描述',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_code` (`code`),
    INDEX `idx_vendor_type` (`vendor_type`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='供应商管理表';

-- 供应商合同表
CREATE TABLE IF NOT EXISTS `net_vendor_contract` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '合同ID',
    `vendor_id` INT NOT NULL COMMENT '供应商ID',
    `contract_no` VARCHAR(50) NOT NULL COMMENT '合同编号',
    `contract_name` VARCHAR(200) NOT NULL COMMENT '合同名称',
    `contract_type` VARCHAR(30) COMMENT '合同类型: purchase, maintenance, service, sla',
    `amount` DECIMAL(15,2) COMMENT '合同金额',
    `start_date` DATE COMMENT '开始日期',
    `end_date` DATE COMMENT '结束日期',
    `payment_terms` TEXT COMMENT '付款条款',
    `service_terms` TEXT COMMENT '服务条款',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: draft, active, expired, terminated',
    `attachment_path` VARCHAR(500) COMMENT '附件路径',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_vendor` (`vendor_id`),
    INDEX `idx_contract_no` (`contract_no`),
    FOREIGN KEY (`vendor_id`) REFERENCES `net_vendor`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='供应商合同表';

-- 插入默认数字孪生
INSERT INTO `net_digital_twin` (`name`, `description`, `twin_type`, `sync_interval`, `is_active`) VALUES
('核心网络孪生', '核心网络设备的数字镜像', 'network', 60, TRUE),
('数据中心孪生', '数据中心网络的数字镜像', 'network', 300, TRUE),
('办公网络孪生', '办公网络的数字镜像', 'network', 600, TRUE);

-- 插入默认意图
INSERT INTO `net_intent` (`name`, `intent_type`, `priority`, `description`, `intent_expression`, `status`, `compliance_rate`) VALUES
('核心链路高可用', 'availability', 'critical', '确保核心链路99.99%可用', '{"target":"core_links","availability":99.99}', 'active', 99.95),
('服务器区安全隔离', 'security', 'high', '服务器区与其他区域完全隔离', '{"source":"server_zone","target":"other_zones","action":"deny"}', 'active', 100.00),
('视频业务低延迟', 'performance', 'high', '视频业务延迟小于50ms', '{"application":"video","max_latency_ms":50}', 'active', 95.50),
('办公网络连通性', 'connectivity', 'medium', '确保办公网络所有用户可访问互联网', '{"source":"office_zone","target":"internet","action":"allow"}', 'active', 99.80);

-- 插入默认闭环自动化
INSERT INTO `net_closed_loop` (`name`, `description`, `monitor_metric`, `monitor_condition`, `analysis_type`, `action_type`, `action_config`, `is_active`) VALUES
('接口流量自动均衡', '接口流量超过阈值时自动调整', 'interface_bandwidth', '{"threshold":80,"duration":300}', 'threshold', 'command', '{"commands":["interface {{interface}}","load-balance"]}', TRUE),
('设备CPU自动优化', 'CPU使用率过高时自动优化', 'cpu_usage', '{"threshold":90,"duration":600}', 'threshold', 'script', '{"script_id":3}', TRUE),
('链路故障自动切换', '主链路故障时自动切换到备用链路', 'link_status', '{"condition":"down"}', 'threshold', 'command', '{"commands":["interface {{primary_interface}}","shutdown","interface {{backup_interface}}","no shutdown"]}', TRUE),
('安全事件自动响应', '检测到安全事件时自动响应', 'security_event', '{"severity":"critical"}', 'anomaly', 'workflow', '{"workflow_id":3}', TRUE);

-- 插入默认备件
INSERT INTO `net_spare_part` (`name`, `part_number`, `category`, `vendor`, `model`, `quantity`, `min_quantity`, `location`, `unit_price`, `status`) VALUES
('华为S5720交换机', 'HW-S5720-28P', 'switch', 'Huawei', 'S5720-28P-LI', 5, 2, '仓库A-01', 5000.00, 'available'),
('华为S6720交换机', 'HW-S6720-30C', 'switch', 'Huawei', 'S6720-30C-EI', 3, 1, '仓库A-02', 12000.00, 'available'),
('H3C S5560交换机', 'H3C-S5560-30C', 'switch', 'H3C', 'S5560-30C-EI', 4, 2, '仓库A-03', 8000.00, 'available'),
('千兆光模块', 'SFP-1G-SX', 'module', '华为', 'SFP-1000Base-SX', 50, 10, '仓库B-01', 200.00, 'available'),
('万兆光模块', 'SFP-10G-SR', 'module', '华为', 'SFP-10G-SR', 30, 5, '仓库B-02', 800.00, 'available'),
('电源模块', 'PSU-650W', 'power', '华为', 'PSU-650W-AC', 10, 3, '仓库C-01', 1500.00, 'available'),
('风扇模块', 'FAN-60', 'fan', '华为', 'FAN-60MM', 15, 5, '仓库C-02', 300.00, 'available'),
('Cat6网线(3米)', 'CABLE-CAT6-3M', 'cable', '安普', 'CAT6 UTP 3M', 200, 50, '仓库D-01', 15.00, 'available'),
('Cat6网线(5米)', 'CABLE-CAT6-5M', 'cable', '安普', 'CAT6 UTP 5M', 150, 30, '仓库D-02', 20.00, 'available');

-- 插入默认供应商
INSERT INTO `net_vendor` (`name`, `code`, `contact_person`, `contact_phone`, `vendor_type`, `product_categories`, `service_level`, `rating`, `status`) VALUES
('华为技术有限公司', 'V-HW', '张经理', '13800138001', 'manufacturer', '["交换机","路由器","防火墙","光模块"]', 'premium', 4.8, 'active'),
('新华三技术有限公司', 'V-H3C', '李经理', '13800138002', 'manufacturer', '["交换机","路由器","无线AP"]', 'premium', 4.5, 'active'),
('思科系统有限公司', 'V-CSCO', '王经理', '13800138003', 'manufacturer', '["交换机","路由器","防火墙"]', 'premium', 4.7, 'active'),
('锐捷网络股份有限公司', 'V-RJ', '赵经理', '13800138004', 'manufacturer', '["交换机","无线AP"]', 'standard', 4.3, 'active'),
('中兴通讯股份有限公司', 'V-ZTE', '刘经理', '13800138005', 'manufacturer', '["交换机","路由器"]', 'standard', 4.2, 'active'),
('安普网线供应商', 'V-AMP', '陈经理', '13800138006', 'distributor', '["网线","光纤","配线架"]', 'standard', 4.0, 'active');
