SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- SLA管理表
CREATE TABLE IF NOT EXISTS `net_sla` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT 'SLA ID',
    `name` VARCHAR(100) NOT NULL COMMENT 'SLA名称',
    `sla_type` VARCHAR(30) NOT NULL COMMENT 'SLA类型: availability, latency, throughput, packet_loss',
    `target_value` DECIMAL(20,4) NOT NULL COMMENT '目标值',
    `target_unit` VARCHAR(20) NOT NULL COMMENT '目标单位',
    `threshold_warning` DECIMAL(20,4) COMMENT '警告阈值',
    `threshold_critical` DECIMAL(20,4) COMMENT '严重阈值',
    `measure_interval` INT DEFAULT 300 COMMENT '测量间隔(秒)',
    `device_id` INT COMMENT '关联设备ID',
    `interface_name` VARCHAR(100) COMMENT '关联接口',
    `service_name` VARCHAR(100) COMMENT '服务名称',
    `customer_name` VARCHAR(100) COMMENT '客户名称',
    `contract_no` VARCHAR(50) COMMENT '合同编号',
    `start_date` DATE COMMENT '开始日期',
    `end_date` DATE COMMENT '结束日期',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, suspended, expired',
    `description` TEXT COMMENT '描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_sla_type` (`sla_type`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='SLA管理表';

-- SLA测量数据表
CREATE TABLE IF NOT EXISTS `net_sla_measure` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '测量ID',
    `sla_id` INT NOT NULL COMMENT 'SLA ID',
    `measure_time` DATETIME NOT NULL COMMENT '测量时间',
    `measured_value` DECIMAL(20,4) COMMENT '测量值',
    `target_value` DECIMAL(20,4) COMMENT '目标值',
    `compliance` BOOLEAN COMMENT '是否达标',
    `deviation` DECIMAL(10,2) COMMENT '偏差(%)',
    `raw_data` TEXT COMMENT '原始数据(JSON)',
    INDEX `idx_sla` (`sla_id`),
    INDEX `idx_measure_time` (`measure_time`),
    FOREIGN KEY (`sla_id`) REFERENCES `net_sla`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='SLA测量数据表';

