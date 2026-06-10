SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 获取网络管理菜单ID
SET @network_menu_id = (SELECT menu_id FROM sys_menu WHERE menu_name = '网络管理' LIMIT 1);

-- IP/MAC申请管理菜单
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('IP/MAC申请', @network_menu_id, 7, 'ip-mac-apply', 'network/ip-mac-apply/index', NULL, '', 1, 0, 'C', '0', '0', 'network:ip-mac-apply:list', 'edit', 1, NOW(), '', NULL, 'IP/MAC地址申请管理');

SET @apply_menu_id = LAST_INSERT_ID();

INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('申请查询', @apply_menu_id, 1, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:ip-mac-apply:query', '#', 1, NOW(), '', NULL, ''),
('申请提交', @apply_menu_id, 2, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:ip-mac-apply:add', '#', 1, NOW(), '', NULL, ''),
('申请审批', @apply_menu_id, 3, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:ip-mac-apply:approve', '#', 1, NOW(), '', NULL, '');

-- IP/MAC绑定管理菜单
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('IP/MAC绑定', @network_menu_id, 8, 'ip-mac-bind', 'network/ip-mac-bind/index', NULL, '', 1, 0, 'C', '0', '0', 'network:ip-mac-bind:list', 'link', 1, NOW(), '', NULL, 'IP/MAC绑定管理');

SET @bind_menu_id = LAST_INSERT_ID();

INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('绑定查询', @bind_menu_id, 1, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:ip-mac-bind:query', '#', 1, NOW(), '', NULL, ''),
('绑定新增', @bind_menu_id, 2, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:ip-mac-bind:add', '#', 1, NOW(), '', NULL, ''),
('绑定修改', @bind_menu_id, 3, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:ip-mac-bind:edit', '#', 1, NOW(), '', NULL, ''),
('绑定删除', @bind_menu_id, 4, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:ip-mac-bind:remove', '#', 1, NOW(), '', NULL, '');

-- 设备台账管理菜单
INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('设备台账', @network_menu_id, 9, 'device-ledger', 'network/device-ledger/index', NULL, '', 1, 0, 'C', '0', '0', 'network:device-ledger:list', 'documentation', 1, NOW(), '', NULL, '设备台账管理');

SET @ledger_menu_id = LAST_INSERT_ID();

INSERT INTO `sys_menu` (`menu_name`, `parent_id`, `order_num`, `path`, `component`, `query`, `route_name`, `is_frame`, `is_cache`, `menu_type`, `visible`, `status`, `perms`, `icon`, `create_by`, `create_time`, `update_by`, `update_time`, `remark`) VALUES
('台账查询', @ledger_menu_id, 1, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:device-ledger:query', '#', 1, NOW(), '', NULL, ''),
('台账新增', @ledger_menu_id, 2, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:device-ledger:add', '#', 1, NOW(), '', NULL, ''),
('台账修改', @ledger_menu_id, 3, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:device-ledger:edit', '#', 1, NOW(), '', NULL, ''),
('台账删除', @ledger_menu_id, 4, '', NULL, NULL, '', 1, 0, 'F', '0', '0', 'network:device-ledger:remove', '#', 1, NOW(), '', NULL, '');

-- 为管理员角色添加新菜单权限
INSERT INTO `sys_role_menu` (`role_id`, `menu_id`)
SELECT 1, `menu_id` FROM `sys_menu` WHERE `menu_name` IN (
    'IP/MAC申请', '申请查询', '申请提交', '申请审批',
    'IP/MAC绑定', '绑定查询', '绑定新增', '绑定修改', '绑定删除',
    '设备台账', '台账查询', '台账新增', '台账修改', '台账删除'
);
