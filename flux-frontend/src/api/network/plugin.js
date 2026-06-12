import request from '@/utils/request'

// 插件管理
export function getPluginList(params) {
  return request({ url: '/network/plugin/list', method: 'get', params })
}

export function getAllPlugins() {
  return request({ url: '/network/plugin/all', method: 'get' })
}

export function getPlugin(pluginId) {
  return request({ url: `/network/plugin/${pluginId}`, method: 'get' })
}

export function getPluginCommands(pluginId) {
  return request({ url: `/network/plugin/${pluginId}/commands`, method: 'get' })
}

export function addPlugin(data) {
  return request({ url: '/network/plugin', method: 'post', data })
}

export function updatePlugin(pluginId, data) {
  return request({ url: `/network/plugin/${pluginId}`, method: 'put', data })
}

export function deletePlugin(pluginId) {
  return request({ url: `/network/plugin/${pluginId}`, method: 'delete' })
}

export function addPluginCommand(pluginId, data) {
  return request({ url: `/network/plugin/${pluginId}/commands`, method: 'post', data })
}

export function updatePluginCommand(commandId, data) {
  return request({ url: `/network/plugin/commands/${commandId}`, method: 'put', data })
}

export function deletePluginCommand(commandId) {
  return request({ url: `/network/plugin/commands/${commandId}`, method: 'delete' })
}

export function getAllCommands() {
  return request({ url: '/network/plugin/commands/all', method: 'get' })
}

export function seedDefaultPlugins() {
  return request({ url: '/network/plugin/seed', method: 'post' })
}

export function bindDevicePlugin(data) {
  return request({ url: '/network/plugin/bind', method: 'post', data })
}

export function getDevicePlugin(deviceId) {
  return request({ url: `/network/plugin/device/${deviceId}`, method: 'get' })
}

export function getDeviceCommand(deviceId, commandKey) {
  return request({ url: `/network/plugin/device/${deviceId}/command/${commandKey}`, method: 'get' })
}

// 配置备份
export function getBackupList(params) {
  return request({ url: '/network/config-backup/list', method: 'get', params })
}

export function addBackup(data) {
  return request({ url: '/network/config-backup', method: 'post', data })
}

export function getLatestBackup(deviceId) {
  return request({ url: `/network/config-backup/device/${deviceId}/latest`, method: 'get' })
}

export function compareConfigs(deviceId) {
  return request({ url: `/network/config-backup/device/${deviceId}/compare`, method: 'get' })
}

export function executeBackup(deviceId) {
  return request({ url: `/network/config-backup/execute/${deviceId}`, method: 'post' })
}

export function batchExecuteBackup(deviceIds) {
  return request({ url: '/network/config-backup/batch-execute', method: 'post', data: { device_ids: deviceIds } })
}

// 巡检管理
export function getInspectionTaskList(params) {
  return request({ url: '/network/inspection/task/list', method: 'get', params })
}

export function addInspectionTask(data) {
  return request({ url: '/network/inspection/task', method: 'post', data })
}

export function getInspectionRecordList(params) {
  return request({ url: '/network/inspection/record/list', method: 'get', params })
}

export function executeInspection(taskId, deviceId) {
  return request({ url: `/network/inspection/task/${taskId}/execute`, method: 'post', data: { device_id: deviceId } })
}

export function batchExecuteInspection(taskId, deviceIds) {
  return request({ url: `/network/inspection/task/${taskId}/batch-execute`, method: 'post', data: { device_ids: deviceIds } })
}

// 流量监控
export function getDeviceTraffic(deviceId, params) {
  return request({ url: `/network/traffic/device/${deviceId}`, method: 'get', params })
}

export function getLatestTraffic(deviceId) {
  return request({ url: `/network/traffic/device/${deviceId}/latest`, method: 'get' })
}
