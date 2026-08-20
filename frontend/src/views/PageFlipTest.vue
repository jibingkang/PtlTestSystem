<template>
  <div class="pageflip-test">
    <!-- 顶部模板选择 -->
    <el-card style="margin-bottom: 20px;">
      <div style="display: flex; align-items: center; gap: 12px;">
        <span style="font-weight: bold;">模板选择：</span>
        <el-select v-model="form.styleid" placeholder="选择模板" @change="onTemplateChange" style="width: 200px;">
          <el-option v-for="s in styles" :key="s.id" :label="s.name" :value="s.id" />
        </el-select>
        <el-button @click="loadStyles" :loading="loadingStyles">
          <el-icon><Refresh /></el-icon>刷新模板
        </el-button>
      </div>
    </el-card>

    <el-row :gutter="20">
      <!-- 左侧预览 -->
      <el-col :span="6">
        <el-card>
          <div v-if="selectedStyle" class="tag-preview">
            <div class="preview-header">{{ selectedStyle.name }}</div>
            <img v-if="selectedStyle.previewImgName" :src="getPreviewUrl(selectedStyle.previewImgName)" class="preview-image" style="max-width:100%;max-height:300px;object-fit:contain;" @error="e => e.target.style.display='none'" />
            <div v-else class="no-preview"><el-icon size="48"><Picture /></el-icon><span>暂无预览图</span></div>
          </div>
          <div v-else class="empty-preview"><el-icon size="64"><Picture /></el-icon><span>请选择模板</span></div>
        </el-card>
      </el-col>

      <!-- 右侧配置 -->
      <el-col :span="18">
        <el-card>
          <!-- 亮灯配置 -->
          <el-divider>亮灯配置</el-divider>
          <el-form :inline="true">
            <el-form-item label="亮灯颜色">
              <el-select v-model="form.ledrgb" style="width: 120px;">
                <el-option label="红色" value="ff0000" />
                <el-option label="绿色" value="ff00" />
                <el-option label="蓝色" value="ff" />
                <el-option label="黄色" value="ffff00" />
                <el-option label="白色" value="ffffff" />
                <el-option label="紫色" value="ff00ff" />
                <el-option label="无色" value="0" />
              </el-select>
            </el-form-item>
            <el-form-item label="亮灯模式">
              <el-select v-model="form.ledmode" style="width: 120px;">
                <el-option label="常亮" :value="0" />
                <el-option label="快闪" :value="1" />
                <el-option label="慢闪" :value="2" />
                <el-option label="超快闪" :value="200" />
              </el-select>
            </el-form-item>
            <el-form-item label="超时时间">
              <el-input-number v-model="form.outtime" :min="1" style="width: 140px;" />
              <span style="margin-left: 5px;">秒</span>
            </el-form-item>
          </el-form>

          <!-- 翻页开关 + 操作按钮 -->
          <el-divider>翻页控制</el-divider>
          <div style="display: flex; align-items: center; gap: 20px; flex-wrap: wrap;">
            <div style="display: flex; align-items: center; gap: 8px;">
              <span>翻页功能：</span>
              <el-switch v-model="flipEnabled" active-text="开启" inactive-text="关闭" />
              <el-tag :type="wsConnected ? 'success' : 'danger'" size="small">{{ wsConnected ? '已连接' : '未连接' }}</el-tag>
            </div>
            <el-button type="primary" @click="showAddDialog">
              <el-icon><Plus /></el-icon>添加数据
            </el-button>
            <el-button @click="loadRecords">
              <el-icon><Refresh /></el-icon>刷新列表
            </el-button>
            <el-button @click="exportRecords">
              <el-icon><Download /></el-icon>导出
            </el-button>
            <el-button type="danger" @click="batchDeleteRecords" :disabled="selectedRows.length === 0">
              批量删除{{ selectedRows.length > 0 ? `(${selectedRows.length})` : '' }}
            </el-button>
            <el-button @click="showImportDialog">
              <el-icon><Upload /></el-icon>导入
            </el-button>
            <el-button type="danger" @click="clearAllRecords" :disabled="records.length === 0">清空全部</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 翻页状态信息 - 多标签颜色区分 -->
    <div v-if="Object.keys(pageIndexMap).length > 0" style="margin-top: 15px; display: flex; flex-wrap: wrap; gap: 10px;">
      <el-tag
        v-for="(recordId, mac) in pageIndexMap"
        :key="mac"
        :style="{ backgroundColor: macColor(mac), color: '#fff', borderColor: macColor(mac) }"
      >
        {{ mac }} 第 {{ getPageIndex(mac, recordId) + 1 }}/{{ getMacRecordCount(mac) }} 条
      </el-tag>
    </div>

    <!-- 数据表格 -->
    <el-card style="margin-top: 20px;">
      <el-table :data="records" style="width: 100%;" :row-style="tableRowStyle" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="50" />
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="mac" label="MAC地址" width="160" />
        <el-table-column v-for="key in fieldKeys" :key="key" :label="key">
          <template #default="scope">
            {{ scope.row.fields[key] || '' }}
          </template>
        </el-table-column>
        <el-table-column prop="ledrgb" label="亮灯颜色" width="100" />
        <el-table-column prop="ledmode" label="亮灯模式" width="90">
          <template #default="scope">{{ modeLabel(scope.row.ledmode) }}</template>
        </el-table-column>
        <el-table-column prop="outtime" label="超时(s)" width="80" />
        <el-table-column label="更新状态" width="100">
          <template #default="scope">
            <el-tag v-if="scope.row.update_status === 1" type="success" size="small">成功</el-tag>
            <el-tag v-else-if="scope.row.update_status === 2" type="danger" size="small">失败</el-tag>
            <el-tag v-else type="info" size="small">未更新</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="scope">
            <el-button type="primary" size="small" link @click="showEditDialog(scope.row)">编辑</el-button>
            <el-button type="danger" size="small" link @click="deleteRecord(scope.row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="records.length"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        style="margin-top: 15px; justify-content: center;"
      />
    </el-card>

    <!-- 添加/编辑数据对话框 -->
    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑翻页数据' : '添加翻页数据'" width="500px">
      <el-form :model="dialogForm" label-width="100px">
        <el-form-item label="标签MAC" required>
          <el-select
            v-model="dialogForm.mac"
            filterable
            allow-create
            clearable
            default-first-option
            placeholder="输入或选择MAC地址"
            style="width: 100%;"
            :loading="macSearchLoading"
            @focus="loadMacOptions"
          >
            <el-option v-for="m in macOptions" :key="m" :label="m" :value="m" />
          </el-select>
        </el-form-item>
        <el-form-item v-for="key in fieldKeys" :key="key" :label="key">
          <el-input v-model="dialogForm.fields[key]" :placeholder="key" />
        </el-form-item>
        <el-form-item label="亮灯颜色">
          <el-select v-model="dialogForm.ledrgb">
            <el-option label="红色" value="ff0000" />
            <el-option label="绿色" value="ff00" />
            <el-option label="蓝色" value="ff" />
            <el-option label="黄色" value="ffff00" />
            <el-option label="白色" value="ffffff" />
            <el-option label="紫色" value="ff00ff" />
            <el-option label="无色" value="0" />
          </el-select>
        </el-form-item>
        <el-form-item label="亮灯模式">
          <el-select v-model="dialogForm.ledmode">
            <el-option label="常亮" :value="0" />
            <el-option label="快闪" :value="1" />
            <el-option label="慢闪" :value="2" />
            <el-option label="超快闪" :value="200" />
          </el-select>
        </el-form-item>
        <el-form-item label="超时时间">
          <el-input-number v-model="dialogForm.outtime" :min="1" style="width: 140px;" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSaveRecord" :loading="saving">{{ editingId ? '保存修改' : '确定添加' }}</el-button>
      </template>
    </el-dialog>

    <!-- 导入对话框 -->
    <el-dialog v-model="importDialogVisible" title="导入翻页数据" width="500px">
      <el-upload
        ref="uploadRef"
        drag
        :auto-upload="false"
        :on-change="handleFileChange"
        :limit="1"
        accept=".xlsx,.xls"
      >
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div class="el-upload__text">拖拽文件到此处 或 <em>点击上传</em></div>
        <template #tip>
          <div class="el-upload__tip">仅支持 .xlsx / .xls 格式</div>
        </template>
      </el-upload>
      <template #footer>
        <el-button @click="importDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmImport" :loading="importing">确认导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Refresh, Picture, Download, Upload, UploadFilled } from '@element-plus/icons-vue'
