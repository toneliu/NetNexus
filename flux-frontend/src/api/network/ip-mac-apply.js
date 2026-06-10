import request from '@/utils/request'

// 获取申请列表
export function getApplyList(params) {
  return request({
    url: '/network/ip-mac-apply/list',
    method: 'get',
    params
  })
}

// 获取我的申请
export function getMyApplies(params) {
  return request({
    url: '/network/ip-mac-apply/my',
    method: 'get',
    params
  })
}

// 获取待审批列表
export function getPendingApprovals(params) {
  return request({
    url: '/network/ip-mac-apply/pending',
    method: 'get',
    params
  })
}

// 获取申请详情
export function getApply(applyId) {
  return request({
    url: `/network/ip-mac-apply/${applyId}`,
    method: 'get'
  })
}

// 提交申请
export function submitApply(data) {
  return request({
    url: '/network/ip-mac-apply',
    method: 'post',
    data
  })
}

// 审批通过
export function approveApply(applyId, data) {
  return request({
    url: `/network/ip-mac-apply/${applyId}/approve`,
    method: 'put',
    data
  })
}

// 审批拒绝
export function rejectApply(applyId, data) {
  return request({
    url: `/network/ip-mac-apply/${applyId}/reject`,
    method: 'put',
    data
  })
}

// 取消申请
export function cancelApply(applyId) {
  return request({
    url: `/network/ip-mac-apply/${applyId}/cancel`,
    method: 'put'
  })
}

// 获取绑定列表
export function getBindList(params) {
  return request({
    url: '/network/ip-mac-bind/list',
    method: 'get',
    params
  })
}

// 获取绑定详情
export function getBind(bindId) {
  return request({
    url: `/network/ip-mac-bind/${bindId}`,
    method: 'get'
  })
}

// 添加绑定
export function addBind(data) {
  return request({
    url: '/network/ip-mac-bind',
    method: 'post',
    data
  })
}

// 更新绑定
export function updateBind(bindId, data) {
  return request({
    url: `/network/ip-mac-bind/${bindId}`,
    method: 'put',
    data
  })
}

// 删除绑定
export function deleteBind(bindId) {
  return request({
    url: `/network/ip-mac-bind/${bindId}`,
    method: 'delete'
  })
}

// 检查IP是否可用
export function checkIpAvailable(ipAddress) {
  return request({
    url: `/network/ip-mac-bind/check/${ipAddress}`,
    method: 'get'
  })
}
