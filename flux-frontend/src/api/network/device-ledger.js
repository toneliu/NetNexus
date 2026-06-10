import request from '@/utils/request'

// 机房管理
export function getRoomList(params) {
  return request({
    url: '/network/room/list',
    method: 'get',
    params
  })
}

export function getAllRooms() {
  return request({
    url: '/network/room/all',
    method: 'get'
  })
}

export function getRoom(roomId) {
  return request({
    url: `/network/room/${roomId}`,
    method: 'get'
  })
}

export function addRoom(data) {
  return request({
    url: '/network/room',
    method: 'post',
    data
  })
}

export function updateRoom(roomId, data) {
  return request({
    url: `/network/room/${roomId}`,
    method: 'put',
    data
  })
}

export function deleteRoom(roomId) {
  return request({
    url: `/network/room/${roomId}`,
    method: 'delete'
  })
}

// 机柜管理
export function getCabinetList(params) {
  return request({
    url: '/network/cabinet/list',
    method: 'get',
    params
  })
}

export function getCabinetsByRoom(roomId) {
  return request({
    url: `/network/cabinet/room/${roomId}`,
    method: 'get'
  })
}

export function getCabinet(cabinetId) {
  return request({
    url: `/network/cabinet/${cabinetId}`,
    method: 'get'
  })
}

export function addCabinet(data) {
  return request({
    url: '/network/cabinet',
    method: 'post',
    data
  })
}

export function updateCabinet(cabinetId, data) {
  return request({
    url: `/network/cabinet/${cabinetId}`,
    method: 'put',
    data
  })
}

export function deleteCabinet(cabinetId) {
  return request({
    url: `/network/cabinet/${cabinetId}`,
    method: 'delete'
  })
}

// 设备台账管理
export function getLedgerList(params) {
  return request({
    url: '/network/device-ledger/list',
    method: 'get',
    params
  })
}

export function getLedgersByCabinet(cabinetId) {
  return request({
    url: `/network/device-ledger/cabinet/${cabinetId}`,
    method: 'get'
  })
}

export function getDeviceStats() {
  return request({
    url: '/network/device-ledger/stats',
    method: 'get'
  })
}

export function getLedger(ledgerId) {
  return request({
    url: `/network/device-ledger/${ledgerId}`,
    method: 'get'
  })
}

export function addLedger(data) {
  return request({
    url: '/network/device-ledger',
    method: 'post',
    data
  })
}

export function updateLedger(ledgerId, data) {
  return request({
    url: `/network/device-ledger/${ledgerId}`,
    method: 'put',
    data
  })
}

export function deleteLedger(ledgerId) {
  return request({
    url: `/network/device-ledger/${ledgerId}`,
    method: 'delete'
  })
}

// 维护记录
export function getMaintenanceList(params) {
  return request({
    url: '/network/maintenance/list',
    method: 'get',
    params
  })
}

export function addMaintenance(data) {
  return request({
    url: '/network/maintenance',
    method: 'post',
    data
  })
}