import * as XLSX from 'xlsx'
import { screenApi, flipApi, syncApi, configApi } from '../api'
import { storage } from '../utils/storage'

// 模板
const styles = ref([])
const loadingStyles = ref(false)
const selectedStyle = ref(null)
const fieldKeys = computed(() => Object.keys(currentFields))
const currentFields = reactive({})

const form = reactive({
  styleid: null,
  mappingtype: 791,
  ledrgb: 'ff0000',
  ledmode: 0,
  outtime: 30
})

const config = reactive({
  updateScreenPath: '/wms/associate/refreshMovingTags',
  ptlBaseUrl: 'http://192.168.1.88:9090'
})

// 翻页
const flipEnabled = ref(false)
const wsConnected = ref(false)
const pageIndexMap = reactive({})
const keyThrottle = {}

// 数据记录
const records = ref([])
const dialogVisible = ref(false)
const editingId = ref(null)
const saving = ref(false)
const dialogForm = reactive({
  mac: '',
  ledrgb: 'ff0000',
  ledmode: 0,
  outtime: 30,
  fields: {}
})

const pagination = reactive({ page: 1, pageSize: 20 })

// MAC模糊搜索
const macOptions = ref([])
const macSearchLoading = ref(false)

// 导入导出
const importDialogVisible = ref(false)
const importing = ref(false)
const importFile = ref(null)
const uploadRef = ref(null)
const selectedRows = ref([])

