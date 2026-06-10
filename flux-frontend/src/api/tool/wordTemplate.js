import request from '@/utils/request'

// 查询Word模板列表
export function listWordTemplate(query) {
  return request({
    url: '/word-template/list',
    method: 'get',
    params: query
  })
}

// 查询Word模板详细
export function getWordTemplate(templateId) {
  return request({
    url: '/word-template/' + templateId,
    method: 'get'
  })
}

// 新增Word模板
export function addWordTemplate(data) {
  return request({
    url: '/word-template/add',
    method: 'post',
    data: data
  })
}

// 修改Word模板
export function updateWordTemplate(data) {
  return request({
    url: '/word-template/edit',
    method: 'put',
    data: data
  })
}

// 删除Word模板
export function delWordTemplate(templateId) {
  return request({
    url: '/word-template/' + templateId,
    method: 'delete'
  })
}

// 批量删除Word模板
export function batchDelWordTemplate(ids) {
  return request({
    url: '/word-template/batch',
    method: 'delete',
    data: { ids: ids }
  })
}

// 验证Word模板
export function validateWordTemplate(data) {
  return request({
    url: '/word-template/validate',
    method: 'post',
    data: data
  })
}

// 导出Word文档
export function exportWordDocument(data) {
  return request({
    url: '/word-template/export',
    method: 'post',
    data: data,
    responseType: 'blob'
  })
}

// 根据表名获取启用的模板
export function getTemplatesByTable(tableName) {
  return request({
    url: '/word-template/templates/' + tableName,
    method: 'get'
  })
}

// 上传Word模板文件
export function uploadWordTemplate(data) {
  return request({
    url: '/common/upload',
    method: 'post',
    headers: { 'Content-Type': 'multipart/form-data' },
    data: data
  })
}

// 获取数据库表列表
export function getDatabaseTables() {
  return request({
    url: '/word-template/database/tables',
    method: 'get'
  })
}

// 获取表字段信息
export function getTableFields(tableName) {
  return request({
    url: '/word-template/database/fields/' + tableName,
    method: 'get'
  })
} 