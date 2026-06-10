import request from '@/utils/request'

// 交换机管理
export function getSwitchList(params) {
  return request({ url: '/switch/list', method: 'get', params })
}
export function getSwitchById(id) {
  return request({ url: `/switch/getById/${id}`, method: 'get' })
}
export function addSwitch(data) {
  return request({ url: '/switch/add', method: 'post', data })
}
export function updateSwitch(data) {
  return request({ url: '/switch/update', method: 'put', data })
}
export function deleteSwitch(ids) {
  return request({ url: `/switch/delete/${ids}`, method: 'delete' })
}
export function sendConfig(id) {
  return request({ url: `/switch/sendConfig/${id}`, method: 'post' })
}
export function batchSendConfig(ids) {
  return request({ url: '/switch/batchSendConfig', method: 'post', data: ids })
}
export function batchAddSwitch(data) {
  return request({ url: '/switch/batchAddSwitch', method: 'post', data })
}

// 绑定管理
export function getBindingList(params) {
  return request({ url: '/switch/binding/list', method: 'get', params })
}
export function getBindingById(id) {
  return request({ url: `/switch/binding/getById/${id}`, method: 'get' })
}
export function addBinding(data) {
  return request({ url: '/switch/binding/add', method: 'post', data })
}
export function updateBinding(data) {
  return request({ url: '/switch/binding/update', method: 'put', data })
}
export function deleteBinding(ids) {
  return request({ url: `/switch/binding/delete/${ids}`, method: 'delete' })
}
export function sendBindingConfig(switchId) {
  return request({ url: `/switch/sendBindingConfig/${switchId}`, method: 'post' })
}
export function batchAddBinding(data) {
  return request({ url: '/switch/binding/batchAdd', method: 'post', data })
} 