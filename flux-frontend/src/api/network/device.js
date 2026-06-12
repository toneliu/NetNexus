import request from '@/utils/request'

// 获取设备列表
export function getDeviceList(params) {
  return request({
    url: '/network/device/list',
    method: 'get',
    params
  })
}

// 获取设备详情
export function getDevice(deviceId) {
  return request({
    url: `/network/device/${deviceId}`,
    method: 'get'
  })
}

// 添加设备
export function addDevice(data) {
  return request({
    url: '/network/device',
    method: 'post',
    data
  })
}

// 更新设备
export function updateDevice(deviceId, data) {
  return request({
    url: `/network/device/${deviceId}`,
    method: 'put',
    data
  })
}

// 删除设备
export function deleteDevice(deviceId) {
  return request({
    url: `/network/device/${deviceId}`,
    method: 'delete'
  })
}

// 批量删除设备
export function batchDeleteDevices(deviceIds) {
  return request({
    url: `/network/device/batch/${deviceIds}`,
    method: 'delete'
  })
}

// 检查设备在线状态
export function checkDeviceStatus(deviceId) {
  return request({
    url: `/network/device/${deviceId}/check`,
    method: 'get'
  })
}

// 获取设备接口列表
export function getDeviceInterfaces(deviceId) {
  return request({
    url: `/network/device/${deviceId}/interfaces`,
    method: 'get'
  })
}

// 获取终端列表
export function getHostList(params) {
  return request({
    url: '/network/host/list',
    method: 'get',
    params
  })
}

// 添加终端
export function addHost(data) {
  return request({
    url: '/network/host',
    method: 'post',
    data
  })
}

// 批量添加终端
export function batchAddHosts(data) {
  return request({
    url: '/network/host/batch',
    method: 'post',
    data
  })
}

// 获取地址池列表
export function getIpPoolList(params) {
  return request({
    url: '/network/ip-pool/list',
    method: 'get',
    params
  })
}

// 添加地址池
export function addIpPool(data) {
  return request({
    url: '/network/ip-pool',
    method: 'post',
    data
  })
}

// 更新地址池
export function updateIpPool(poolId, data) {
  return request({
    url: `/network/ip-pool/${poolId}`,
    method: 'put',
    data
  })
}

// 删除地址池
export function deleteIpPool(poolId) {
  return request({
    url: `/network/ip-pool/${poolId}`,
    method: 'delete'
  })
}

// 获取IP冲突列表
export function getIpConflictList(params) {
  return request({
    url: '/network/ip-conflict/list',
    method: 'get',
    params
  })
}

// 解决IP冲突
export function resolveIpConflict(conflictId) {
  return request({
    url: `/network/ip-conflict/${conflictId}/resolve`,
    method: 'put'
  })
}

// 获取设备连接列表
export function getConnectionList() {
  return request({
    url: '/network/connection/list',
    method: 'get'
  })
}

// 获取设备的所有连接
export function getDeviceConnections(deviceId) {
  return request({
    url: `/network/connection/device/${deviceId}`,
    method: 'get'
  })
}

// 添加连接
export function addConnection(data) {
  return request({
    url: '/network/connection',
    method: 'post',
    data
  })
}

// 删除连接
export function deleteConnection(connectionId) {
  return request({
    url: `/network/connection/${connectionId}`,
    method: 'delete'
  })
}

// 获取定时任务列表
export function getSchedulerList(params) {
  return request({
    url: '/network/scheduler/list',
    method: 'get',
    params
  })
}

// 添加定时任务
export function addScheduler(data) {
  return request({
    url: '/network/scheduler',
    method: 'post',
    data
  })
}

// 更新定时任务
export function updateScheduler(taskId, data) {
  return request({
    url: `/network/scheduler/${taskId}`,
    method: 'put',
    data
  })
}

// 删除定时任务
export function deleteScheduler(taskId) {
  return request({
    url: `/network/scheduler/${taskId}`,
    method: 'delete'
  })
}

// 获取仪表板统计数据
export function getDashboardStats() {
  return request({
    url: '/network/dashboard/stats',
    method: 'get'
  })
}

// 获取网络健康状态
export function getNetworkHealth() {
  return request({
    url: '/network/dashboard/health',
    method: 'get'
  })
}

// 初始化示例设备数据
export function seedDevices() {
  return request({
    url: '/network/device/seed',
    method: 'post'
  })
}
