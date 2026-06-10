SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- Ansible集成配置表
CREATE TABLE IF NOT EXISTS `net_ansible_config` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '配置ID',
    `name` VARCHAR(100) NOT NULL COMMENT '配置名称',
    `ansible_type` VARCHAR(20) NOT NULL COMMENT '类型: playbook, inventory, role',
    `content` LONGTEXT COMMENT '内容',
    `inventory` TEXT COMMENT '主机清单(JSON)',
    `variables` TEXT COMMENT '变量(JSON)',
    `description` TEXT COMMENT '描述',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_ansible_type` (`ansible_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Ansible集成配置表';

-- Ansible执行记录表
CREATE TABLE IF NOT EXISTS `net_ansible_execution` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '执行ID',
    `config_id` INT COMMENT '配置ID',
    `playbook_name` VARCHAR(100) COMMENT 'Playbook名称',
    `inventory` TEXT COMMENT '执行主机',
    `status` VARCHAR(20) DEFAULT 'running' COMMENT '状态: running, success, failed',
    `output` LONGTEXT COMMENT '执行输出',
    `error_msg` TEXT COMMENT '错误信息',
    `start_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `execute_by` VARCHAR(64) COMMENT '执行人',
    INDEX `idx_config` (`config_id`),
    INDEX `idx_status` (`status`),
    FOREIGN KEY (`config_id`) REFERENCES `net_ansible_config`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Ansible执行记录表';

-- SNMP轮询配置表
CREATE TABLE IF NOT EXISTS `net_snmp_polling` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '轮询ID',
    `name` VARCHAR(100) NOT NULL COMMENT '轮询名称',
    `device_id` INT COMMENT '设备ID(NULL表示所有设备)',
    `polling_type` VARCHAR(30) NOT NULL COMMENT '轮询类型: status, interface, cpu, memory, custom',
    `oid` VARCHAR(200) COMMENT 'OID',
    `community` VARCHAR(100) COMMENT 'SNMP Community',
    `snmp_version` VARCHAR(10) DEFAULT 'v2c' COMMENT 'SNMP版本',
    `interval_seconds` INT DEFAULT 300 COMMENT '轮询间隔(秒)',
    `timeout_seconds` INT DEFAULT 5 COMMENT '超时时间(秒)',
    `retry_count` INT DEFAULT 3 COMMENT '重试次数',
    `threshold_warning` DECIMAL(20,4) COMMENT '警告阈值',
    `threshold_critical` DECIMAL(20,4) COMMENT '严重阈值',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `last_poll_time` DATETIME COMMENT '最后轮询时间',
    `last_poll_status` VARCHAR(20) COMMENT '最后轮询状态',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_polling_type` (`polling_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='SNMP轮询配置表';

-- SNMP轮询结果表
CREATE TABLE IF NOT EXISTS `net_snmp_polling_result` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '结果ID',
    `polling_id` INT NOT NULL COMMENT '轮询ID',
    `device_id` INT COMMENT '设备ID',
    `oid` VARCHAR(200) COMMENT 'OID',
    `value` VARCHAR(500) COMMENT '值',
    `value_type` VARCHAR(20) COMMENT '值类型',
    `status` VARCHAR(20) COMMENT '状态: success, failed, timeout',
    `error_msg` TEXT COMMENT '错误信息',
    `poll_time` DATETIME NOT NULL COMMENT '轮询时间',
    INDEX `idx_polling` (`polling_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_poll_time` (`poll_time`),
    FOREIGN KEY (`polling_id`) REFERENCES `net_snmp_polling`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='SNMP轮询结果表';

-- 配置回滚记录表
CREATE TABLE IF NOT EXISTS `net_config_rollback` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '回滚ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `from_version` INT NOT NULL COMMENT '回滚前版本',
    `to_version` INT NOT NULL COMMENT '回滚到版本',
    `rollback_reason` TEXT COMMENT '回滚原因',
    `rollback_config` LONGTEXT COMMENT '回滚后的配置',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, success, failed',
    `error_msg` TEXT COMMENT '错误信息',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `execute_time` DATETIME COMMENT '执行时间',
    INDEX `idx_device` (`device_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置回滚记录表';

-- 设备备份计划表
CREATE TABLE IF NOT EXISTS `net_backup_schedule` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '计划ID',
    `name` VARCHAR(100) NOT NULL COMMENT '计划名称',
    `device_ids` TEXT COMMENT '设备ID列表(JSON)',
    `device_group_id` INT COMMENT '设备分组ID',
    `backup_type` VARCHAR(20) DEFAULT 'config' COMMENT '备份类型: config, full',
    `schedule_cron` VARCHAR(50) NOT NULL COMMENT 'Cron表达式',
    `retention_days` INT DEFAULT 30 COMMENT '保留天数',
    `max_backups` INT DEFAULT 100 COMMENT '最大备份数',
    `compress` BOOLEAN DEFAULT TRUE COMMENT '是否压缩',
    `encrypt` BOOLEAN DEFAULT FALSE COMMENT '是否加密',
    `notify_on_failure` BOOLEAN DEFAULT TRUE COMMENT '失败时通知',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `last_run_time` DATETIME COMMENT '最后执行时间',
    `next_run_time` DATETIME COMMENT '下次执行时间',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备备份计划表';

-- 备份执行记录表
CREATE TABLE IF NOT EXISTS `net_backup_execution` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '执行ID',
    `schedule_id` INT COMMENT '计划ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `backup_type` VARCHAR(20) COMMENT '备份类型',
    `config_content` LONGTEXT COMMENT '配置内容',
    `config_hash` VARCHAR(64) COMMENT '配置哈希',
    `file_path` VARCHAR(500) COMMENT '文件路径',
    `file_size` BIGINT COMMENT '文件大小',
    `status` VARCHAR(20) DEFAULT 'success' COMMENT '状态: success, failed',
    `error_msg` TEXT COMMENT '错误信息',
    `duration` INT COMMENT '耗时(秒)',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_schedule` (`schedule_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_create_time` (`create_time`),
    FOREIGN KEY (`schedule_id`) REFERENCES `net_backup_schedule`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='备份执行记录表';

-- 性能基线表
CREATE TABLE IF NOT EXISTS `net_performance_baseline` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '基线ID',
    `name` VARCHAR(100) NOT NULL COMMENT '基线名称',
    `device_id` INT COMMENT '设备ID',
    `interface_name` VARCHAR(100) COMMENT '接口名称',
    `metric_type` VARCHAR(30) NOT NULL COMMENT '指标类型: cpu, memory, bandwidth, latency, packet_loss',
    `baseline_value` DECIMAL(20,4) NOT NULL COMMENT '基线值',
    `min_value` DECIMAL(20,4) COMMENT '最小值',
    `max_value` DECIMAL(20,4) COMMENT '最大值',
    `std_deviation` DECIMAL(20,4) COMMENT '标准差',
    `sample_count` INT COMMENT '样本数',
    `calculation_period` INT COMMENT '计算周期(天)',
    `start_date` DATE COMMENT '开始日期',
    `end_date` DATE COMMENT '结束日期',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_metric_type` (`metric_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='性能基线表';

-- 基线偏差记录表
CREATE TABLE IF NOT EXISTS `net_baseline_deviation` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '偏差ID',
    `baseline_id` INT NOT NULL COMMENT '基线ID',
    `device_id` INT COMMENT '设备ID',
    `metric_value` DECIMAL(20,4) COMMENT '实际值',
    `baseline_value` DECIMAL(20,4) COMMENT '基线值',
    `deviation` DECIMAL(10,2) COMMENT '偏差(%)',
    `is_anomaly` BOOLEAN DEFAULT FALSE COMMENT '是否异常',
    `collect_time` DATETIME NOT NULL COMMENT '采集时间',
    INDEX `idx_baseline` (`baseline_id`),
    INDEX `idx_collect_time` (`collect_time`),
    FOREIGN KEY (`baseline_id`) REFERENCES `net_performance_baseline`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='基线偏差记录表';

-- 设备固件版本表
CREATE TABLE IF NOT EXISTS `net_device_firmware` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `firmware_version` VARCHAR(50) NOT NULL COMMENT '固件版本',
    `firmware_type` VARCHAR(20) COMMENT '固件类型: os, bootrom, fpga',
    `release_date` DATE COMMENT '发布日期',
    `release_notes` TEXT COMMENT '发布说明',
    `file_path` VARCHAR(500) COMMENT '固件文件路径',
    `file_size` BIGINT COMMENT '文件大小',
    `file_hash` VARCHAR(64) COMMENT '文件哈希',
    `is_current` BOOLEAN DEFAULT FALSE COMMENT '是否当前版本',
    `install_time` DATETIME COMMENT '安装时间',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_firmware_version` (`firmware_version`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备固件版本表';

-- 网络事件关联表
CREATE TABLE IF NOT EXISTS `net_event_correlation` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '关联ID',
    `parent_event_id` BIGINT COMMENT '父事件ID',
    `child_event_id` BIGINT COMMENT '子事件ID',
    `correlation_type` VARCHAR(30) COMMENT '关联类型: caused_by, related_to, part_of',
    `confidence` DECIMAL(5,2) COMMENT '置信度(%)',
    `description` TEXT COMMENT '描述',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_parent` (`parent_event_id`),
    INDEX `idx_child` (`child_event_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络事件关联表';

-- 网络根因分析表
CREATE TABLE IF NOT EXISTS `net_root_cause` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '分析ID',
    `incident_id` VARCHAR(50) COMMENT '事件ID',
    `title` VARCHAR(200) COMMENT '标题',
    `symptoms` TEXT COMMENT '症状(JSON)',
    `root_cause` TEXT COMMENT '根因分析',
    `impact_analysis` TEXT COMMENT '影响分析',
    `resolution` TEXT COMMENT '解决方案',
    `prevention` TEXT COMMENT '预防措施',
    `related_events` TEXT COMMENT '关联事件(JSON)',
    `affected_devices` TEXT COMMENT '受影响设备(JSON)',
    `severity` VARCHAR(20) COMMENT '严重程度',
    `status` VARCHAR(20) DEFAULT 'open' COMMENT '状态: open, investigating, resolved, closed',
    `assignee` VARCHAR(64) COMMENT '负责人',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '持续时间(分钟)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_status` (`status`),
    INDEX `idx_severity` (`severity`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络根因分析表';

-- 插入默认Ansible配置
INSERT INTO `net_ansible_config` (`name`, `ansible_type`, `content`, `description`) VALUES
('设备备份Playbook', 'playbook', '---\n- name: Backup network devices\n  hosts: all\n  gather_facts: no\n  tasks:\n    - name: Backup running config\n      ios_config:\n        backup: yes\n        backup_options:\n          dir_path: /backups/{{ inventory_hostname }}\n      when: ansible_network_os == "ios"', '备份网络设备配置'),
('设备健康检查', 'playbook', '---\n- name: Device health check\n  hosts: all\n  gather_facts: no\n  tasks:\n    - name: Get version info\n      ios_command:\n        commands:\n          - show version\n      register: version_output\n    - name: Get CPU usage\n      ios_command:\n        commands:\n          - show processes cpu\n      register: cpu_output', '设备健康检查Playbook'),
('接口状态收集', 'playbook', '---\n- name: Collect interface status\n  hosts: all\n  gather_facts: no\n  tasks:\n    - name: Get interface brief\n      ios_command:\n        commands:\n          - show ip interface brief\n      register: interface_output', '收集接口状态');

-- 插入默认SNMP轮询配置
INSERT INTO `net_snmp_polling` (`name`, `polling_type`, `oid`, `community`, `interval_seconds`, `threshold_warning`, `threshold_critical`) VALUES
('设备在线状态', 'status', '1.3.6.1.2.1.1.3.0', 'public', 60, NULL, NULL),
('CPU使用率', 'cpu', '1.3.6.1.4.1.2021.11.9.0', 'public', 300, 70.00, 90.00),
('内存使用率', 'memory', '1.3.6.1.4.1.2021.4.11.0', 'public', 300, 70.00, 90.00),
('接口入流量', 'interface', '1.3.6.1.2.1.2.2.1.10', 'public', 300, NULL, NULL),
('接口出流量', 'interface', '1.3.6.1.2.1.2.2.1.16', 'public', 300, NULL, NULL),
('接口错误', 'interface', '1.3.6.1.2.1.2.2.1.14', 'public', 300, 100.00, 1000.00);

-- 插入默认备份计划
INSERT INTO `net_backup_schedule` (`name`, `backup_type`, `schedule_cron`, `retention_days`, `max_backups`, `compress`, `notify_on_failure`) VALUES
('每日凌晨备份', 'config', '0 2 * * *', 30, 100, TRUE, TRUE),
('每周日全量备份', 'full', '0 3 * * 0', 90, 52, TRUE, TRUE),
('变更前备份', 'config', '0 * * * *', 60, 200, TRUE, FALSE);

-- 插入默认性能基线
INSERT INTO `net_performance_baseline` (`name`, `metric_type`, `baseline_value`, `min_value`, `max_value`, `std_deviation`, `sample_count`, `calculation_period`) VALUES
('核心交换机CPU基线', 'cpu', 35.50, 15.00, 65.00, 12.30, 1000, 30),
('核心交换机内存基线', 'memory', 45.20, 30.00, 70.00, 8.50, 1000, 30),
('互联网带宽基线', 'bandwidth', 450.00, 100.00, 800.00, 150.00, 500, 30),
('核心链路延迟基线', 'latency', 2.50, 1.00, 8.00, 1.20, 2000, 30);

-- 插入默认根因分析案例
INSERT INTO `net_root_cause` (`incident_id`, `title`, `symptoms`, `root_cause`, `resolution`, `prevention`, `severity`, `status`, `assignee`) VALUES
('INC-20260601-001', '核心交换机CPU过高', '["CPU使用率超过90%","网络延迟增加","部分业务响应缓慢"]', '发现大量异常广播包，某端口连接的设备产生环路', '关闭环路端口，启用STP保护', '启用端口环路检测，配置STP BPDU保护', 'high', 'resolved', '网络管理员'),
('INC-20260605-001', '互联网访问缓慢', '["互联网带宽使用率100%","用户反馈上网慢","视频会议卡顿"]', 'P2P下载占用大量带宽，QoS策略未生效', '限制P2P带宽，优化QoS策略', '配置应用识别和带宽限制', 'medium', 'resolved', '网络管理员');
