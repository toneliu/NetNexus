import request from '@/utils/request'

// 创建SSH会话
export function createSshSession(data) {
  return request({
    url: '/network/web-ssh/connect',
    method: 'post',
    data
  })
}

// 获取活跃会话
export function getActiveSessions() {
  return request({
    url: '/network/web-ssh/sessions',
    method: 'get'
  })
}

// 关闭会话
export function closeSshSession(sessionId) {
  return request({
    url: `/network/web-ssh/sessions/${sessionId}`,
    method: 'delete'
  })
}