// MAC颜色映射
const macColorIndex = reactive({})
const macColors = ['#409eff', '#67c23a', '#e6a23c', '#f56c6c', '#909399', '#b37feb', '#36cfc9', '#ff85c0']
let colorCounter = 0

const macColor = (mac) => {
  if (!(mac in macColorIndex)) {
    macColorIndex[mac] = macColors[colorCounter % macColors.length]
    colorCounter++
  }
  return macColorIndex[mac]
}

// 动态注入MAC颜色样式
const macStyleEl = ref(null)
const updateMacStyles = () => {
  let css = ''
  records.value.forEach(r => {
    if (r.is_active) {
      const color = macColor(r.mac)
      css += `.flip-active-row-${r.id} { background-color: ${color}22 !important; border-left: 3px solid ${color} !important; }\n`
    }
  })
  if (!macStyleEl.value) {
    macStyleEl.value = document.createElement('style')
    macStyleEl.value.id = 'flip-mac-styles'
    document.head.appendChild(macStyleEl.value)
  }
  macStyleEl.value.textContent = css
}
watch(() => records.value, updateMacStyles, { deep: true })

const modeLabel = (mode) => {
  const map = { 0: '常亮', 1: '快闪', 2: '慢闪', 200: '超快闪' }
  return map[mode] || mode
}

const modeValue = (label) => {
  const map = { '常亮': 0, '快闪': 1, '慢闪': 2, '超快闪': 200 }
  return map[label] ?? label
}

let ws = null
let reconnectTimer = null

// ==================== 模板相关 ====================
const loadStyles = async () => {
  loadingStyles.value = true
  try {
    const response = await syncApi.getLocalStyles()
    styles.value = response.map(s => ({
      id: s.styleId,
      name: s.name,
      width: s.width,
      height: s.height,
      mappingtype: s.mappingtype,
      previewImgName: s.previewImgName
    }))
    // 恢复上次选择的模板
    const savedStyleId = storage.get('pageflip.styleId')
    if (savedStyleId && styles.value.find(s => s.id === savedStyleId)) {
      form.styleid = savedStyleId
      await onTemplateChange(savedStyleId)
    }
  } catch (e) {
    ElMessage.error('加载模板失败: ' + (e.message || '网络错误'))
  } finally {
    loadingStyles.value = false
  }
}

const onTemplateChange = async (styleId) => {
  selectedStyle.value = styles.value.find(s => s.id === styleId) || null
  if (!selectedStyle.value) return
  // 持久化选择的模板
  storage.set('pageflip.styleId', styleId)
  form.mappingtype = selectedStyle.value.mappingtype || 791
  Object.keys(currentFields).forEach(k => delete currentFields[k])

  try {
    const detail = await syncApi.getStyle(styleId)
    if (detail && detail.styleFields) {
      try {
        const fields = typeof detail.styleFields === 'string'
          ? JSON.parse(detail.styleFields)
          : detail.styleFields
        fields.forEach(f => {
          if (typeof f === 'string') currentFields[f] = ''
          else if (typeof f === 'object') Object.keys(f).forEach(k => currentFields[k] = f[k] || '')
        })
      } catch (e) { console.error('解析模板字段失败:', e) }
    }
    selectedStyle.value = { ...selectedStyle.value, styleFields: detail?.styleFields }
  } catch (e) {
    console.error('加载模板详情失败:', e)
  }
  loadRecords()
}

