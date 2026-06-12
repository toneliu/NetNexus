import request from '@/utils/request'

// 拓扑CRUD
export function getTopologyList(params) {
  return request({ url: '/network/topology/list', method: 'get', params })
}

export function getAllTopologies() {
  return request({ url: '/network/topology/all', method: 'get' })
}

export function getPhysicalTopology() {
  return request({ url: '/network/topology/physical', method: 'get' })
}

export function getTopology(topologyId) {
  return request({ url: `/network/topology/${topologyId}`, method: 'get' })
}

export function createTopology(data) {
  return request({ url: '/network/topology', method: 'post', data })
}

export function updateTopology(topologyId, data) {
  return request({ url: `/network/topology/${topologyId}`, method: 'put', data })
}

export function deleteTopology(topologyId) {
  return request({ url: `/network/topology/${topologyId}`, method: 'delete' })
}

// 拓扑数据
export function getTopologyData(topologyId) {
  return request({ url: `/network/topology/${topologyId}/data`, method: 'get' })
}

// 设备管理
export function addDeviceToTopology(topologyId, data) {
  return request({ url: `/network/topology/${topologyId}/devices`, method: 'post', data })
}

export function updateDevicePosition(topologyId, deviceId, data) {
  return request({ url: `/network/topology/${topologyId}/devices/${deviceId}/position`, method: 'put', data })
}

export function saveTopologyPositions(topologyId, data) {
  return request({ url: `/network/topology/${topologyId}/save-positions`, method: 'post', data })
}

export function removeDeviceFromTopology(topologyId, deviceId) {
  return request({ url: `/network/topology/${topologyId}/devices/${deviceId}`, method: 'delete' })
}

// 连接管理
export function addTopologyConnection(topologyId, data) {
  return request({ url: `/network/topology/${topologyId}/connections`, method: 'post', data })
}

export function updateTopologyConnection(topologyId, connectionId, data) {
  return request({ url: `/network/topology/${topologyId}/connections/${connectionId}`, method: 'put', data })
}

export function deleteTopologyConnection(topologyId, connectionId) {
  return request({ url: `/network/topology/${topologyId}/connections/${connectionId}`, method: 'delete' })
}

// 视图状态
export function saveTopologyView(topologyId, data) {
  return request({ url: `/network/topology/${topologyId}/save-view`, method: 'post', data })
}

export function getTopologyView(topologyId) {
  return request({ url: `/network/topology/${topologyId}/view`, method: 'get' })
}
