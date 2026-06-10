import request from '@/utils/request'

// 设备分组
export function getGroupList(params) {
  return request({ url: '/network/device-group/list', method: 'get', params })
}

export function getGroupTree() {
  return request({ url: '/network/device-group/tree', method: 'get' })
}

export function getAllGroups() {
  return request({ url: '/network/device-group/all', method: 'get' })
}

export function addGroup(data) {
  return request({ url: '/network/device-group', method: 'post', data })
}

export function updateGroup(groupId, data) {
  return request({ url: `/network/device-group/${groupId}`, method: 'put', data })
}

export function deleteGroup(groupId) {
  return request({ url: `/network/device-group/${groupId}`, method: 'delete' })
}

export function addDevicesToGroup(groupId, data) {
  return request({ url: `/network/device-group/${groupId}/devices`, method: 'post', data })
}

export function removeDeviceFromGroup(groupId, deviceId) {
  return request({ url: `/network/device-group/${groupId}/devices/${deviceId}`, method: 'delete' })
}

export function getGroupDevices(groupId, params) {
  return request({ url: `/network/device-group/${groupId}/devices`, method: 'get', params })
}

// 批量命令
export function getBatchCommandList(params) {
  return request({ url: '/network/batch-command/list', method: 'get', params })
}

export function createBatchCommand(data) {
  return request({ url: '/network/batch-command', method: 'post', data })
}

export function getBatchDetails(batchId) {
  return request({ url: `/network/batch-command/${batchId}/details`, method: 'get' })
}

// 用户命令
export function getUserCommandList(params) {
  return request({ url: '/network/user-command/list', method: 'get', params })
}

export function getAllUserCommands() {
  return request({ url: '/network/user-command/all', method: 'get' })
}

export function addUserCommand(data) {
  return request({ url: '/network/user-command', method: 'post', data })
}

export function updateUserCommand(commandId, data) {
  return request({ url: `/network/user-command/${commandId}`, method: 'put', data })
}

export function deleteUserCommand(commandId) {
  return request({ url: `/network/user-command/${commandId}`, method: 'delete' })
}

// 设备标签
export function getTagList() {
  return request({ url: '/network/device-tag/list', method: 'get' })
}

export function addTag(data) {
  return request({ url: '/network/device-tag', method: 'post', data })
}

export function deleteTag(tagId) {
  return request({ url: `/network/device-tag/${tagId}`, method: 'delete' })
}

export function addDeviceTags(deviceId, data) {
  return request({ url: `/network/device-tag/device/${deviceId}`, method: 'post', data })
}

export function getDeviceTags(deviceId) {
  return request({ url: `/network/device-tag/device/${deviceId}`, method: 'get' })
}

// 配置版本
export function getConfigVersionList(params) {
  return request({ url: '/network/config-version/list', method: 'get', params })
}

export function addConfigVersion(data) {
  return request({ url: '/network/config-version', method: 'post', data })
}

export function compareConfigVersions(params) {
  return request({ url: '/network/config-version/compare', method: 'get', params })
}
