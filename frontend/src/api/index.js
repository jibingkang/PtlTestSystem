import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 300000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 响应拦截器
api.interceptors.response.use(
  response => response.data,
  error => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

// ==================== 标签相关API ====================

export const tagApi = {
  // 查询所有标签
  queryTags() {
    return api.get('/wms/associate/queryTags')
  },

  // 查询指定标签
  queryTagsByIds(tags) {
    return api.post('/wms/associate/queryTagsInTagIds', { tags })
  },

  // 根据基站查询标签
  queryTagsByRouter(routers) {
    return api.post('/wms/associate/queryTagsInRouterId', { routers })
  }
}

// ==================== 屏幕刷新相关API ====================

export const screenApi = {
  // Base64图片刷新
  refreshByImage(data) {
    return api.post('/wms/associate/refreshScreenByImgdata', data)
  },

  // 模板刷新
  updateScreen(data, path = '/wms/associate/refreshMovingTags') {
    return api.post(path, data)
  },

  // 移动方案刷新
  refreshMoving(data) {
    return api.post('/wms/associate/refreshMovingTags', data)
  },

  // 点灯
  lightTagLed(data, path = '/wms/associate/lightMovingTagsLed/v2') {
    return api.post(path, data)
  }
}

// ==================== 点灯相关API ====================

export const lightApi = {
  // 单独点灯
  lightTag(data) {
    return api.post('/wms/associate/lightTagsLed', data)
  },

  // 控制货架指示器
  ctrlIndicator(data) {
    return api.post('/wms/associate/ctrlShelfIndicator', data)
  }
}

// ==================== 模板相关API ====================

export const styleApi = {
  // 获取所有样式
  getStyles() {
    return api.post('/wms/associate/getStyles')
  },

  // 获取样式带字段
  getStylesWithFields() {
    return api.post('/wms/associate/getStylesWithFields')
  },

  // 获取样式详情
  getStyleMsg(data) {
    return api.post('/wms/associate/getStylesMsg', data)
  }
}

// ==================== 回调相关API ====================

export const callbackApi = {
  // 查询回调设置
  querySettings() {
    return api.post('/wms/associate/queryCallBackSettings')
  },

  // 设置回调
  setSettings(data) {
    return api.post('/wms/associate/setCallBackSettings', data)
  },

  // 获取日志
  getLogs(params) {
    return api.get('/logs', { params })
  },

  // 清空日志
  clearLogs() {
    return api.delete('/logs')
  },

  // 获取日志统计
  getLogStatistics() {
    return api.get('/logs/statistics')
  }
}

// ==================== 配置相关API ====================

export const configApi = {
  // 获取系统配置
  getConfig() {
    return api.get('/config')
  },

  // 更新配置
  updateConfig(data) {
    return api.put('/config', data)
  },

  // 获取回调端点列表
  getCallbackEndpoints() {
    return api.get('/config/callback-endpoints')
  },

  // 应用配置到PTL系统
  applyToPTL() {
    return api.post('/config/apply-to-ptl')
  }
}

// ==================== 数据同步API ====================

export const syncApi = {
  // 同步标签数据
  syncTags() {
    return api.post('/sync/tags')
  },

  // 获取本地标签列表
  getLocalTags() {
    return api.get('/sync/tags')
  },

  // 删除标签
  deleteTag(mac) {
    return api.delete(`/sync/tags/${mac}`)
  },

  // 同步基站数据
  syncRouters() {
    return api.post('/sync/routers')
  },

  // 获取本地基站列表
  getLocalRouters() {
    return api.get('/sync/routers')
  },

  // 删除基站
  deleteRouter(routerId) {
    return api.delete(`/sync/routers/${routerId}`)
  },

  // 同步模板数据
  syncStyles() {
    return api.post('/sync/styles')
  },

  // 获取本地模板列表
  getLocalStyles() {
    return api.get('/sync/styles')
  },

  // 获取模板详情
  getStyle(styleId) {
    return api.get(`/sync/styles/${styleId}`)
  },

  // 删除模板
  deleteStyle(styleId) {
    return api.delete(`/sync/styles/${styleId}`)
  },

  // 同步所有数据
  syncAll() {
    return api.post('/sync/all')
  }
}

// ==================== 任务管理API ====================
export const taskApi = {
  // 创建任务
  createTask(data) {
    return api.post('/tasks', data)
  },

  // 获取任务列表
  getTasks(params) {
    return api.get('/tasks', { params })
  },

  // 获取任务详情
  getTask(taskId) {
    return api.get(`/tasks/${taskId}`)
  },

  // 更新任务统计
  updateTaskStats(taskId, data) {
    if (!taskId) return Promise.resolve(null)
    return api.put(`/tasks/${taskId}`, data)
  },

  // 完成任务
 completeTask(taskId, status, tagResults = null) {
    if (!taskId) return Promise.resolve(null)
 return api.put(`/tasks/${taskId}/complete`, { status, tag_results: tagResults })
 },

  // 删除任务
  deleteTask(taskId) {
    return api.delete(`/tasks/${taskId}`)
  }
}

// ==================== 翻页测试相关API ====================

export const flipApi = {
  // 获取翻页测试数据
  getRecords(styleId) {
    return api.get('/flip/records', { params: { style_id: styleId } })
  },
  // 新增翻页测试数据
  createRecord(data) {
    return api.post('/flip/records', data)
  },
  // 批量导入翻页测试数据
  batchCreate(data) {
    return api.post('/flip/records/batch', data)
  },
  // 更新翻页测试数据
  updateRecord(id, data) {
    return api.put(`/flip/records/${id}`, data)
  },
  // 删除单条记录
  deleteRecord(id) {
    return api.delete(`/flip/records/${id}`)
  },
  // 按MAC批量删除
  deleteByMac(mac) {
    return api.delete(`/flip/records/mac/${mac}`)
  },
  // 清空所有记录
  clearAll() {
    return api.delete('/flip/records')
  }
}

export default api
