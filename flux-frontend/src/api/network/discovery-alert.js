import request from '@/utils/request'

// 设备发现
export function getDiscoveryList(params) {
  return request({ url: '/network/discovery/list', method: 'get', params })
}

export function startScan(data) {
  return request({ url: '/network/discovery/scan', method: 'post', data })
}

export function addDiscoveredDevice(data) {
  return request({ url: '/network/discovery/add-device', method: 'post', data })
}

// 告警管理
export function getAlertList(params) {
  return request({ url: '/network/alert/list', method: 'get', params })
}

export function getAlertStats() {
  return request({ url: '/network/alert/stats', method: 'get' })
}

export function markAlertRead(alertId) {
  return request({ url: `/network/alert/${alertId}/read`, method: 'put' })
}

export function batchMarkRead(alertIds) {
  return request({ url: '/network/alert/batch-read', method: 'put', data: alertIds })
}

export function resolveAlert(alertId, data) {
  return request({ url: `/network/alert/${alertId}/resolve`, method: 'put', data })
}

export function checkDeviceStatus() {
  return request({ url: '/network/alert/check', method: 'post' })
}

// 网络拓扑
export function getTopologyList() {
  return request({ url: '/network/topology/list', method: 'get' })
}

export function getTopology(topologyId) {
  return request({ url: `/network/topology/${topologyId}`, method: 'get' })
}

export function generateTopology() {
  return request({ url: '/network/topology/generate', method: 'post' })
}

export function updateTopology(topologyId, data) {
  return request({ url: `/network/topology/${topologyId}`, method: 'put', data })
}