const getPreviewUrl = (name) => `${config.ptlBaseUrl}/wms/${name}`

// ==================== MAC模糊搜索 ====================
const loadMacOptions = async () => {
  if (macOptions.value.length > 0) return
  macSearchLoading.value = true
  try {
    // 从已存在的记录和标签中获取MAC列表
    const macSet = new Set()
    records.value.forEach(r => macSet.add(r.mac))
    try {
      const tagsResp = await syncApi.getLocalTags()
      ;(tagsResp || []).forEach(t => { if (t.mac) macSet.add(t.mac) })
    } catch (e) { /* ignore */ }
    macOptions.value = [...macSet].sort()
  } catch (e) {
    console.error('加载MAC选项失败:', e)
  } finally {
    macSearchLoading.value = false
  }
}

// ==================== 数据管理 ====================
const loadRecords = async () => {
  if (!form.styleid) return
  try {
    const response = await flipApi.getRecords(form.styleid)
    records.value = (response.data || []).map(r => ({ ...r, is_active: false }))
  } catch (e) {
    console.error('加载翻页记录失败:', e)
  }
}

const showAddDialog = () => {
  if (!form.styleid) { ElMessage.warning('请先选择模板'); return }
  editingId.value = null
  // 保留上一次的添加记录
  const last = storage.get('pageflip.lastAdd')
  if (last && last.styleId === form.styleid) {
    dialogForm.mac = last.mac || ''
    dialogForm.ledrgb = last.ledrgb || form.ledrgb
    dialogForm.ledmode = last.ledmode ?? form.ledmode
    dialogForm.outtime = last.outtime ?? form.outtime
    dialogForm.fields = {}
    fieldKeys.value.forEach(k => dialogForm.fields[k] = (last.fields && last.fields[k]) || '')
  } else {
    dialogForm.mac = ''
    dialogForm.ledrgb = form.ledrgb
    dialogForm.ledmode = form.ledmode
    dialogForm.outtime = form.outtime
    dialogForm.fields = {}
    fieldKeys.value.forEach(k => dialogForm.fields[k] = '')
  }
  dialogVisible.value = true
}

const showEditDialog = (row) => {
  editingId.value = row.id
  dialogForm.mac = row.mac
  dialogForm.ledrgb = row.ledrgb
  dialogForm.ledmode = row.ledmode
  dialogForm.outtime = row.outtime
  dialogForm.fields = { ...(row.fields || {}) }
  fieldKeys.value.forEach(k => { if (!(k in dialogForm.fields)) dialogForm.fields[k] = '' })
  dialogVisible.value = true
}

const handleSaveRecord = async () => {
  if (!dialogForm.mac.trim()) { ElMessage.warning('请输入MAC地址'); return }
  saving.value = true
  try {
    const payload = {
      mac: dialogForm.mac.trim(),
      style_id: form.styleid,
      style_name: selectedStyle.value?.name || '',
      mappingtype: form.mappingtype,
      ledrgb: dialogForm.ledrgb,
      ledmode: dialogForm.ledmode,
      outtime: dialogForm.outtime,
      fields: dialogForm.fields
    }
    if (editingId.value) {
      await flipApi.updateRecord(editingId.value, payload)
      ElMessage.success('修改成功')
    } else {
      await flipApi.createRecord(payload)
      ElMessage.success('添加成功')
      // 保留上次添加记录
      storage.set('pageflip.lastAdd', {
        mac: dialogForm.mac.trim(),
        ledrgb: dialogForm.ledrgb,
        ledmode: dialogForm.ledmode,
        outtime: dialogForm.outtime,
        fields: { ...dialogForm.fields },
        styleId: form.styleid
      })
    }
    dialogVisible.value = false
    loadRecords()
  } catch (e) {
    ElMessage.error((editingId.value ? '修改' : '添加') + '失败: ' + (e.message || '网络错误'))
  } finally {
    saving.value = false
  }
}

const deleteRecord = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除该记录？', '提示', { type: 'warning' })
    await flipApi.deleteRecord(id)
    ElMessage.success('已删除')
    loadRecords()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

const clearAllRecords = async () => {
  try {
    await ElMessageBox.confirm('确定清空所有翻页数据？', '警告', { type: 'warning' })
    await flipApi.clearAll()
    records.value = []
    Object.keys(pageIndexMap).forEach(k => delete pageIndexMap[k])
    ElMessage.success('已清空')
  } catch (e) { /* cancel */ }
}

