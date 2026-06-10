SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 配置模板库表
CREATE TABLE IF NOT EXISTS `net_config_template_library` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '模板ID',
    `name` VARCHAR(100) NOT NULL COMMENT '模板名称',
    `category` VARCHAR(30) NOT NULL COMMENT '分类: security, network, monitoring, backup, custom',
    `vendor` VARCHAR(50) COMMENT '厂商',
    `device_type` VARCHAR(50) COMMENT '设备类型',
    `template_content` LONGTEXT NOT NULL COMMENT '模板内容',
    `variables` TEXT COMMENT '变量定义(JSON)',
    `description` TEXT COMMENT '描述',
    `version` INT DEFAULT 1 COMMENT '版本',
    `is_public` BOOLEAN DEFAULT TRUE COMMENT '是否公开',
    `use_count` INT DEFAULT 0 COMMENT '使用次数',
    `rating` DECIMAL(3,2) DEFAULT 0 COMMENT '评分',
    `tags` VARCHAR(500) COMMENT '标签',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_category` (`category`),
    INDEX `idx_vendor` (`vendor`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置模板库表';

-- 配置片段库表
CREATE TABLE IF NOT EXISTS `net_config_snippet_library` (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配置片段库表';

-- 固件升级计划表
CREATE TABLE IF NOT EXISTS `net_firmware_upgrade_plan` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '计划ID',
    `name` VARCHAR(100) NOT NULL COMMENT '计划名称',
    `description` TEXT COMMENT '描述',
    `firmware_id` INT COMMENT '固件ID',
    `firmware_version` VARCHAR(50) COMMENT '固件版本',
    `target_devices` TEXT COMMENT '目标设备(JSON)',
    `device_count` INT DEFAULT 0 COMMENT '设备数量',
    `upgrade_strategy` VARCHAR(20) DEFAULT 'sequential' COMMENT '升级策略: sequential, parallel, rolling',
    `rollback_on_failure` BOOLEAN DEFAULT TRUE COMMENT '失败时回滚',
    `pre_check` BOOLEAN DEFAULT TRUE COMMENT '是否预检查',
    `post_check` BOOLEAN DEFAULT TRUE COMMENT '是否后检查',
    `scheduled_time` DATETIME COMMENT '计划时间',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, scheduled, running, completed, failed, cancelled',
    `success_count` INT DEFAULT 0 COMMENT '成功数',
    `failed_count` INT DEFAULT 0 COMMENT '失败数',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_status` (`status`),
    INDEX `idx_scheduled_time` (`scheduled_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='固件升级计划表';

-- 固件升级详情表
CREATE TABLE IF NOT EXISTS `net_firmware_upgrade_detail` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '详情ID',
    `plan_id` INT NOT NULL COMMENT '计划ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `device_ip` VARCHAR(50) COMMENT '设备IP',
    `current_version` VARCHAR(50) COMMENT '当前版本',
    `target_version` VARCHAR(50) COMMENT '目标版本',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, pre_check, uploading, upgrading, verifying, success, failed, rolled_back',
    `progress` INT DEFAULT 0 COMMENT '进度(0-100)',
    `pre_check_result` TEXT COMMENT '预检查结果',
    `upgrade_output` TEXT COMMENT '升级输出',
    `error_msg` TEXT COMMENT '错误信息',
    `rollback_output` TEXT COMMENT '回滚输出',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    INDEX `idx_plan` (`plan_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_status` (`status`),
    FOREIGN KEY (`plan_id`) REFERENCES `net_firmware_upgrade_plan`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='固件升级详情表';

-- 实时监控数据表
CREATE TABLE IF NOT EXISTS `net_realtime_monitor` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `metric_type` VARCHAR(30) NOT NULL COMMENT '指标类型: cpu, memory, bandwidth, latency, temperature',
    `metric_value` DECIMAL(20,4) COMMENT '指标值',
    `metric_unit` VARCHAR(20) COMMENT '单位',
    `status` VARCHAR(20) DEFAULT 'normal' COMMENT '状态: normal, warning, critical',
    `collect_time` DATETIME NOT NULL COMMENT '采集时间',
    INDEX `idx_device` (`device_id`),
    INDEX `idx_metric_type` (`metric_type`),
    INDEX `idx_collect_time` (`collect_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='实时监控数据表';

-- 监控大屏配置表
CREATE TABLE IF NOT EXISTS `net_monitor_dashboard` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '大屏ID',
    `name` VARCHAR(100) NOT NULL COMMENT '大屏名称',
    `layout_type` VARCHAR(20) DEFAULT 'grid' COMMENT '布局类型: grid, free',
    `widgets` TEXT NOT NULL COMMENT '组件配置(JSON)',
    `refresh_interval` INT DEFAULT 5 COMMENT '刷新间隔(秒)',
    `is_default` BOOLEAN DEFAULT FALSE COMMENT '是否默认',
    `is_public` BOOLEAN DEFAULT TRUE COMMENT '是否公开',
    `owner_id` INT COMMENT '所有者ID',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='监控大屏配置表';

-- 批量配置任务表
CREATE TABLE IF NOT EXISTS `net_batch_config_job` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '任务ID',
    `job_name` VARCHAR(100) NOT NULL COMMENT '任务名称',
    `job_type` VARCHAR(30) NOT NULL COMMENT '任务类型: config, backup, reboot, upgrade',
    `template_id` INT COMMENT '模板ID',
    `config_content` LONGTEXT COMMENT '配置内容',
    `device_ids` TEXT NOT NULL COMMENT '设备ID列表(JSON)',
    `device_count` INT DEFAULT 0 COMMENT '设备数量',
    `execution_mode` VARCHAR(20) DEFAULT 'sequential' COMMENT '执行模式: sequential, parallel',
    `max_concurrent` INT DEFAULT 5 COMMENT '最大并发数',
    `rollback_on_failure` BOOLEAN DEFAULT TRUE COMMENT '失败时回滚',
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
    INDEX `idx_job_type` (`job_type`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='批量配置任务表';

-- 批量配置详情表
CREATE TABLE IF NOT EXISTS `net_batch_config_detail` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '详情ID',
    `job_id` INT NOT NULL COMMENT '任务ID',
    `device_id` INT NOT NULL COMMENT '设备ID',
    `device_name` VARCHAR(100) COMMENT '设备名称',
    `device_ip` VARCHAR(50) COMMENT '设备IP',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending, running, success, failed, skipped, timeout',
    `config_applied` TEXT COMMENT '应用的配置',
    `output` TEXT COMMENT '执行输出',
    `error_msg` TEXT COMMENT '错误信息',
    `rollback_output` TEXT COMMENT '回滚输出',
    `start_time` DATETIME COMMENT '开始时间',
    `end_time` DATETIME COMMENT '结束时间',
    `duration` INT COMMENT '耗时(秒)',
    INDEX `idx_job` (`job_id`),
    INDEX `idx_device` (`device_id`),
    INDEX `idx_status` (`status`),
    FOREIGN KEY (`job_id`) REFERENCES `net_batch_config_job`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='批量配置详情表';

-- 网络文档表（Markdown增强版）
CREATE TABLE IF NOT EXISTS `net_document_enhanced` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '文档ID',
    `title` VARCHAR(200) NOT NULL COMMENT '标题',
    `category` VARCHAR(30) NOT NULL COMMENT '分类: architecture, config, procedure, troubleshooting, faq, best_practice',
    `content_md` LONGTEXT COMMENT 'Markdown内容',
    `content_html` LONGTEXT COMMENT 'HTML内容',
    `summary` VARCHAR(500) COMMENT '摘要',
    `tags` VARCHAR(500) COMMENT '标签',
    `author` VARCHAR(64) COMMENT '作者',
    `status` VARCHAR(20) DEFAULT 'published' COMMENT '状态: draft, published, archived',
    `is_pinned` BOOLEAN DEFAULT FALSE COMMENT '是否置顶',
    `is_featured` BOOLEAN DEFAULT FALSE COMMENT '是否精选',
    `view_count` INT DEFAULT 0 COMMENT '查看次数',
    `like_count` INT DEFAULT 0 COMMENT '点赞次数',
    `comment_count` INT DEFAULT 0 COMMENT '评论数',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_category` (`category`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='网络文档表';

-- 文档附件表
CREATE TABLE IF NOT EXISTS `net_document_attachment` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '附件ID',
    `document_id` INT NOT NULL COMMENT '文档ID',
    `file_name` VARCHAR(200) NOT NULL COMMENT '文件名',
    `file_path` VARCHAR(500) NOT NULL COMMENT '文件路径',
    `file_size` BIGINT COMMENT '文件大小',
    `file_type` VARCHAR(50) COMMENT '文件类型',
    `download_count` INT DEFAULT 0 COMMENT '下载次数',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_document` (`document_id`),
    FOREIGN KEY (`document_id`) REFERENCES `net_document_enhanced`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文档附件表';

-- 文档版本表
CREATE TABLE IF NOT EXISTS `net_document_version` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '版本ID',
    `document_id` INT NOT NULL COMMENT '文档ID',
    `version_no` INT NOT NULL COMMENT '版本号',
    `content_md` LONGTEXT COMMENT 'Markdown内容',
    `change_summary` VARCHAR(500) COMMENT '变更摘要',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_document` (`document_id`),
    FOREIGN KEY (`document_id`) REFERENCES `net_document_enhanced`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文档版本表';

-- 插入默认配置模板
INSERT INTO `net_config_template_library` (`name`, `category`, `vendor`, `device_type`, `template_content`, `variables`, `description`) VALUES
('华为交换机基础配置', 'network', 'Huawei', 'switch', 'sysname {{ hostname }}\nvlan 10\n name Management\ninterface Vlanif10\n ip address {{ mgmt_ip }} {{ mgmt_mask }}\nsnmp-agent community read {{ snmp_community }}\nntp-service unicast-server {{ ntp_server }}\ninfo-center loghost {{ syslog_server }}', '[{"name":"hostname","label":"主机名","required":true},{"name":"mgmt_ip","label":"管理IP","required":true},{"name":"mgmt_mask","label":"掩码","required":true},{"name":"snmp_community","label":"SNMP Community","required":true},{"name":"ntp_server","label":"NTP服务器","required":true},{"name":"syslog_server","label":"日志服务器","required":true}]', '华为交换机基础配置模板'),
('安全加固配置', 'security', NULL, NULL, '# 安全加固\nundo telnet server enable\nstelnet server enable\nsnmp-agent community read {{ snmp_community }}\naaa\n local-user {{ username }} password irreversible-cipher {{ password }}\n local-user {{ username }} service-type ssh', '[{"name":"snmp_community","label":"SNMP Community","required":true},{"name":"username","label":"用户名","required":true},{"name":"password","label":"密码","required":true}]', '设备安全加固配置模板'),
('VLAN批量配置', 'network', NULL, 'switch', '{% for vlan in vlans %}\nvlan {{ vlan.id }}\n name {{ vlan.name }}\n{% endfor %}', '[{"name":"vlans","label":"VLAN列表","type":"array","required":true}]', '批量VLAN配置模板');

-- 插入默认配置片段
INSERT INTO `net_config_snippet_library` (`name`, `category`, `vendor`, `config_content`, `variables`, `description`) VALUES
('Access接口', 'interface', NULL, 'interface {{ name }}\n description {{ desc }}\n switchport mode access\n switchport access vlan {{ vlan_id }}\n no shutdown', '[{"name":"name","label":"接口名","required":true},{"name":"desc","label":"描述"},{"name":"vlan_id","label":"VLAN ID","required":true}]', 'Access接口配置'),
('Trunk接口', 'interface', NULL, 'interface {{ name }}\n description {{ desc }}\n switchport mode trunk\n switchport trunk allowed vlan {{ vlans }}\n no shutdown', '[{"name":"name","label":"接口名","required":true},{"name":"desc","label":"描述"},{"name":"vlans","label":"允许VLAN","required":true}]', 'Trunk接口配置'),
('静态路由', 'routing', NULL, 'ip route-static {{ dest }} {{ mask }} {{ next_hop }}', '[{"name":"dest","label":"目的地址","required":true},{"name":"mask","label":"掩码","required":true},{"name":"next_hop","label":"下一跳","required":true}]', '静态路由配置'),
('ACL规则', 'acl', NULL, 'acl number {{ acl_id }}\n rule {{ rule_id }} {{ action }} source {{ src_ip }} {{ wildcard }}', '[{"name":"acl_id","label":"ACL编号","required":true},{"name":"rule_id","label":"规则ID","required":true},{"name":"action","label":"动作","required":true},{"name":"src_ip","label":"源IP","required":true},{"name":"wildcard","label":"通配符","required":true}]', 'ACL规则配置');

-- 插入默认监控大屏
INSERT INTO `net_monitor_dashboard` (`name`, `layout_type`, `widgets`, `refresh_interval`, `is_default`, `is_public`) VALUES
('网络监控大屏', 'grid', '[{"type":"metric","title":"设备总数","metric":"device_total","x":0,"y":0,"w":3,"h":2},{"type":"metric","title":"在线设备","metric":"device_online","x":3,"y":0,"w":3,"h":2},{"type":"metric","title":"告警数","metric":"alert_count","x":6,"y":0,"w":3,"h":2},{"type":"metric","title":"带宽使用率","metric":"bandwidth_usage","x":9,"y":0,"w":3,"h":2},{"type":"chart","title":"流量趋势","chartType":"line","metric":"traffic_trend","x":0,"y":2,"w":8,"h":4},{"type":"chart","title":"设备状态","chartType":"pie","metric":"device_status","x":8,"y":2,"w":4,"h":4},{"type":"table","title":"最近告警","dataSource":"recent_alerts","x":0,"y":6,"w":6,"h":4},{"type":"table","title":"设备排行","dataSource":"device_rank","x":6,"y":6,"w":6,"h":4}]', 5, TRUE, TRUE);
