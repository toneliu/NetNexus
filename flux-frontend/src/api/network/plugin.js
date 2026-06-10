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

// 流量监控
export function getDeviceTraffic(deviceId, params) {
  return request({ url: `/network/traffic/device/${deviceId}`, method: 'get', params })
}

export function getLatestTraffic(deviceId) {
  return request({ url: `/network/traffic/device/${deviceId}/latest`, method: 'get' })
}