// ==================== Excel 导入导出 ====================
const handleSelectionChange = (rows) => {
  selectedRows.value = rows
}

const exportRecords = () => {
  const exportData = selectedRows.value.length > 0 ? selectedRows.value : records.value
  if (exportData.length === 0) { ElMessage.warning('暂无数据可导出'); return }
  try {
    // 配置sheet
    const configData = [{
      模板ID: form.styleid,
      模板名称: selectedStyle.value?.name || '',
      亮灯颜色: form.ledrgb,
      亮灯模式: modeLabel(form.ledmode),
      超时时间: form.outtime
    }]
    const configSheet = XLSX.utils.json_to_sheet(configData)

    // 数据sheet
    const dataList = exportData.map(r => ({
      MAC地址: r.mac,
      ...(r.fields || {}),
      亮灯颜色: r.ledrgb,
      亮灯模式: modeLabel(r.ledmode),
      超时时间: r.outtime
    }))
    const dataSheet = XLSX.utils.json_to_sheet(dataList)

    const wb = XLSX.utils.book_new()
    XLSX.utils.book_append_sheet(wb, configSheet, '配置')
    XLSX.utils.book_append_sheet(wb, dataSheet, '翻页数据')
    XLSX.writeFile(wb, `翻页数据_${selectedStyle.value?.name || ''}_${Date.now()}.xlsx`)
    ElMessage.success(`导出成功 (${dataList.length} 条)`)
  } catch (e) {
    ElMessage.error('导出失败: ' + e.message)
  }
}

const batchDeleteRecords = async () => {
  if (selectedRows.value.length === 0) { ElMessage.warning('请先勾选要删除的记录'); return }
  try {
    await ElMessageBox.confirm(`确定删除选中的 ${selectedRows.value.length} 条记录？`, '批量删除', { type: 'warning' })
    const ids = selectedRows.value.map(r => r.id)
    await Promise.all(ids.map(id => flipApi.deleteRecord(id)))
    ElMessage.success(`已删除 ${ids.length} 条记录`)
    selectedRows.value = []
    loadRecords()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('批量删除失败')
  }
}

const showImportDialog = () => {
  if (!form.styleid) { ElMessage.warning('请先选择模板'); return }
  importFile.value = null
  importDialogVisible.value = true
}

const handleFileChange = (file) => {
  importFile.value = file.raw
}

const confirmImport = async () => {
  if (!importFile.value) { ElMessage.warning('请选择文件'); return }
  importing.value = true
  try {
    const data = await new Promise((resolve, reject) => {
      const reader = new FileReader()
      reader.onload = (e) => resolve(new Uint8Array(e.target.result))
      reader.onerror = reject
      reader.readAsArrayBuffer(importFile.value)
    })
    const wb = XLSX.read(data, { type: 'array' })

    // 读取配置sheet
    if (wb.SheetNames.includes('配置')) {
      const configRows = XLSX.utils.sheet_to_json(wb.Sheets['配置'])
      if (configRows.length > 0) {
        const cfg = configRows[0]
        if (cfg['亮灯颜色']) form.ledrgb = String(cfg['亮灯颜色'])
        if (cfg['亮灯模式'] !== undefined) form.ledmode = modeValue(cfg['亮灯模式'])
        if (cfg['超时时间'] !== undefined) form.outtime = Number(cfg['超时时间'])
      }
    }

    // 读取数据sheet
    const sheetName = wb.SheetNames.includes('翻页数据') ? '翻页数据' : wb.SheetNames[0]
    const rows = XLSX.utils.sheet_to_json(wb.Sheets[sheetName])
    if (rows.length === 0) { ElMessage.warning('文件中无数据'); return }

    // 提取模板字段名
    const fieldNames = fieldKeys.value
    const records_data = rows.map(row => {
      const fields = {}
      fieldNames.forEach(k => {
        if (row[k] !== undefined) fields[k] = String(row[k] || '')
      })
      return {
        mac: String(row['MAC地址'] || row['mac'] || ''),
        ledrgb: String(row['亮灯颜色'] || form.ledrgb),
        ledmode: modeValue(row['亮灯模式'] ?? form.ledmode),
        outtime: Number(row['超时时间'] ?? form.outtime),
        fields
      }
    }).filter(r => r.mac)

    if (records_data.length === 0) { ElMessage.warning('未解析到有效的MAC地址'); return }

    await flipApi.batchCreate({
      style_id: form.styleid,
      style_name: selectedStyle.value?.name || '',
      mappingtype: form.mappingtype,
      records: records_data
    })
    ElMessage.success(`成功导入 ${records_data.length} 条记录`)
    importDialogVisible.value = false
    importFile.value = null
    if (uploadRef.value) uploadRef.value.clearFiles()
    loadRecords()
  } catch (e) {
    ElMessage.error('导入失败: ' + (e.message || '网络错误'))
  } finally {
    importing.value = false
  }
}

