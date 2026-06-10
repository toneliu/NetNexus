SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 网络管理模块菜单数据

-- 一级菜单：网络管理
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('网络管理', 0, 5, 'network', NULL, NULL, '', 1, 0, 'M', '0', '0', NULL, 'server', 1, NOW(), '', NULL, '网络管理菜单');

-- 获取刚插入的网络管理菜单ID
SET @network_menu_id = LAST_INSERT_ID();

-- 二级菜单：网络仪表板
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('网络仪表板', @network_menu_id, 1, 'dashboard', 'network/dashboard/index', NULL, '', 1, 0, 'C', '0', '0', 'network:dashboard:list', 'dashboard', 1, NOW(), '', NULL, '网络仪表板页面');

-- 二级菜单：设备管理
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('设备管理', @network_menu_id, 2, 'device', 'network/device/index', NULL, '', 1, 0, 'C', '0', '0', 'network:device:list', 'server', 1, NOW(), '', NULL, '网络设备管理页面');

-- 获取设备管理菜单ID
SET @device_menu_id = LAST_INSERT_ID();

-- 设备管理按钮权限
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('设备查询', @device_menu_id, 1, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:device:query', '#', 1, NOW(), '', NULL, ''),
('设备新增', @device_menu_id, 2, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:device:add', '#', 1, NOW(), '', NULL, ''),
('设备修改', @device_menu_id, 3, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:device:edit', '#', 1, NOW(), '', NULL, ''),
('设备删除', @device_menu_id, 4, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:device:remove', '#', 1, NOW(), '', NULL, '');

-- 二级菜单：终端管理
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('终端管理', @network_menu_id, 3, 'host', 'network/host/index', NULL, '', 1, 0, 'C', '0', '0', 'network:host:list', 'peoples', 1, NOW(), '', NULL, '终端设备管理页面');

-- 获取终端管理菜单ID
SET @host_menu_id = LAST_INSERT_ID();

-- 终端管理按钮权限
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('终端查询', @host_menu_id, 1, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:host:query', '#', 1, NOW(), '', NULL, ''),
('终端新增', @host_menu_id, 2, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:host:add', '#', 1, NOW(), '', NULL, '');

-- 二级菜单：地址池管理
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('地址池管理', @network_menu_id, 4, 'ip-pool', 'network/ip-pool/index', NULL, '', 1, 0, 'C', '0', '0', 'network:ip-pool:list', 'network', 1, NOW(), '', NULL, 'IP地址池管理页面');

-- 获取地址池管理菜单ID
SET @pool_menu_id = LAST_INSERT_ID();

-- 地址池管理按钮权限
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('地址池查询', @pool_menu_id, 1, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:ip-pool:query', '#', 1, NOW(), '', NULL, ''),
('地址池新增', @pool_menu_id, 2, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:ip-pool:add', '#', 1, NOW(), '', NULL, ''),
('地址池修改', @pool_menu_id, 3, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:ip-pool:edit', '#', 1, NOW(), '', NULL, ''),
('地址池删除', @pool_menu_id, 4, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:ip-pool:remove', '#', 1, NOW(), '', NULL, '');

-- 二级菜单：IP冲突管理
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('IP冲突管理', @network_menu_id, 5, 'ip-conflict', 'network/ip-conflict/index', NULL, '', 1, 0, 'C', '0', '0', 'network:ip-conflict:list', 'bug', 1, NOW(), '', NULL, 'IP冲突管理页面');

-- 获取IP冲突管理菜单ID
SET @conflict_menu_id = LAST_INSERT_ID();

-- IP冲突管理按钮权限
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('冲突查询', @conflict_menu_id, 1, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:ip-conflict:query', '#', 1, NOW(), '', NULL, ''),
('冲突解决', @conflict_menu_id, 2, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:ip-conflict:resolve', '#', 1, NOW(), '', NULL, '');

-- 二级菜单：定时任务
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('定时任务', @network_menu_id, 6, 'scheduler', 'network/scheduler/index', NULL, '', 1, 0, 'C', '0', '0', 'network:scheduler:list', 'job', 1, NOW(), '', NULL, '网络定时任务管理页面');

-- 获取定时任务菜单ID
SET @scheduler_menu_id = LAST_INSERT_ID();

-- 定时任务按钮权限
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('任务查询', @scheduler_menu_id, 1, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:scheduler:query', '#', 1, NOW(), '', NULL, ''),
('任务新增', @scheduler_menu_id, 2, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:scheduler:add', '#', 1, NOW(), '', NULL, ''),
('任务修改', @scheduler_menu_id, 3, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:scheduler:edit', '#', 1, NOW(), '', NULL, ''),
('任务删除', @scheduler_menu_id, 4, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:scheduler:remove', '#', 1, NOW(), '', NULL, '');

-- 为管理员角色添加网络管理权限（假设管理员角色ID为1）
INSERT INTO `sys_role_menu` (`role_id`, `menu_id`)
SELECT 1, `menu_id` FROM `sys_menu` WHERE `menu_name` IN (
    '网络管理', '网络仪表板', '设备管理', '设备查询', '设备新增', '设备修改', '设备删除',
    '终端管理', '终端查询', '终端新增', '地址池管理', '地址池查询', '地址池新增', '地址池修改', '地址池删除',
    'IP冲突管理', '冲突查询', '冲突解决', '定时任务', '任务查询', '任务新增', '任务修改', '任务删除'
);