-- SLA报告表
CREATE TABLE IF NOT EXISTS `net_sla_report` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '报告ID',
    `sla_id` INT NOT NULL COMMENT 'SLA ID',
    `report_period` VARCHAR(20) NOT NULL COMMENT '报告周期: daily, weekly, monthly',
    `period_start` DATE NOT NULL COMMENT '周期开始',
    `period_end` DATE NOT NULL COMMENT '周期结束',
    `total_measurements` INT COMMENT '总测量次数',
    `compliant_count` INT COMMENT '达标次数',
    `compliance_rate` DECIMAL(5,2) COMMENT '达标率(%)',
    `avg_value` DECIMAL(20,4) COMMENT '平均值',
    `min_value` DECIMAL(20,4) COMMENT '最小值',
    `max_value` DECIMAL(20,4) COMMENT '最大值',
    `violation_count` INT DEFAULT 0 COMMENT '违规次数',
    `violation_duration` INT DEFAULT 0 COMMENT '违规时长(秒)',
    `status` VARCHAR(20) DEFAULT 'generated' COMMENT '状态',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_sla` (`sla_id`),
    INDEX `idx_period` (`period_start`, `period_end`),
    FOREIGN KEY (`sla_id`) REFERENCES `net_sla`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='SLA报告表';

-- QoS策略表
CREATE TABLE IF NOT EXISTS `net_qos_policy` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '策略ID',
    `name` VARCHAR(100) NOT NULL COMMENT '策略名称',
    `policy_type` VARCHAR(30) NOT NULL COMMENT '策略类型: marking, queuing, shaping, policing',
    `priority` INT DEFAULT 0 COMMENT '优先级',
    `device_id` INT COMMENT '关联设备ID',
    `interface_name` VARCHAR(100) COMMENT '关联接口',
    `match_conditions` TEXT COMMENT '匹配条件(JSON)',
    `action_config` TEXT COMMENT '动作配置(JSON)',
    `bandwidth_limit` DECIMAL(20,2) COMMENT '带宽限制(Mbps)',
    `burst_size` INT COMMENT '突发大小(KB)',
    `dscp_marking` VARCHAR(20) COMMENT 'DSCP标记',
    `queue_type` VARCHAR(20) COMMENT '队列类型: fifo, pq, cq, wfq, cbwfq, llq',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `description` TEXT COMMENT '描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_policy_type` (`policy_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='QoS策略表';

-- QoS统计表
CREATE TABLE IF NOT EXISTS `net_qos_stats` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '统计ID',
    `policy_id` INT NOT NULL COMMENT '策略ID',
    `device_id` INT COMMENT '设备ID',
    `interface_name` VARCHAR(100) COMMENT '接口名称',
    `matched_packets` BIGINT DEFAULT 0 COMMENT '匹配包数',
    `matched_bytes` BIGINT DEFAULT 0 COMMENT '匹配字节数',
    `dropped_packets` BIGINT DEFAULT 0 COMMENT '丢弃包数',
    `dropped_bytes` BIGINT DEFAULT 0 COMMENT '丢弃字节数',
    `queued_packets` BIGINT DEFAULT 0 COMMENT '队列包数',
    `queue_drops` BIGINT DEFAULT 0 COMMENT '队列丢弃',
    `collect_time` DATETIME NOT NULL COMMENT '采集时间',
    INDEX `idx_policy` (`policy_id`),
    INDEX `idx_collect_time` (`collect_time`),
    FOREIGN KEY (`policy_id`) REFERENCES `net_qos_policy`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='QoS统计表';

-- NAT规则表
CREATE TABLE IF NOT EXISTS `net_nat_rule` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '规则ID',
    `name` VARCHAR(100) NOT NULL COMMENT '规则名称',
    `nat_type` VARCHAR(20) NOT NULL COMMENT 'NAT类型: static, dynamic, pat, twice',
    `direction` VARCHAR(10) NOT NULL COMMENT '方向: inside, outside',
    `device_id` INT COMMENT '关联设备ID',
    `inside_local` VARCHAR(100) COMMENT '内部本地地址',
    `inside_global` VARCHAR(100) COMMENT '内部全局地址',
    `outside_local` VARCHAR(100) COMMENT '外部本地地址',
    `outside_global` VARCHAR(100) COMMENT '外部全局地址',
    `protocol` VARCHAR(10) COMMENT '协议',
    `local_port` INT COMMENT '本地端口',
    `global_port` INT COMMENT '全局端口',
    `acl_number` INT COMMENT 'ACL编号',
    `pool_name` VARCHAR(50) COMMENT '地址池名称',
    `hit_count` BIGINT DEFAULT 0 COMMENT '命中次数',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `description` TEXT COMMENT '描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_nat_type` (`nat_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='NAT规则表';

-- NAT转换记录表
CREATE TABLE IF NOT EXISTS `net_nat_translation` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `rule_id` INT COMMENT '规则ID',
    `device_id` INT COMMENT '设备ID',
    `protocol` VARCHAR(10) COMMENT '协议',
    `inside_local` VARCHAR(100) COMMENT '内部本地',
    `inside_local_port` INT COMMENT '内部本地端口',
    `inside_global` VARCHAR(100) COMMENT '内部全局',
    `inside_global_port` INT COMMENT '内部全局端口',
    `outside_local` VARCHAR(100) COMMENT '外部本地',
    `outside_global` VARCHAR(100) COMMENT '外部全局',
    `status` VARCHAR(20) COMMENT '状态',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_rule` (`rule_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='NAT转换记录表';

-- VPN隧道表
CREATE TABLE IF NOT EXISTS `net_vpn_tunnel` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '隧道ID',
    `name` VARCHAR(100) NOT NULL COMMENT '隧道名称',
    `vpn_type` VARCHAR(20) NOT NULL COMMENT 'VPN类型: ipsec, ssl, mpls, gre, l2tp, pptp',
    `device_id` INT COMMENT '关联设备ID',
    `local_endpoint` VARCHAR(50) COMMENT '本地端点IP',
    `remote_endpoint` VARCHAR(50) COMMENT '远端端点IP',
    `local_subnet` VARCHAR(100) COMMENT '本地子网',
    `remote_subnet` VARCHAR(100) COMMENT '远端子网',
    `pre_shared_key` VARCHAR(200) COMMENT '预共享密钥',
    `encryption` VARCHAR(50) COMMENT '加密算法',
    `authentication` VARCHAR(50) COMMENT '认证算法',
    `dh_group` INT COMMENT 'DH组',
    `ike_version` INT DEFAULT 2 COMMENT 'IKE版本',
    `lifetime` INT COMMENT '生存时间(秒)',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, inactive, connecting, disconnected',
    `bytes_in` BIGINT DEFAULT 0 COMMENT '入字节数',
    `bytes_out` BIGINT DEFAULT 0 COMMENT '出字节数',
    `established_time` DATETIME COMMENT '建立时间',
    `last_activity` DATETIME COMMENT '最后活动',
    `description` TEXT COMMENT '描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_vpn_type` (`vpn_type`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='VPN隧道表';

-- VPN连接日志表
CREATE TABLE IF NOT EXISTS `net_vpn_log` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    `tunnel_id` INT COMMENT '隧道ID',
    `event_type` VARCHAR(30) COMMENT '事件类型: establish, disconnect, rekey, error',
    `local_endpoint` VARCHAR(50) COMMENT '本地端点',
    `remote_endpoint` VARCHAR(50) COMMENT '远端端点',
    `message` TEXT COMMENT '事件消息',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_tunnel` (`tunnel_id`),
    INDEX `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='VPN连接日志表';

-- 负载均衡虚拟服务表
CREATE TABLE IF NOT EXISTS `net_lb_virtual_service` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '服务ID',
    `name` VARCHAR(100) NOT NULL COMMENT '服务名称',
    `vip` VARCHAR(50) NOT NULL COMMENT '虚拟IP',
    `vport` INT NOT NULL COMMENT '虚拟端口',
    `protocol` VARCHAR(10) DEFAULT 'tcp' COMMENT '协议',
    `lb_method` VARCHAR(20) DEFAULT 'roundrobin' COMMENT '负载均衡方法: roundrobin, leastconn, source, uri',
    `persistence` VARCHAR(20) COMMENT '会话保持: sourceip, cookie, none',
    `health_check` TEXT COMMENT '健康检查配置(JSON)',
    `max_connections` INT COMMENT '最大连接数',
    `current_connections` INT DEFAULT 0 COMMENT '当前连接数',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, inactive, down',
    `description` TEXT COMMENT '描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_vip` (`vip`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='负载均衡虚拟服务表';

-- 负载均衡后端服务器表
CREATE TABLE IF NOT EXISTS `net_lb_real_server` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '服务器ID',
    `service_id` INT NOT NULL COMMENT '虚拟服务ID',
    `name` VARCHAR(100) COMMENT '服务器名称',
    `ip_address` VARCHAR(50) NOT NULL COMMENT '服务器IP',
    `port` INT NOT NULL COMMENT '服务器端口',
    `weight` INT DEFAULT 100 COMMENT '权重',
    `max_connections` INT COMMENT '最大连接数',
    `current_connections` INT DEFAULT 0 COMMENT '当前连接数',
    `health_status` VARCHAR(20) DEFAULT 'unknown' COMMENT '健康状态: healthy, unhealthy, unknown',
    `last_check_time` DATETIME COMMENT '最后检查时间',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, inactive, disabled',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_service` (`service_id`),
    INDEX `idx_health_status` (`health_status`),
    FOREIGN KEY (`service_id`) REFERENCES `net_lb_virtual_service`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='负载均衡后端服务器表';

-- 负载均衡统计表
CREATE TABLE IF NOT EXISTS `net_lb_stats` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '统计ID',
    `service_id` INT COMMENT '虚拟服务ID',
    `server_id` INT COMMENT '服务器ID',
    `total_connections` BIGINT DEFAULT 0 COMMENT '总连接数',
    `active_connections` INT DEFAULT 0 COMMENT '活跃连接数',
    `total_bytes_in` BIGINT DEFAULT 0 COMMENT '总入字节数',
    `total_bytes_out` BIGINT DEFAULT 0 COMMENT '总出字节数',
    `total_packets_in` BIGINT DEFAULT 0 COMMENT '总入包数',
    `total_packets_out` BIGINT DEFAULT 0 COMMENT '总出包数',
    `response_time` DECIMAL(10,2) COMMENT '响应时间(ms)',
    `collect_time` DATETIME NOT NULL COMMENT '采集时间',
    INDEX `idx_service` (`service_id`),
    INDEX `idx_server` (`server_id`),
    INDEX `idx_collect_time` (`collect_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='负载均衡统计表';

-- 插入默认SLA
INSERT INTO `net_sla` (`name`, `sla_type`, `target_value`, `target_unit`, `threshold_warning`, `threshold_critical`, `service_name`, `customer_name`, `status`) VALUES
('核心链路可用性', 'availability', 99.99, '%', 99.90, 99.50, '核心网络', '内部', 'active'),
('互联网带宽', 'throughput', 1000, 'Mbps', 800, 500, '互联网接入', '内部', 'active'),
('视频业务延迟', 'latency', 50, 'ms', 80, 100, '视频会议', '内部', 'active'),
('VoIP丢包率', 'packet_loss', 0.50, '%', 1.00, 2.00, 'VoIP', '内部', 'active');

-- 插入默认QoS策略
INSERT INTO `net_qos_policy` (`name`, `policy_type`, `priority`, `match_conditions`, `action_config`, `bandwidth_limit`, `dscp_marking`, `queue_type`, `description`) VALUES
('VoIP优先', 'marking', 1, '{"protocol":"udp","port_range":"16384-32767"}', '{"action":"mark","dscp":"ef"}', 10.00, 'ef', 'llq', 'VoIP流量标记为EF，优先队列'),
('视频业务保障', 'queuing', 2, '{"protocol":"udp","port_range":"554-555"}', '{"action":"guarantee","bandwidth":"30%"}', 300.00, 'af41', 'cbwfq', '视频业务保障30%带宽'),
('业务系统保障', 'queuing', 3, '{"app_group":"business"}', '{"action":"guarantee","bandwidth":"40%"}', 400.00, 'af21', 'cbwfq', '业务系统保障40%带宽'),
('默认流量', 'queuing', 10, '{"match_all":true}', '{"action":"fair_queue"}', NULL, 'be', 'wfq', '默认流量公平队列'),
('P2P限速', 'policing', 5, '{"app_group":"p2p"}', '{"action":"drop_exceed"}', 50.00, NULL, NULL, 'P2P流量限速50Mbps');

-- 插入默认NAT规则
INSERT INTO `net_nat_rule` (`name`, `nat_type`, `direction`, `inside_local`, `inside_global`, `protocol`, `description`) VALUES
('办公区NAT', 'pat', 'inside', '192.168.3.0/24', '203.0.113.1', 'tcp', '办公区地址转换'),
('服务器区NAT', 'static', 'inside', '192.168.2.10', '203.0.113.10', NULL, 'Web服务器静态NAT'),
('访客网络NAT', 'pat', 'inside', '192.168.4.0/24', '203.0.113.2', 'tcp', '访客网络地址转换');

-- 插入默认VPN隧道
INSERT INTO `net_vpn_tunnel` (`name`, `vpn_type`, `local_endpoint`, `remote_endpoint`, `local_subnet`, `remote_subnet`, `encryption`, `authentication`, `dh_group`, `lifetime`, `status`, `description`) VALUES
('总部-分部1 IPSEC', 'ipsec', '203.0.113.1', '198.51.100.1', '192.168.0.0/16', '10.0.0.0/8', 'aes-256', 'sha256', 14, 86400, 'active', '总部到分部1的IPSEC VPN'),
('远程访问VPN', 'ssl', '203.0.113.1', NULL, NULL, NULL, 'aes-256', 'sha256', NULL, 28800, 'active', '远程用户SSL VPN接入'),
('GRE隧道', 'gre', '203.0.113.1', '198.51.100.2', '192.168.0.0/16', '172.16.0.0/12', NULL, NULL, NULL, NULL, 'active', 'GRE隧道用于组播');

-- 插入默认负载均衡虚拟服务
INSERT INTO `net_lb_virtual_service` (`name`, `vip`, `vport`, `protocol`, `lb_method`, `persistence`, `health_check`, `max_connections`, `description`) VALUES
('Web服务', '10.0.0.100', 80, 'tcp', 'roundrobin', 'sourceip', '{"type":"http","path":"/health","interval":10,"timeout":5}', 10000, 'Web服务器负载均衡'),
('API服务', '10.0.0.101', 443, 'tcp', 'leastconn', 'sourceip', '{"type":"https","path":"/api/health","interval":10,"timeout":5}', 5000, 'API服务器负载均衡'),
('数据库只读', '10.0.0.102', 3306, 'tcp', 'roundrobin', 'sourceip', '{"type":"tcp","interval":10,"timeout":5}', 1000, 'MySQL只读负载均衡');

-- 插入默认后端服务器
INSERT INTO `net_lb_real_server` (`service_id`, `name`, `ip_address`, `port`, `weight`, `health_status`, `status`) VALUES
(1, 'Web-Server-1', '192.168.2.11', 80, 100, 'healthy', 'active'),
(1, 'Web-Server-2', '192.168.2.12', 80, 100, 'healthy', 'active'),
(1, 'Web-Server-3', '192.168.2.13', 80, 100, 'healthy', 'active'),
(2, 'API-Server-1', '192.168.2.21', 443, 100, 'healthy', 'active'),
(2, 'API-Server-2', '192.168.2.22', 443, 100, 'healthy', 'active'),
(3, 'MySQL-Slave-1', '192.168.2.31', 3306, 100, 'healthy', 'active'),
(3, 'MySQL-Slave-2', '192.168.2.32', 3306, 100, 'healthy', 'active');