const getMacRecordCount = (mac) => records.value.filter(r => r.mac === mac).length

const getPageIndex = (mac, recordId) => {
  const macRecs = records.value.filter(r => r.mac === mac)
  return macRecs.findIndex(r => r.id === recordId)
}

const tableRowStyle = ({ row, rowIndex }) => {
  if (row.is_active) {
    const color = macColor(row.mac)
    return { backgroundColor: color + '22', borderLeft: `3px solid ${color}` }
  }
  if (rowIndex % 2 === 1) {
    return { backgroundColor: '#fafafa' }
  }
  return {}
}

// ==================== WebSocket 翻页 ====================
const connectWebSocket = () => {
  if (ws) ws.close()
  ws = new WebSocket('ws://localhost:3000/ws')
  ws.onopen = () => { wsConnected.value = true }
  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      if (data.type === '按键事件') handleKeyEvent(data)
    } catch (e) {}
  }
  ws.onclose = () => {
    wsConnected.value = false
    if (!reconnectTimer) {
      reconnectTimer = setTimeout(() => { connectWebSocket(); reconnectTimer = null }, 3000)
    }
  }
  ws.onerror = () => {}
}

const handleKeyEvent = (data) => {
  if (!flipEnabled.value) return
  const mac = data.mac
  const result = data.result
  // result: 1=下翻页, 3=上翻页, 0=确认
  if (result !== 1 && result !== 3) return

  // 500ms防抖
  const now = Date.now()
  const throttleKey = `${mac}_${result}`
  if (keyThrottle[throttleKey] && now - keyThrottle[throttleKey] < 500) return
  keyThrottle[throttleKey] = now

  const macRecords = records.value.filter(r => r.mac === mac)
  if (macRecords.length === 0) return

  const currentIdx = macRecords.findIndex(r => r.id === pageIndexMap[mac])
  let idx = currentIdx >= 0 ? currentIdx : 0
  if (result === 1) {
    idx = idx < macRecords.length - 1 ? idx + 1 : 0
  } else if (result === 3) {
    idx = idx > 0 ? idx - 1 : macRecords.length - 1
  }
  const record = macRecords[idx]
  pageIndexMap[mac] = record.id
  macRecords.forEach(r => r.is_active = false)
  record.is_active = true
  updateMacStyles()
  const payload = {
    mac: record.mac,
    mappingtype: record.mappingtype || form.mappingtype,
    styleid: record.style_id,
    ledrgb: record.ledrgb,
    ledstate: String(record.ledmode || 0),
    outtime: String(record.outtime || 30),
    cmdtoken: Date.now().toString(),
    ...(record.fields || {})
  }
  screenApi.updateScreen([payload], config.updateScreenPath)
    .then(() => {
      record.update_status = 1
      flipApi.updateRecord(record.id, { update_status: 1 }).catch(() => {})
    })
    .catch(() => {
      record.update_status = 2
      flipApi.updateRecord(record.id, { update_status: 2 }).catch(() => {})
    })
}

// ==================== 加载配置 ====================
const loadConfig = async () => {
  try {
    const response = await configApi.getConfig()
    const data = response.data || response
    if (data.ptl_base_url) {
      config.ptlBaseUrl = data.ptl_base_url
    }
    console.log('PTL基础URL:', config.ptlBaseUrl)
  } catch (error) {
    console.error('加载配置失败:', error)
  }
}

// ==================== 生命周期 ====================
onMounted(async () => {
  await loadConfig()
  loadStyles()
  connectWebSocket()
})

onUnmounted(() => {
  if (ws) ws.close()
  if (reconnectTimer) clearTimeout(reconnectTimer)
  if (macStyleEl.value) {
    document.head.removeChild(macStyleEl.value)
    macStyleEl.value = null
  }
})
</script>

<style scoped>
.pageflip-test { padding: 0; }
.tag-preview { text-align: center; }
.preview-header { font-size: 16px; font-weight: bold; margin-bottom: 10px; }
.no-preview, .empty-preview {
  display: flex; flex-direction: column; align-items: center; gap: 10px;
  padding: 40px; color: #999;
}
</style>
