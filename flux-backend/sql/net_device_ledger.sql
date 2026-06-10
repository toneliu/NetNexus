SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 机房/区域表
CREATE TABLE IF NOT EXISTS `net_room` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '机房ID',
    `name` VARCHAR(100) NOT NULL COMMENT '机房名称',
    `code` VARCHAR(50) NOT NULL UNIQUE COMMENT '机房编码',
    `location` VARCHAR(200) COMMENT '机房位置',
    `floor` VARCHAR(20) COMMENT '楼层',
    `area` DECIMAL(10,2) COMMENT '面积(平方米)',
    `temperature` DECIMAL(5,2) COMMENT '温度(℃)',
    `humidity` DECIMAL(5,2) COMMENT '湿度(%)',
    `power_capacity` DECIMAL(10,2) COMMENT '电力容量(KW)',
    `contact_person` VARCHAR(64) COMMENT '联系人',
    `contact_phone` VARCHAR(20) COMMENT '联系电话',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, inactive, maintenance',
    `description` TEXT COMMENT '描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_code` (`code`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机房/区域表';

-- 机柜表
CREATE TABLE IF NOT EXISTS `net_cabinet` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '机柜ID',
    `name` VARCHAR(100) NOT NULL COMMENT '机柜名称',
    `code` VARCHAR(50) NOT NULL UNIQUE COMMENT '机柜编码',
    `room_id` INT NOT NULL COMMENT '所属机房ID',
    `row_no` VARCHAR(20) COMMENT '排号',
    `col_no` VARCHAR(20) COMMENT '列号',
    `position_x` DECIMAL(10,2) COMMENT 'X坐标(用于可视化)',
    `position_y` DECIMAL(10,2) COMMENT 'Y坐标(用于可视化)',
    `total_u` INT DEFAULT 42 COMMENT '总U数',
    `used_u` INT DEFAULT 0 COMMENT '已用U数',
    `power_capacity` DECIMAL(10,2) COMMENT '电力容量(KW)',
    `power_used` DECIMAL(10,2) DEFAULT 0 COMMENT '已用电力(KW)',
    `status` VARCHAR(20) DEFAULT 'active' COMMENT '状态: active, inactive, full',
    `description` TEXT COMMENT '描述',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_code` (`code`),
    INDEX `idx_room` (`room_id`),
    INDEX `idx_status` (`status`),
    FOREIGN KEY (`room_id`) REFERENCES `net_room`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机柜表';

-- 设备台账表
CREATE TABLE IF NOT EXISTS `net_device_ledger` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '台账ID',
    `device_id` INT COMMENT '关联网络设备ID',
    `asset_code` VARCHAR(50) UNIQUE COMMENT '资产编号',
    `device_name` VARCHAR(100) NOT NULL COMMENT '设备名称',
    `device_type` VARCHAR(50) NOT NULL COMMENT '设备类型: switch, router, firewall, server, other',
    `brand` VARCHAR(100) COMMENT '品牌',
    `model` VARCHAR(100) COMMENT '型号',
    `serial_number` VARCHAR(100) COMMENT '序列号',
    `firmware_version` VARCHAR(100) COMMENT '固件版本',
    `ip_address` VARCHAR(50) COMMENT '管理IP',
    `mac_address` VARCHAR(50) COMMENT 'MAC地址',
    `cabinet_id` INT COMMENT '所在机柜ID',
    `start_u` INT COMMENT '起始U位',
    `end_u` INT COMMENT '结束U位',
    `power_consumption` DECIMAL(10,2) COMMENT '功耗(W)',
    `purchase_date` DATE COMMENT '采购日期',
    `warranty_date` DATE COMMENT '保修到期日',
    `supplier` VARCHAR(200) COMMENT '供应商',
    `purchase_price` DECIMAL(12,2) COMMENT '采购价格',
    `depreciation_rate` DECIMAL(5,2) COMMENT '折旧率(%)',
    `current_value` DECIMAL(12,2) COMMENT '当前价值',
    `status` VARCHAR(20) DEFAULT 'in_use' COMMENT '状态: in_use, idle, maintenance, scrapped',
    `responsible_user_id` INT COMMENT '负责人ID',
    `responsible_user_name` VARCHAR(64) COMMENT '负责人姓名',
    `remark` TEXT COMMENT '备注',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_by` VARCHAR(64) COMMENT '更新者',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_asset_code` (`asset_code`),
    INDEX `idx_device_type` (`device_type`),
    INDEX `idx_cabinet` (`cabinet_id`),
    INDEX `idx_status` (`status`),
    INDEX `idx_ip` (`ip_address`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备台账表';

-- 设备维护记录表
CREATE TABLE IF NOT EXISTS `net_device_maintenance` (
    `id` INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录ID',
    `device_ledger_id` INT NOT NULL COMMENT '设备台账ID',
    `maintenance_type` VARCHAR(20) NOT NULL COMMENT '维护类型: repair, upgrade, inspection, other',
    `maintenance_date` DATE NOT NULL COMMENT '维护日期',
    `maintenance_user` VARCHAR(64) COMMENT '维护人员',
    `description` TEXT COMMENT '维护描述',
    `result` VARCHAR(20) COMMENT '结果: success, failed, pending',
    `cost` DECIMAL(12,2) COMMENT '维护费用',
    `next_maintenance_date` DATE COMMENT '下次维护日期',
    `create_by` VARCHAR(64) COMMENT '创建者',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_device` (`device_ledger_id`),
    INDEX `idx_date` (`maintenance_date`),
    FOREIGN KEY (`device_ledger_id`) REFERENCES `net_device_ledger`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备维护记录表';

-- 插入示例机房数据
INSERT INTO `net_room` (`name`, `code`, `location`, `floor`, `status`) VALUES
('主机房', 'ROOM-01', '办公楼1层', '1F', 'active'),
('备份机房', 'ROOM-02', '办公楼2层', '2F', 'active');

-- 插入示例机柜数据
INSERT INTO `net_cabinet` (`name`, `code`, `room_id`, `row_no`, `col_no`, `total_u`, `status`) VALUES
('A01', 'CAB-A01', 1, 'A', '01', 42, 'active'),
('A02', 'CAB-A02', 1, 'A', '02', 42, 'active'),
('B01', 'CAB-B01', 1, 'B', '01', 42, 'active'),
('B02', 'CAB-B02', 1, 'B', '02', 42, 'active');
