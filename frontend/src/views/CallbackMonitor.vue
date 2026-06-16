<template>
  <div class="callback-monitor">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>回调监控</span>
          <el-space>
            <el-tag :type="wsConnected ? 'success' : 'danger'">
              {{ wsConnected ? '已连接' : '未连接' }}
            </el-tag>
            <el-button @click="connectWebSocket" :disabled="wsConnected">
              连接
            </el-button>
            <el-button @click="clearLogs">清空日志</el-button>
            <el-button v-if="selectedLogs.length > 0" type="danger" @click="batchDeleteLogs">
              批量删除 ({{ selectedLogs.length }})
            </el-button>
          </el-space>
        </div>
      </template>

      <el-form :inline="true" class="search-form">
        <el-form-item>
          <el-input 
            v-model="filterKeyword" 
            placeholder="模糊搜索（支持搜索MAC、基站ID、类型、数据等）" 
            clearable 
            @input="filterLogs"
            style="width: 400px;"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item label="回调类型">
          <el-select v-model="filterTypes" placeholder="全部" multiple clearable @change="filterLogs" style="width: 250px;">
            <el-option label="电量上报" value="电量上报" />
            <el-option label="按键事件" value="按键事件" />
            <el-option label="打印请求" value="打印请求" />
            <el-option label="标签注册确认" value="标签注册确认" />
            <el-option label="基站上线" value="基站上线" />
            <el-option label="基站离线" value="基站离线" />
            <el-option label="标签注册" value="标签注册" />
            <el-option label="点灯结果" value="点灯结果" />
            <el-option label="刷屏结果" value="刷屏结果" />
          </el-select>
        </el-form-item>
        <el-form-item label="MAC地址">
          <el-input v-model="filterMac" placeholder="输入MAC地址" clearable @input="filterLogs" />
        </el-form-item>
        <el-form-item label="基站ID">
          <el-input v-model="filterRouterId" placeholder="输入基站ID" clearable @input="filterLogs" />
        </el-form-item>
      </el-form>

      <el-table :data="displayLogs" stripe style="width: 100%" max-height="500" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" />
        <el-table-column type="index" label="序号" width="55" />
        <el-table-column prop="timestamp" label="时间" width="200">
          <template #default="scope">
            <span style="white-space: nowrap;">{{ formatTime(scope.row.timestamp) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="type" label="类型" width="120">
          <template #default="scope">
            <el-tag :type="getTypeTag(scope.row)">
              {{ getDisplayType(scope.row) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" width="100">
          <template #default="scope">
            {{ scope.row.description || scope.row.sub_type || '---' }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态描述" width="150">
          <template #default="scope">
            <el-tag :type="getStatusTag(scope.row)">
              {{ getStatusText(scope.row) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="mac" label="MAC地址" width="150" />
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <el-button size="small" @click="showData(scope.row)">查看</el-button>
            <el-button size="small" type="danger" @click="deleteLog(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="filteredLogs.length"
        :page-sizes="[20, 50, 100, 200]"
        layout="total, sizes, prev, pager, next"
        style="margin-top: 20px; justify-content: center;"
      />
    </el-card>

    <!-- 数据详情对话框 -->
    <el-dialog v-model="dataVisible" title="回调数据" width="600px">
      <el-input
        v-model="currentData"
        type="textarea"
        :rows="15"
        readonly
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElNotification } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { callbackApi } from '../api'

const logs = ref([])
const filteredLogs = ref([])
const wsConnected = ref(false)
const filterTypes = ref([])
const filterKeyword = ref('')
const filterMac = ref('')
const filterRouterId = ref('')
const dataVisible = ref(false)
const currentData = ref('')
const currentPage = ref(1)
const pageSize = ref(50)
const selectedLogs = ref([])
const sentNotifications = new Map()

let ws = null
let reconnectTimer = null

const displayLogs = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredLogs.value.slice(start, end)
})

const connectWebSocket = () => {
  if (ws) {
    ws.close()
  }

  ws = new WebSocket('ws://localhost:3000/ws')

  ws.onopen = () => {
    wsConnected.value = true
    ElMessage.success('WebSocket连接成功')
    console.log('WebSocket连接成功')
  }

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      console.log('收到回调:', data)

      // 添加到日志列表
      logs.value.unshift(data)
      filterLogs()

      // 只对新收到的消息显示通知，历史记录不显示
      showNotification(data)
    } catch (error) {
      console.error('解析WebSocket消息失败:', error)
    }
  }

  ws.onerror = (error) => {
    console.error('WebSocket错误:', error)
    ElMessage.error('WebSocket连接错误')
  }

  ws.onclose = () => {
    wsConnected.value = false
    console.log('WebSocket连接关闭')

    // 自动重连
    if (!reconnectTimer) {
      reconnectTimer = setTimeout(() => {
        connectWebSocket()
        reconnectTimer = null
      }, 3000)
    }
  }
}

const loadLogs = async () => {
  try {
    const response = await callbackApi.getLogs({ limit: 1000 })
    if (response.logs) {
      logs.value = response.logs
      filterLogs()
    }
  } catch (error) {
    console.error('加载日志失败:', error)
  }
}

const showNotification = (data) => {
  const key = `${data.type}_${data.mac || data.data?.mac}_${data.result || data.data?.result}_${data.timestamp}`
  const now = Date.now()
  const lastSent = sentNotifications.get(key)
  if (lastSent && now - lastSent < 5000) {
    return
  }
  sentNotifications.set(key, now)

  let title = data.type
  let message = ''
  let notifyType = getNotificationType(data.type)

  if (data.type === '基站状态') {
    const routerId = data.routerId || data.data?.routerId || data.data?.RouterId || data.data?.id || data.data?.ID || '未知'
    const state = data.state || data.data?.state || data.data?.State || 0
    const ip = data.ip || data.data?.ip || data.data?.IP || '未知'
    
    if (state === 1 || state === '1' || state === true) {
      title = '基站上线'
      notifyType = 'success'
    } else {
      title = '基站离线'
      notifyType = 'error'
    }
    message = `基站ID: ${routerId}\nIP地址: ${ip}\n状态: ${state === 1 || state === '1' || state === true ? '上线' : '离线'}`
  } else if (data.type === '按键事件') {
    const mac = data.mac || data.data?.mac || data.data?.MAC || '未知'
    const result = data.result !== null && data.result !== undefined ? data.result : (data.data?.result !== null && data.data?.result !== undefined ? data.data?.result : '未知')
    const resultText = data.data?.result_text || data.data?.resultText || ''
    const btnText = resultText ? `(${resultText})` : ''
    message = `MAC: ${mac}\n按键值: ${result}${btnText}`
  } else if (data.type === '点灯结果' || data.type === '刷屏结果') {
    const mac = data.mac || '未知'
    const power = data.data?.power || data.data?.Power || data.power || '未知'
    const msg = data.message || data.data?.message || data.data?.Message || ''
    const success = data.success !== undefined ? data.success : (data.data?.success !== undefined ? data.data?.success : (data.data?.result !== undefined ? data.data?.result : null))
    const statusText = success === true ? '成功' : (success === false ? '失败' : '')
    message = `MAC: ${mac}\n电量: ${power}%\n${statusText ? '状态: ' + statusText : ''}${msg ? '\n消息: ' + msg : ''}`
    notifyType = success === true ? 'success' : 'error'
  } else {
    const mac = data.mac || data.data?.mac || data.data?.MAC || '未知'
    const power = data.data?.power || data.data?.Power || '未知'
    const rssi = data.data?.rssi || data.data?.RSSI || '未知'
    const routerId = data.data?.routerId || data.data?.RouterId || data.data?.routerId || '未知'
    message = `MAC: ${mac}\n电量: ${power}%\n信号: ${rssi}dBm\n基站: ${routerId}`
  }

  ElNotification({
    title: title,
    message: message,
    position: 'bottom-right',
    duration: 3000,
    type: notifyType,
    offsetBottom: 16,
    offsetRight: 16
  })
}

const clearLogs = async () => {
  try {
    await callbackApi.clearLogs()
    logs.value = []
    filteredLogs.value = []
    ElMessage.success('日志已清空')
  } catch (error) {
    ElMessage.error('清空日志失败：' + error.message)
  }
}

const deleteLog = (row) => {
  const idx = logs.value.indexOf(row);
  if (idx !== -1) {
    logs.value.splice(idx, 1);
    filterLogs();
  }
}

const handleSelectionChange = (selection) => {
  selectedLogs.value = selection;
}

const batchDeleteLogs = () => {
  if (selectedLogs.value.length === 0) return;
  for (const row of selectedLogs.value) {
    const idx = logs.value.indexOf(row);
    if (idx !== -1) logs.value.splice(idx, 1);
  }
  selectedLogs.value = [];
  filterLogs();
}

const filterLogs = () => {
  let result = logs.value

  if (filterKeyword.value) {
    const keyword = filterKeyword.value.toLowerCase()
    result = result.filter(log => {
      const type = (log.type || '').toLowerCase()
      const mac = (log.mac || '').toLowerCase()
      const routerId = (log.routerId || log.data?.routerId || log.data?.RouterId || log.data?.id || log.data?.ID || '').toString().toLowerCase()
      const dataStr = JSON.stringify(log.data || {}).toLowerCase()
      const status = getStatusText(log).toLowerCase()
      
      return type.includes(keyword) || mac.includes(keyword) || routerId.includes(keyword) || dataStr.includes(keyword) || status.includes(keyword)
    })
  }

  if (filterTypes.value.length > 0) {
    result = result.filter(log => {
      const displayType = getDisplayType(log)
      return filterTypes.value.includes(displayType)
    })
  }

  if (filterMac.value) {
    result = result.filter(log => log.mac && log.mac.includes(filterMac.value))
  }

  if (filterRouterId.value) {
    const routerId = filterRouterId.value.toString()
    result = result.filter(log => {
      const logRouterId = (log.routerId || log.data?.routerId || log.data?.RouterId || log.data?.id || log.data?.ID || '').toString()
      return logRouterId.includes(routerId)
    })
  }

  filteredLogs.value = result
}

const showData = (row) => {
  currentData.value = JSON.stringify(row, null, 2)
  dataVisible.value = true
}

const formatTime = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')
  const milliseconds = String(date.getMilliseconds()).padStart(3, '0')
  return `${year}/${month}/${day} ${hours}:${minutes}:${seconds}.${milliseconds}`
}

const getTypeTag = (row) => {
  const type = row.type
  if (type === '基站状态') {
    const state = row.state || row.data?.state || row.data?.State || 0
    return state === 1 || state === '1' || state === true ? 'success' : 'danger'
  }
  const typeMap = {
    '电量上报': 'success',
    '按键事件': 'warning',
    '打印请求': 'info',
    '标签注册确认': 'primary',
    '标签注册': 'primary',
    '基站登录确认': 'primary',
    '基站上线': 'success',
    '基站离线': 'danger',
    '点灯结果': 'success',
    '刷屏结果': 'success'
  }
  return typeMap[type] || ''
}

const getDisplayType = (row) => {
  const type = row.type
  if (type === '基站状态') {
    const state = row.state || row.data?.state || row.data?.State || 0
    return state === 1 || state === '1' || state === true ? '基站上线' : '基站离线'
  }
  return type
}

const getNotificationType = (type) => {
  const typeMap = {
    '电量上报': 'success',
    '按键事件': 'warning',
    '打印请求': 'info',
    '标签注册确认': 'primary',
    '标签注册': 'primary',
    '基站登录确认': 'primary',
    '基站上线': 'success',
    '基站离线': 'error',
    '基站状态': 'success',
    '点灯结果': 'success',
    '刷屏结果': 'success'
  }
  return typeMap[type] || 'info'
}

const getStatusTag = (row) => {
  const type = row.type
  
  if (type === '刷屏结果' || type === '点灯结果') {
    const success = row.success || row.data?.success || row.data?.Success || row.data?.result || row.data?.Result
    return success ? 'success' : 'danger'
  }
  
  if (type === '基站状态') {
    const state = row.state || row.data?.state || row.data?.State || 0
    return state === 1 || state === '1' || state === true ? 'success' : 'danger'
  }
  
  if (type === '按键事件') {
    return 'warning'
  }
  
  if (type === '电量上报') {
    const power = parseInt(row.data?.power || row.data?.Power || 100)
    return power < 20 ? 'danger' : power < 50 ? 'warning' : 'success'
  }
  
  if (type === '标签注册') {
    const success = row.success || row.data?.success || row.data?.result
    return success ? 'success' : 'danger'
  }
  
  return 'info'
}

const getStatusText = (row) => {
  const type = row.type
  
  if (type === '刷屏结果') {
    const success = row.success || row.data?.success || row.data?.Success || row.data?.result || row.data?.Result
    if (success) {
      return '刷屏成功'
    } else {
      const message = row.message || row.data?.message || row.data?.Message || '失败'
      return `刷屏失败: ${message}`
    }
  }
  
  if (type === '点灯结果') {
    const success = row.success || row.data?.success || row.data?.Success || row.data?.result || row.data?.Result
    if (success) {
      return '点灯成功'
    } else {
      const message = row.message || row.data?.message || row.data?.Message || '失败'
      return `点灯失败: ${message}`
    }
  }
  
  if (type === '基站状态') {
    const state = row.state || row.data?.state || row.data?.State || 0
    const routerId = row.routerId || row.data?.routerId || row.data?.RouterId || row.data?.id || row.data?.ID || '未知'
    return state === 1 || state === '1' || state === true ? `上线(ID:${routerId})` : `离线(ID:${routerId})`
  }
  
  if (type === '按键事件') {
    const result = row.result !== null && row.result !== undefined ? row.result : (row.data?.result !== null && row.data?.result !== undefined ? row.data?.result : (row.data?.Result !== null && row.data?.Result !== undefined ? row.data?.Result : (row.data?.keyValue !== null && row.data?.keyValue !== undefined ? row.data?.keyValue : '未知')))
    const resultText = row.data?.result_text || row.data?.resultText || ''
    const btnText = resultText ? `(${resultText})` : ''
    return `按键(${result})${btnText}`
  }
  
  if (type === '电量上报') {
    const power = parseInt(row.data?.power || row.data?.Power || 100)
    if (power < 20) {
      return `低电量(${power}%)`
    } else if (power < 50) {
      return `电量偏低(${power}%)`
    } else {
      return `电量正常(${power}%)`
    }
  }
  
  if (type === '标签注册') {
    const success = row.success || row.data?.success || row.data?.result
    return success ? '注册成功' : '注册失败'
  }
  
  if (type === '标签注册确认') {
    return '已确认'
  }
  
  if (type === '打印请求') {
    return '请求中'
  }
  
  return '-'
}

onMounted(() => {
  loadLogs()
  connectWebSocket()
})

onUnmounted(() => {
  if (ws) {
    ws.close()
  }
  if (reconnectTimer) {
    clearTimeout(reconnectTimer)
  }
})
</script>

<style scoped>
.callback-monitor {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 20px;
}
</style>
