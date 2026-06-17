<template>
  <div class="screen-refresh-page">
    <!-- 顶部区域 -->
    <el-card style="margin-bottom: 20px;">
      <div class="top-bar">
        <div class="template-select">
          <span class="label">模板选择：</span>
          <el-select
            v-model="form.styleid"
            placeholder="选择模板"
            @change="onTemplateChange"
            style="width: 200px;"
          >
            <el-option
              v-for="style in styles"
              :key="style.id"
              :label="style.name"
              :value="style.id"
            />
          </el-select>
          <el-button @click="loadStyles" :loading="loadingStyles">
            <el-icon><Refresh /></el-icon>
            刷新模板
          </el-button>
        </div>
      </div>
    </el-card>

    <el-row :gutter="20">
      <!-- 左侧：标签预览 -->
      <el-col :span="6">
        <el-card title="标签预览">
          <div v-if="selectedStyle" class="tag-preview">
            <div class="preview-header">{{ selectedStyle.name }}</div>
            <div class="preview-image-container">
              <img
                v-if="selectedStyle.previewImgName"
                :src="getPreviewUrl(selectedStyle.previewImgName)"
                :alt="selectedStyle.name"
                class="preview-image"
                :style="{ maxWidth: '100%', maxHeight: '300px', objectFit: 'contain' }"
                @error="handlePreviewError"
              />
              <div v-else class="no-preview">
                <el-icon size="48"><PicIcon /></el-icon>
                <span>暂无预览图</span>
              </div>
            </div>
          </div>
          <div v-else class="empty-preview">
            <el-icon size="64"><PicIcon /></el-icon>
            <span>请选择模板</span>
          </div>
        </el-card>
      </el-col>

      <!-- 右侧：配置区域 -->
      <el-col :span="18">
        <el-card title="配置参数">
          <!-- 功能按钮 -->
          <div class="action-buttons">
            <el-button type="primary" @click="addSelectedTags">
              <el-icon><Plus /></el-icon>
              添加标签
            </el-button>
            <el-button type="warning" @click="removeSelectedTags">
              <el-icon><Minus /></el-icon>
              移除标签
            </el-button>
            <el-button @click="clearTags">
              <el-icon><Delete /></el-icon>
              清空列表
            </el-button>
            <el-button type="success" @click="refreshTagsData">
              <el-icon><Refresh /></el-icon>
              刷新标签数据
            </el-button>
            <el-button @click="exportTags">
              <el-icon><Download /></el-icon>
              导出
            </el-button>
            <el-button @click="importTags">
              <el-icon><Upload /></el-icon>
              导入
            </el-button>
          </div>

          <!-- 亮灯配置 -->
          <el-divider>亮灯配置</el-divider>
          <el-form :inline="true" class="light-config">
            <el-form-item label="亮灯颜色">
              <el-select v-model="form.ledrgb" style="width: 120px;">
                <el-option label="红色" value="ff0000" />
                <el-option label="绿色" value="ff00" />
                <el-option label="蓝色" value="ff" />
                <el-option label="黄色" value="ffff00" />
                <el-option label="白色" value="ffffff" />
                <el-option label="紫色" value="ff00ff" />
                <el-option label="浅蓝" value="ffff" />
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
            <el-form-item>
              <el-button type="primary" @click="fillLightParams">
                填入亮灯参数
              </el-button>
            </el-form-item>
            <el-form-item>
              <el-button @click="clearLightParams">
                重置灯设置
              </el-button>
            </el-form-item>
          </el-form>

          <!-- 发送模式 -->
          <el-divider>发送模式</el-divider>
          <div class="send-mode-select">
            <el-radio-group v-model="sendMode" size="default">
              <el-radio-button value="single">单个模式</el-radio-button>
              <el-radio-button value="batch">批量模式</el-radio-button>
              <el-radio-button value="sequential">排队模式</el-radio-button>
            </el-radio-group>
          </div>

          <!-- 操作按钮 -->
          <div class="action-row">
            <el-button type="primary" size="large" @click="executeRefresh" :loading="loading">
              <el-icon><VideoPlay /></el-icon>
              执行刷屏
            </el-button>
            <el-button type="success" size="large" @click="executeLight" :loading="loadingLight">
              <el-icon><CircleCheck /></el-icon>
              执行点灯
            </el-button>
          </div>

          <!-- 更新结果统计 -->
          <div class="update-stats" style="margin-top: 15px;">
            <el-divider>更新统计</el-divider>
            <el-row :gutter="10">
              <el-col :span="4">
                <el-statistic title="总数" :value="updateStats.total" />
              </el-col>
              <el-col :span="5">
                <el-statistic title="已发送" :value="updateStats.sent" />
              </el-col>
              <el-col :span="5">
                <el-statistic title="成功" :value="updateStats.success">
                  <template #suffix>
                    <el-icon style="color: #67C23A;"><CircleCheck /></el-icon>
                  </template>
                </el-statistic>
              </el-col>
              <el-col :span="5">
                <el-statistic title="失败" :value="updateStats.failed">
                  <template #suffix>
                    <el-icon style="color: #F56C6C;"><CircleClose /></el-icon>
                  </template>
                </el-statistic>
              </el-col>
              <el-col :span="5">
                <el-statistic title="等待回调" :value="updateStats.pending" />
              </el-col>
            </el-row>
            <div style="text-align: right; margin-top: 8px;">
              <el-button type="primary" link size="small" @click="$router.push('/tasks')">
                查看任务历史
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 底部：标签列表表格 -->
    <el-card style="margin-top: 20px;">
      <!-- 筛选栏 -->
      <div class="filter-bar">
        <el-form :inline="true">
          <el-form-item label="基站ID">
            <el-input v-model="filter.routerId" placeholder="输入基站ID" style="width: 120px;" />
          </el-form-item>
          <el-form-item label="标签地址">
            <el-input v-model="filter.mac" placeholder="输入MAC地址" style="width: 150px;" />
          </el-form-item>
          <el-form-item label="标签状态">
            <el-select v-model="filter.state" placeholder="全部" style="width: 100px;">
              <el-option label="全部" value="" />
              <el-option label="在线" :value="true" />
              <el-option label="离线" :value="false" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button @click="filterTags">查询</el-button>
            <el-button @click="resetFilter">重置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 表格 -->
      <el-table
        ref="tableRef"
        :data="pagedTags"
        row-key="mac"
        :default-sort="{prop: 'mac', order: 'ascending'}"
        style="width: 100%; margin-top: 10px;"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" :reserve-selection="true" />
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="mac" label="标签地址" width="150" />
        <el-table-column prop="state" label="标签状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.state ? 'success' : 'danger'">
              {{ scope.row.state ? '在线' : '离线' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="showStyle" label="模板名称" width="150" />
        
        <!-- 动态模板字段列 -->
        <el-table-column
          v-for="(value, key) in currentFields"
          :key="key"
          :label="key"
        >
          <template #default="scope">
            <el-input
              v-model="scope.row.customFields[key]"
              size="small"
              :placeholder="key"
            />
          </template>
        </el-table-column>
        
        <el-table-column prop="routerId" label="router" width="100" />
        <el-table-column prop="rssi" label="rssi" width="100" />
        <el-table-column label="二维码">
          <template #default="scope">
            <el-input
              v-model="scope.row.qrcode"
              size="small"
              placeholder="二维码"
            />
          </template>
        </el-table-column>
        <el-table-column label="ledstate">
          <template #default="scope">
            <el-input
              v-model="scope.row.ledstate"
              size="small"
              placeholder="0"
              style="width: 80px;"
            />
          </template>
        </el-table-column>
        <el-table-column label="ledrgb">
          <template #default="scope">
            <el-input
              v-model="scope.row.ledrgb"
              size="small"
              placeholder="ff00"
              style="width: 80px;"
            />
          </template>
        </el-table-column>
        <el-table-column label="outtime">
          <template #default="scope">
            <el-input
              v-model="scope.row.outtime"
              size="small"
              placeholder="30"
              style="width: 80px;"
            />
          </template>
        </el-table-column>
        <el-table-column label="更新状态" width="110" fixed="right">
          <template #default="scope">
            <el-tag v-if="scope.row.updateStatus === 'updating'" type="info" size="small">发送中</el-tag>
            <el-tag v-else-if="scope.row.updateStatus === 'sent'" type="warning" size="small">已发送</el-tag>
            <el-tag v-else-if="scope.row.updateStatus === 'success'" type="success" size="small">更新成功</el-tag>
            <el-tag v-else-if="scope.row.updateStatus === 'failed'" type="danger" size="small">更新失败</el-tag>
            <el-tag v-else-if="scope.row.updateStatus === 'timeout'" type="danger" size="small">响应超时</el-tag>
            <span v-else style="color: #999;">---</span>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.currentPage"
        v-model:page-size="pagination.pageSize"
        :total="totalTags"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next"
        style="margin-top: 20px; text-align: center;"
      />
    </el-card>
  </div>

  <!-- 导入对话框 -->
  <el-dialog title="导入标签配置(Excel)" v-model="importDialogVisible" width="500px">
    <el-form>
      <el-form-item label="选择Excel文件">
        <el-upload
          ref="uploadRef"
          :auto-upload="false"
          :limit="1"
          accept=".xlsx,.xls"
          :on-change="handleFileChange"
          :file-list="fileList"
          drag
        >
          <el-icon size="48"><Upload /></el-icon>
          <div>拖拽或点击上传Excel文件</div>
        </el-upload>
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="cancelImport">取消</el-button>
      <el-button type="primary" @click="confirmImport" :disabled="!uploadFile">确认导入</el-button>
    </template>
  </el-dialog>
</template>

<script setup>import { ref, reactive, computed, onMounted, onUnmounted, watch } from 'vue';
import { ElMessage } from 'element-plus';
import { Refresh, Plus, Minus, Delete, Download, Upload, VideoPlay, CircleCheck, CircleClose, Upload as PicIcon } from '@element-plus/icons-vue';
import { syncApi, screenApi, taskApi } from '../api';
import { configApi } from '../api';
import { storage } from '../utils/storage';
import * as XLSX from 'xlsx';
// 模板列表
const styles = ref([]);
const loadingStyles = ref(false);
const loading = ref(false);
const loadingLight = ref(false);
// 当前任务ID
const currentTaskId = ref('');
// 当前任务每个标签的详细结果
const tagResults = ref([]);
// 系统配置
const config = reactive({
 updateScreenPath: '/wms/associate/refreshMovingTags',
 lightTagsLedPath: '/wms/associate/lightMovingTagsLed/v2',
 ptlBaseUrl: 'http://192.168.1.88:9090'
});
// 当前选中的模板
const selectedStyle = ref(null);
// 当前模板字段
const currentFields = reactive({});
// 发送模式: single | batch | sequential
const sendMode = ref('single');
// 排队模式回调等待映射
const callbackWaiters = new Map();
// 表单数据
const form = reactive({
 styleid: null,
 mappingtype: 694,
 ledrgb: 'ff0000',
 ledmode: 0,
 outtime: 30
});
// 导入对话框
const importDialogVisible = ref(false);
const uploadFile = ref(null);
const fileList = ref([]);
const uploadRef = ref(null);
// 标签列表
const allTags = ref([]);
const selectedTags = ref([]);
const multipleSelection = ref([]);
// 筛选条件
const filter = reactive({
 routerId: '',
 mac: '',
 state: ''
});
// 分页
const pagination = reactive({
 currentPage: 1,
 pageSize: 20
});
// 更新统计
const updateStats = reactive({
 total: 0,
 sent: 0,
 success: 0,
 failed: 0,
 pending: 0
});
// WebSocket连接
let ws = null;
const wsConnected = ref(false);
let pendingTimeout = null;
// 批量操作 API 调用进行中标志，防止竞态导致提前完成任务
const isApiCallInProgress = ref(false);

// 连接WebSocket监听回调结果
const connectResultWs = () => {
 if (ws) ws.close();
 ws = new WebSocket('ws://localhost:3000/ws');
 ws.onopen = () => { wsConnected.value = true; };
 ws.onmessage = (event) => {
 try {
 const data = JSON.parse(event.data);
 handleCallbackResult(data);
 } catch (e) {
 console.warn('WebSocket消息解析失败:', e);
 }
 };
 ws.onclose = () => { wsConnected.value = false; };
 ws.onerror = (e) => { console.warn('WebSocket连接错误'); };
};

// 处理回调结果，更新标签状态
const handleCallbackResult = async (data) => {
 if (data.type !== '刷屏结果' && data.type !== '点灯结果') return;

 const mac = data.mac || data.data?.mac;
 if (!mac) return;

 const success = data.success !== undefined ? data.success : 
 (data.data?.success !== undefined ? data.data?.success : 
 (data.data?.result !== undefined ? data.data?.result : false));
 const message = data.message || data.data?.message || '';

 console.log('[回调] 收到回调:', { mac, success, type: data.type });

 // 在allTags中查找所有匹配MAC的标签（支持同MAC多行）
 const tags = allTags.value.filter(t => t.mac === mac);
 if (tags.length === 0) {
 console.warn('[回调] 未找到标签MAC:', mac);
 return;
 }

 // 检查是否有等待中的标签
 const pendingTags = tags.filter(t => t.updateStatus === 'sent' || t.updateStatus === 'updating');
 if (pendingTags.length === 0) {
 console.warn('[回调] 无等待中的标签（忽略）:', { mac, statuses: tags.map(t => t.updateStatus) });
 return;
 }

 // 记录回调收到时间
 const endTime = data.timestamp || new Date().toISOString();

 // 排队模式：只记录结果并通知waiter
 const isSequential = callbackWaiters.has(mac);
 if (isSequential) {
 const idx = tagResults.value.findIndex(r => r.mac === mac);
 if (idx !== -1) {
 tagResults.value[idx].end_time = endTime;
 tagResults.value[idx].result = success ? 'success' : 'failed';
 tagResults.value[idx].message = message;
 }
 const waiter = callbackWaiters.get(mac);
 clearTimeout(waiter.timer);
 callbackWaiters.delete(mac);
 waiter.resolve({ mac, success, timeout: false });
 return;
 }

 // 单个/批量模式：更新统计和状态
 if (!currentTaskId.value) {
 console.warn('[回调] 无活跃任务（忽略）:', { mac, currentTaskId: currentTaskId.value });
 return;
 }

 // 更新所有等待中的标签状态
 let firstUpdate = false;
 pendingTags.forEach(tag => {
 tag.updateStatus = success ? 'success' : 'failed';
 if (!firstUpdate) {
 if (success) {
 updateStats.success++;
 try { taskApi.updateTaskStats(currentTaskId.value, { field: 'success_count', increment: 1 }); } catch (e) {}
 } else {
 updateStats.failed++;
 try { taskApi.updateTaskStats(currentTaskId.value, { field: 'failed_count', increment: 1 }); } catch (e) {}
 }
 firstUpdate = true;
 }
 });

 // 递减pending
 if (updateStats.pending > 0) {
 updateStats.pending = Math.max(0, updateStats.pending - pendingTags.length);
 }

 console.log('[回调] 状态已更新:', { mac, count: pendingTags.length, newStatus: success ? 'success' : 'failed', pending: updateStats.pending });

 // 记录标签结果
 const idx2 = tagResults.value.findIndex(r => r.mac === mac);
 if (idx2 !== -1) {
 tagResults.value[idx2].end_time = endTime;
 tagResults.value[idx2].result = success ? 'success' : 'failed';
 tagResults.value[idx2].message = message;
 }

 // 所有回调已收到（成功+失败 >= 已发送）且API调用已结束，自动完成任务
 if (currentTaskId.value && !isApiCallInProgress.value && (updateStats.success + updateStats.failed) >= updateStats.sent) {
 if (pendingTimeout) clearTimeout(pendingTimeout);
 updateStats.pending = 0;
 const taskId = currentTaskId.value;
 currentTaskId.value = '';
 storage.remove('screenRefresh.currentTaskId');
 try {
 taskApi.completeTask(taskId, updateStats.failed > 0 ? 'partial' : 'completed', tagResults.value).catch(() => {});
 } catch (e) {}
 }
};
// 加载模板（从本地数据库）
const loadStyles = async () => {
 loadingStyles.value = true;
 try {
 const response = await syncApi.getLocalStyles();
 styles.value = response.map(s => ({
 id: s.styleId,
 name: s.name,
 mappingtype: s.mappingtype,
 width: s.width,
 height: s.height,
 previewImgName: s.previewImgName
 }));
 }
 catch (error) {
 ElMessage.error('加载模板失败: ' + error.message);
 }
 finally {
 loadingStyles.value = false;
 }
};
// 加载系统配置
const loadConfig = async () => {
 try {
 const response = await configApi.getConfig();
 const data = response.data || response;
 if (data.update_screen_path) {
 config.updateScreenPath = data.update_screen_path;
 }
 if (data.light_tags_led_path) {
 config.lightTagsLedPath = data.light_tags_led_path;
 }
 if (data.ptl_base_url) {
 config.ptlBaseUrl = data.ptl_base_url;
 }
 console.log('系统配置:', config);
 console.log('当前点灯路径:', config.lightTagsLedPath);
 console.log('当前刷屏路径:', config.updateScreenPath);
 }
 catch (error) {
 console.error('加载配置失败:', error);
 }
};
// 加载标签（从本地数据库）
const loadTags = async () => {
 try {
 const response = await syncApi.getLocalTags();
 // 保存当前选中的MAC地址
 const selectedMacs = selectedTags.value.map(t => t.mac);
 
 allTags.value = response.map(tag => {
 const existingTag = selectedTags.value.find(t => t.mac === tag.mac);
 return {
 ...tag,
 stock: existingTag?.stock || '',
 position: existingTag?.position || '',
 qrcode: existingTag?.qrcode || '',
 ledstate: existingTag?.ledstate || '0',
 ledrgb: existingTag?.ledrgb || form.ledrgb,
 outtime: existingTag?.outtime || form.outtime.toString(),
 customFields: existingTag?.customFields || {}
 };
 });
 
 // 重新选中之前选中的标签
 selectedTags.value = allTags.value.filter(tag => selectedMacs.includes(tag.mac));
 }
 catch (error) {
 ElMessage.error('加载标签失败: ' + error.message);
 }
};
// 模板变更
const onTemplateChange = async (styleId) => {
 try {
 const response = await syncApi.getStyle(styleId);
 if (response) {
 form.mappingtype = response.mappingtype || 694;
 selectedStyle.value = response;
 // 初始化字段
 initFields(response);
 } else {
 // 从本地列表查找
 const style = styles.value.find(s => s.id === styleId);
 if (style) {
 selectedStyle.value = style;
 initFields(style);
 }
 }
 }
 catch (error) {
 console.error('加载模板详情失败:', error);
 const style = styles.value.find(s => s.id === styleId);
 if (style) {
 selectedStyle.value = style;
 initFields(style);
 }
 }
};
// 初始化模板字段
const initFields = (style) => {
 // 清空旧字段
 Object.keys(currentFields).forEach(key => delete currentFields[key]);
 // 解析模板字段
 if (style.styleFields) {
 try {
 const fields = JSON.parse(style.styleFields);
 fields.forEach(field => {
 if (typeof field === 'string') {
 currentFields[field] = '';
 } else if (typeof field === 'object' && field !== null) {
 Object.keys(field).forEach(key => {
 currentFields[key] = field[key] || '';
 });
 }
 });
 } catch (e) {
 console.error('解析模板字段失败:', e);
 }
 }
};
// 获取预览图URL
const getPreviewUrl = (previewImgName) => {
 if (!previewImgName) return '';
 return `${config.ptlBaseUrl}/wms/${previewImgName}`;
};
// 预览图加载失败处理
const handlePreviewError = (e) => {
 e.target.style.display = 'none';
 const el = e.target.parentElement.querySelector('.no-preview');
 if (el) {
 el.style.display = 'flex';
 }
};
// 筛选后的标签
const filteredTags = computed(() => {
 let result = [...allTags.value];
 if (filter.routerId) {
 result = result.filter(tag => tag.routerId === parseInt(filter.routerId));
 }
 if (filter.mac) {
 result = result.filter(tag => tag.mac.includes(filter.mac));
 }
 if (filter.state !== '') {
 const state = filter.state === 'true';
 result = result.filter(tag => tag.state === state);
 }
 return result;
});
// 总标签数
const totalTags = computed(() => filteredTags.value.length);
// 分页后的数据
const pagedTags = computed(() => {
 const start = (pagination.currentPage - 1) * pagination.pageSize;
 const end = start + pagination.pageSize;
 return filteredTags.value.slice(start, end);
});
// 表格引用（用于保持勾选状态）
const tableRef = ref(null);
// 选择变化
const handleSelectionChange = (val) => {
 multipleSelection.value = val;
};
// 添加选中标签
const addSelectedTags = () => {
 multipleSelection.value.forEach(tag => {
 if (!selectedTags.value.find(t => t.mac === tag.mac)) {
 selectedTags.value.push({ ...tag });
 }
 });
 ElMessage.success(`已添加 ${multipleSelection.value.length} 个标签`);
};
// 移除选中标签
const removeSelectedTags = () => {
 multipleSelection.value.forEach(tag => {
 const index = selectedTags.value.findIndex(t => t.mac === tag.mac);
 if (index > -1) {
 selectedTags.value.splice(index, 1);
 }
 });
 ElMessage.success(`已移除 ${multipleSelection.value.length} 个标签`);
};
// 清空列表
const clearTags = () => {
 selectedTags.value = [];
 ElMessage.success('已清空标签列表');
};
// 刷新标签数据
const refreshTagsData = () => {
 loadTags();
};
// 导出标签为Excel（匹配前端表格格式）
const exportTags = () => {
 if (multipleSelection.value.length === 0) {
 ElMessage.warning('请勾选要导出的标签');
 return;
 }
 
 // 构建Excel数据，列与表格一一对应
 const fieldKeys = Object.keys(currentFields);
 const headers = ['mac', 'state', 'showStyle', ...fieldKeys, 'routerId', 'rssi', 'qrcode', 'ledstate', 'ledrgb', 'outtime'];
 const rows = multipleSelection.value.map(tag => {
 const row = {};
 row.mac = tag.mac || '';
 row.state = tag.state ? '在线' : '离线';
 row.showStyle = tag.showStyle || '';
 fieldKeys.forEach(key => {
 row[key] = tag.customFields?.[key] || '';
 });
 row.routerId = tag.routerId || '';
 row.rssi = tag.rssi || '';
 row.qrcode = tag.qrcode || '';
 row.ledstate = tag.ledstate || '0';
 row.ledrgb = tag.ledrgb || form.ledrgb;
 row.outtime = tag.outtime || form.outtime.toString();
 return row;
 });
 
 // 生成Excel
 const worksheet = XLSX.utils.json_to_sheet(rows, { header: headers });
 const colWidths = headers.map(h => ({ wch: Math.max(h.length * 2, 10) }));
 worksheet['!cols'] = colWidths;
 
 const wb = XLSX.utils.book_new();
 XLSX.utils.book_append_sheet(wb, worksheet, '标签数据');
 
 XLSX.writeFile(wb, `ptl_tags_${Date.now()}.xlsx`);
 ElMessage.success(`成功导出 ${multipleSelection.value.length} 个标签到Excel`);
};
// 打开导入对话框
const importTags = () => {
 uploadFile.value = null;
 fileList.value = [];
 importDialogVisible.value = true;
};
// 文件选择变化
const handleFileChange = (file) => {
 uploadFile.value = file.raw;
};
// 确认导入Excel
const confirmImport = () => {
 if (!uploadFile.value) {
 ElMessage.warning('请选择Excel文件');
 return;
 }
 try {
 const reader = new FileReader();
 reader.onload = (e) => {
 try {
 const data = new Uint8Array(e.target.result);
 const wb = XLSX.read(data, { type: 'array' });
 
 // 读取配置sheet
 const configSheet = wb.Sheets['配置'];
 if (configSheet) {
 const configData = XLSX.utils.sheet_to_json(configSheet);
 configData.forEach(row => {
 if (row.key === 'styleid') form.styleid = row.value;
 if (row.key === 'mappingtype') form.mappingtype = row.value;
 if (row.key === 'ledrgb') form.ledrgb = String(row.value);
 if (row.key === 'ledmode') form.ledmode = parseInt(row.value) || 0;
 if (row.key === 'outtime') form.outtime = parseInt(row.value) || 30;
 });
 }
 
 // 读取标签数据sheet
 const dataSheet = wb.Sheets['标签数据'];
 if (!dataSheet) {
 ElMessage.error('Excel中没有找到"标签数据"sheet');
 return;
 }
 
 const sheetData = XLSX.utils.sheet_to_json(dataSheet, { defval: '' });
 if (sheetData.length === 0) {
 ElMessage.warning('Excel中没有标签数据');
 return;
 }
 
 const fieldKeys = Object.keys(currentFields);
 const importedTags = sheetData.map(row => {
 const existingTag = allTags.value.find(t => t.mac === row.mac);
 const tag = existingTag ? { ...existingTag } : { mac: row.mac };
 tag.ledrgb = row.ledrgb || form.ledrgb;
 tag.ledstate = String(row.ledstate || '0');
 tag.outtime = String(row.outtime || form.outtime);
 tag.customFields = {};
 fieldKeys.forEach(key => {
 tag.customFields[key] = row[key] || '';
 });
 return tag;
 });
 
 // 更新已存在的标签并添加到选中列表
 tableRef.value?.clearSelection();
 selectedTags.value = [];
 importedTags.forEach(tag => {
 // 更新allTags中的标签
 const idx = allTags.value.findIndex(t => t.mac === tag.mac);
 if (idx >= 0) {
 allTags.value[idx] = { ...allTags.value[idx], ...tag };
 } else {
 allTags.value.push(tag);
 }
 // 添加到选中列表
 if (!selectedTags.value.find(t => t.mac === tag.mac)) {
 selectedTags.value.push(tag);
 }
 });
 
 ElMessage.success(`成功导入 ${importedTags.length} 个标签`);
 importDialogVisible.value = false;
 uploadFile.value = null;
 fileList.value = [];
 } catch (err) {
 ElMessage.error('解析Excel文件失败：' + err.message);
 }
 };
 reader.readAsArrayBuffer(uploadFile.value);
 } catch (e) {
 ElMessage.error('导入失败：文件读取错误');
 }
};
// 关闭导入对话框
const cancelImport = () => {
 importDialogVisible.value = false;
 uploadFile.value = null;
 fileList.value = [];
};
// 填入亮灯参数
const fillLightParams = () => {
 selectedTags.value.forEach(tag => {
 tag.ledrgb = form.ledrgb;
 tag.ledstate = form.ledmode.toString();
 tag.outtime = form.outtime.toString();
 });
 ElMessage.success('亮灯参数已填入');
};
// 重置灯设置
const clearLightParams = () => {
 selectedTags.value.forEach(tag => {
 tag.ledrgb = '0';
 tag.ledstate = '0';
 tag.outtime = '30';
 });
 ElMessage.success('灯设置已重置');
};
// 监听表单亮灯参数变化，自动同步到所有标签
watch([() => form.ledrgb, () => form.ledmode, () => form.outtime], ([ledrgb, ledmode, outtime]) => {
 selectedTags.value.forEach(tag => {
 tag.ledrgb = ledrgb;
 tag.ledstate = ledmode.toString();
 tag.outtime = outtime.toString();
 });
 allTags.value.forEach(tag => {
 tag.ledrgb = ledrgb;
 tag.ledstate = ledmode.toString();
 tag.outtime = outtime.toString();
 });
});
// 筛选标签
const filterTags = () => {
 pagination.currentPage = 1;
};
// 重置筛选
const resetFilter = () => {
 filter.routerId = '';
 filter.mac = '';
 filter.state = '';
 pagination.currentPage = 1;
};
// ==================== 响应格式兼容工具 ====================

// 判断 API 响应是否成功，兼容多种 PTL 响应格式
const isApiSuccess = (response) => {
 if (!response) return false;
 if (response.resultCode === 10) return true;
 // 兼容 datalist 包裹格式: {datalist: [{resultCode: 10}]}
 if (Array.isArray(response.datalist) && response.datalist.length > 0) {
 return response.datalist.every(item => item.resultCode === 10);
 }
 // 兼容数组响应格式: [{resultCode: 10}]
 if (Array.isArray(response) && response.length > 0) {
 return response.every(item => item.resultCode === 10);
 }
 return false;
};

// 获取 API 错误消息
const getApiErrorMsg = (response) => {
 if (!response) return '未知错误';
 return response.resultMsg || response.resultMessage || 
 (Array.isArray(response) && response[0]?.resultMsg) || '未知错误';
};

// 刷屏: 单个模式
const executeSingleRefresh = async () => {
 if (multipleSelection.value.length === 0) {
 ElMessage.warning('请勾选要刷屏的标签');
 return;
 }
 if (!form.styleid) {
 ElMessage.warning('请选择模板');
 return;
 }
 loading.value = true;
 isApiCallInProgress.value = true;
 // 重置统计
 updateStats.total = multipleSelection.value.length;
 updateStats.sent = 0;
 updateStats.success = 0;
 updateStats.failed = 0;
 updateStats.pending = 0;
 // 标记所有选中标签为更新中
 multipleSelection.value.forEach(tag => {
 tag.updateStatus = 'updating';
 const allTag = allTags.value.find(t => t.mac === tag.mac);
 if (allTag) allTag.updateStatus = 'updating';
 });
 
 let sentCount = 0;
 const failedTags = [];
 const cmdtoken = Date.now().toString();
 currentTaskId.value = cmdtoken;
 storage.set('screenRefresh.currentTaskId', cmdtoken);
 // 初始化标签结果数组
 tagResults.value = multipleSelection.value.map(t => ({
 mac: t.mac,
 start_time: new Date().toISOString(),
 end_time: null,
 result: 'pending',
 message: ''
 }));
 
 // 清除之前的超时定时器
 if (pendingTimeout) clearTimeout(pendingTimeout);
 
 // 创建任务
 try {
 const templateName = styles.value.find(s => s.id === form.styleid || s.styleId === form.styleid);
 await taskApi.createTask({
 task_id: cmdtoken,
 type: 'refresh',
 description: '刷屏',
 cmdtoken: cmdtoken,
 style_id: form.styleid,
 style_name: templateName?.name || '',
 total_count: multipleSelection.value.length,
 tags: multipleSelection.value.map(t => t.mac)
 });
 } catch (e) {
 console.warn('创建任务失败:', e);
 }
 
 try {
 for (const tag of multipleSelection.value) {
 try {
 const data = {
 mac: tag.mac,
 mappingtype: form.mappingtype,
 styleid: form.styleid,
 ledrgb: tag.ledrgb || form.ledrgb,
 ledstate: tag.ledstate || '0',
 outtime: tag.outtime || form.outtime.toString(),
 cmdtoken: cmdtoken,
 ...tag.customFields
 };
 const response = await screenApi.updateScreen(data, config.updateScreenPath);
 if (isApiSuccess(response)) {
 sentCount++;
 tag.updateStatus = 'sent';
 const allTag = allTags.value.find(t => t.mac === tag.mac);
 if (allTag) allTag.updateStatus = 'sent';
 updateStats.sent++;
 updateStats.pending++;
 // 更新任务sent_count
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'sent_count', increment: 1 }); } catch (e) {}
 } else {
 tag.updateStatus = 'failed';
 const allTag2 = allTags.value.find(t => t.mac === tag.mac);
 if (allTag2) allTag2.updateStatus = 'failed';
 updateStats.failed++;
 failedTags.push({ mac: tag.mac, msg: getApiErrorMsg(response) });
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'failed_count', increment: 1 }); } catch (e) {}
 }
 }
 catch (error) {
 tag.updateStatus = 'failed';
 const allTag3 = allTags.value.find(t => t.mac === tag.mac);
 if (allTag3) allTag3.updateStatus = 'failed';
 updateStats.failed++;
 failedTags.push({ mac: tag.mac, msg: error.message || '请求失败' });
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'failed_count', increment: 1 }); } catch (e) {}
 }
 }

 // 设置超时：10分钟后未收到回调的标记为超时
 pendingTimeout = setTimeout(async () => {
 let timeoutCount = 0;
 const now = new Date().toISOString();
 allTags.value.forEach(tag => {
 if (tag.updateStatus === 'sent') {
 tag.updateStatus = 'timeout';
 updateStats.failed++;
 updateStats.pending = Math.max(0, updateStats.pending - 1);
 timeoutCount++;
 // 记录超时结果
 const idx = tagResults.value.findIndex(r => r.mac === tag.mac);
 if (idx !== -1) {
 tagResults.value[idx].end_time = now;
 tagResults.value[idx].result = 'timeout';
 }
 }
 });
 if (timeoutCount > 0) {
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'timeout_count', increment: timeoutCount }); } catch (e) {}
 }
 // 完成任务
 storage.remove('screenRefresh.currentTaskId');
 try { await taskApi.completeTask(cmdtoken, updateStats.failed > 0 ? 'partial' : 'completed', tagResults.value); } catch (e) {}
 }, 600000);
 
 if (failedTags.length === 0) {
 ElMessage.success(`刷屏已发送 ${sentCount} 个标签，等待回调确认...`);
 } else {
 ElMessage.warning(`已发送 ${sentCount}，发送失败 ${failedTags.length} 个，等待回调确认...`);
 }
 }
 catch (error) {
 ElMessage.error('刷屏失败: ' + error.message);
 }
 finally {
 isApiCallInProgress.value = false;
 loading.value = false;
 }
};
// 点灯: 单个模式
const executeSingleLight = async () => {
 if (multipleSelection.value.length === 0) {
 ElMessage.warning('请勾选要点灯的标签');
 return;
 }
 loadingLight.value = true;
 isApiCallInProgress.value = true;
 // 重置统计
 updateStats.total = multipleSelection.value.length;
 updateStats.sent = 0;
 updateStats.success = 0;
 updateStats.failed = 0;
 updateStats.pending = 0;
 // 标记所有选中标签为发送中
 multipleSelection.value.forEach(tag => { tag.updateStatus = 'updating'; });
 
 let sentCount = 0;
 const failedTags = [];
 const cmdtoken = Date.now().toString();
 currentTaskId.value = cmdtoken;
 storage.set('screenRefresh.currentTaskId', cmdtoken);
 // 初始化标签结果数组
 tagResults.value = multipleSelection.value.map(t => ({
 mac: t.mac,
 start_time: new Date().toISOString(),
 end_time: null,
 result: 'pending',
 message: ''
 }));
 
 // 清除之前的超时定时器
 if (pendingTimeout) clearTimeout(pendingTimeout);

 // 创建任务
 try {
 await taskApi.createTask({
 task_id: cmdtoken,
 type: 'light',
 description: '点灯',
 cmdtoken: cmdtoken,
 style_id: null,
 style_name: '',
 total_count: multipleSelection.value.length,
 tags: multipleSelection.value.map(t => t.mac)
 });
 } catch (e) {
 console.warn('创建任务失败:', e);
 }
 
 try {
 for (const tag of multipleSelection.value) {
 try {
 const data = {
 mac: tag.mac,
 ledrgb: tag.ledrgb || form.ledrgb,
 ledmode: form.ledmode,
 timeout: parseInt(tag.outtime || form.outtime),
 lednum: '255',
 cmdtoken: cmdtoken
 };
 const response = await screenApi.lightTagLed(data, config.lightTagsLedPath);
 console.log('点灯响应:', JSON.stringify(response));
 if (isApiSuccess(response)) {
 sentCount++;
 tag.updateStatus = 'sent';
 updateStats.sent++;
 updateStats.pending++;
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'sent_count', increment: 1 }); } catch (e) {}
 } else {
 tag.updateStatus = 'failed';
 updateStats.failed++;
 failedTags.push({ mac: tag.mac, msg: getApiErrorMsg(response) });
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'failed_count', increment: 1 }); } catch (e) {}
 }
 }
 catch (error) {
 tag.updateStatus = 'failed';
 updateStats.failed++;
 failedTags.push({ mac: tag.mac, msg: error.message || '请求失败' });
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'failed_count', increment: 1 }); } catch (e) {}
 }
 }
 
 // 设置超时：10分钟后未收到回调的标记为超时
 pendingTimeout = setTimeout(async () => {
 let timeoutCount = 0;
 const now = new Date().toISOString();
 allTags.value.forEach(tag => {
 if (tag.updateStatus === 'sent') {
 tag.updateStatus = 'timeout';
 updateStats.failed++;
 updateStats.pending = Math.max(0, updateStats.pending - 1);
 timeoutCount++;
 // 记录超时结果
 const idx = tagResults.value.findIndex(r => r.mac === tag.mac);
 if (idx !== -1) {
 tagResults.value[idx].end_time = now;
 tagResults.value[idx].result = 'timeout';
 }
 }
 });
 if (timeoutCount > 0) {
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'timeout_count', increment: timeoutCount }); } catch (e) {}
 }
 storage.remove('screenRefresh.currentTaskId');
 try { await taskApi.completeTask(cmdtoken, updateStats.failed > 0 ? 'partial' : 'completed', tagResults.value); } catch (e) {}
 }, 600000);

 if (failedTags.length === 0) {
 ElMessage.success(`点灯已发送 ${sentCount} 个标签，等待回调确认...`);
 } else {
 ElMessage.warning(`已发送 ${sentCount}，发送失败 ${failedTags.length} 个，等待回调确认...`);
 }
 }
 catch (error) {
 ElMessage.error('点灯失败: ' + error.message);
 }
 finally {
 isApiCallInProgress.value = false;
 loadingLight.value = false;
 }
};
// ==================== 排队模式工具函数 ====================

// 等待指定MAC的回调结果
const waitForCallback = (mac, timeoutSec = 30) => {
 return new Promise((resolve) => {
 const timer = setTimeout(() => {
 if (callbackWaiters.has(mac)) {
 callbackWaiters.delete(mac);
 resolve({ mac, success: false, timeout: true });
 }
 }, timeoutSec * 1000);
 callbackWaiters.set(mac, { resolve, timer });
 });
};

// ==================== 刷屏: 批量模式 ====================

const executeBatchRefresh = async () => {
 if (multipleSelection.value.length === 0) {
 ElMessage.warning('请勾选要刷屏的标签');
 return;
 }
 if (!form.styleid) {
 ElMessage.warning('请选择模板');
 return;
 }
 loading.value = true;
 updateStats.total = multipleSelection.value.length;
 updateStats.sent = 0;
 updateStats.success = 0;
 updateStats.failed = 0;
 updateStats.pending = -1;
 multipleSelection.value.forEach(tag => { tag.updateStatus = 'updating'; });

 const cmdtoken = Date.now().toString();
 currentTaskId.value = cmdtoken;
 storage.set('screenRefresh.currentTaskId', cmdtoken);
 tagResults.value = multipleSelection.value.map(t => ({
 mac: t.mac,
 start_time: new Date().toISOString(),
 end_time: null,
 result: 'pending',
 message: ''
 }));

 if (pendingTimeout) clearTimeout(pendingTimeout);

 const templateName = styles.value.find(s => s.id === form.styleid || s.styleId === form.styleid);
 try { await taskApi.createTask({
 task_id: cmdtoken, type: 'refresh', description: '刷屏(批量)',
 cmdtoken: cmdtoken, style_id: form.styleid, style_name: templateName?.name || '',
 total_count: multipleSelection.value.length,
 tags: multipleSelection.value.map(t => t.mac)
 }); } catch (e) { console.warn('创建任务失败:', e); }

 try {
 isApiCallInProgress.value = true;
 const tagsData = multipleSelection.value.map(tag => ({
 mac: tag.mac,
 mappingtype: form.mappingtype,
 styleid: form.styleid,
 ledrgb: tag.ledrgb || form.ledrgb,
 ledstate: tag.ledstate || '0',
 outtime: tag.outtime || form.outtime.toString(),
 cmdtoken: cmdtoken,
 ...tag.customFields
 }));
 const response = await screenApi.updateScreen(tagsData, config.updateScreenPath);
 if (isApiSuccess(response)) {
 multipleSelection.value.forEach(tag => {
 if (tag.updateStatus === 'updating') tag.updateStatus = 'sent';
 });
 updateStats.sent = tagsData.length;
 updateStats.pending = tagsData.length - updateStats.success - updateStats.failed;
 await taskApi.updateTaskStats(cmdtoken, { field: 'sent_count', increment: tagsData.length });
 ElMessage.success(`批量刷屏已发送 ${tagsData.length} 个标签，等待回调确认...`);
 } else {
 multipleSelection.value.forEach(tag => { tag.updateStatus = 'failed'; });
 updateStats.failed = tagsData.length;
 await taskApi.updateTaskStats(cmdtoken, { field: 'failed_count', increment: tagsData.length });
 ElMessage.error('批量刷屏请求失败');
 }
 } catch (error) {
 // 不标记为失败：PTL可能已收到请求并在处理，后续回调会更新真实状态
 ElMessage.warning('批量刷屏请求超时，等待回调确认...');
 } finally {
 isApiCallInProgress.value = false;
 loading.value = false;
 }

 pendingTimeout = setTimeout(async () => {
 let timeoutCount = 0;
 const now = new Date().toISOString();
 allTags.value.forEach(tag => {
 if (tag.updateStatus === 'sent') {
 tag.updateStatus = 'timeout';
 updateStats.failed++;
 updateStats.pending = Math.max(0, updateStats.pending - 1);
 timeoutCount++;
 const idx = tagResults.value.findIndex(r => r.mac === tag.mac);
 if (idx !== -1) { tagResults.value[idx].end_time = now; tagResults.value[idx].result = 'timeout'; }
 }
 });
 if (timeoutCount > 0) {
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'timeout_count', increment: timeoutCount }); } catch (e) {}
 }
 storage.remove('screenRefresh.currentTaskId');
 try { await taskApi.completeTask(cmdtoken, updateStats.failed > 0 ? 'partial' : 'completed', tagResults.value); } catch (e) {}
 }, 600000);

 // API调用完成后再检查一次：所有回调可能已在调用期间到达
 if (updateStats.pending === 0 && currentTaskId.value) {
 if (pendingTimeout) clearTimeout(pendingTimeout);
 const taskId = currentTaskId.value;
 currentTaskId.value = '';
 storage.remove('screenRefresh.currentTaskId');
 try { taskApi.completeTask(taskId, updateStats.failed > 0 ? 'partial' : 'completed', tagResults.value).catch(() => {}); } catch (e) {}
 }

};

// ==================== 刷屏: 排队模式 ====================

const executeSequentialRefresh = async () => {
 if (multipleSelection.value.length === 0) {
 ElMessage.warning('请勾选要刷屏的标签');
 return;
 }
 if (!form.styleid) {
 ElMessage.warning('请选择模板');
 return;
 }
 loading.value = true;
 updateStats.total = multipleSelection.value.length;
 updateStats.sent = 0;
 updateStats.success = 0;
 updateStats.failed = 0;
 updateStats.pending = 0;
 multipleSelection.value.forEach(tag => { tag.updateStatus = 'updating'; });

 const cmdtoken = Date.now().toString();
 currentTaskId.value = cmdtoken;
 storage.set('screenRefresh.currentTaskId', cmdtoken);
 tagResults.value = multipleSelection.value.map(t => ({
 mac: t.mac,
 start_time: new Date().toISOString(),
 end_time: null,
 result: 'pending',
 message: ''
 }));

 if (pendingTimeout) clearTimeout(pendingTimeout);

 const templateName = styles.value.find(s => s.id === form.styleid || s.styleId === form.styleid);
 try { await taskApi.createTask({
 task_id: cmdtoken, type: 'refresh', description: '刷屏(排队)',
 cmdtoken: cmdtoken, style_id: form.styleid,
 style_name: templateName?.name || '',
 total_count: multipleSelection.value.length,
 tags: multipleSelection.value.map(t => t.mac)
 }); } catch (e) { console.warn('创建任务失败:', e); }

 const tags = multipleSelection.value;
 for (let i = 0; i < tags.length; i++) {
 const tag = tags[i];
 tag.updateStatus = 'updating';

 try {
 const data = {
 mac: tag.mac,
 mappingtype: form.mappingtype,
 styleid: form.styleid,
 ledrgb: tag.ledrgb || form.ledrgb,
 ledstate: tag.ledstate || '0',
 outtime: tag.outtime || form.outtime.toString(),
 cmdtoken: cmdtoken,
 ...tag.customFields
 };

 const response = await screenApi.updateScreen(data, config.updateScreenPath);

 if (isApiSuccess(response)) {
 tag.updateStatus = 'sent';
 updateStats.sent++;
 updateStats.pending++;
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'sent_count', increment: 1 }); } catch (e) {}

 // 等待回调
 const result = await waitForCallback(tag.mac, 30);
 if (result.success) {
 tag.updateStatus = 'success';
 updateStats.success++;
 updateStats.pending--;
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'success_count', increment: 1 }); } catch (e) {}
 } else if (result.timeout) {
 tag.updateStatus = 'timeout';
 updateStats.failed++;
 updateStats.pending--;
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'timeout_count', increment: 1 }); } catch (e) {}
 } else {
 tag.updateStatus = 'failed';
 updateStats.failed++;
 updateStats.pending--;
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'failed_count', increment: 1 }); } catch (e) {}
 }
 } else {
 tag.updateStatus = 'failed';
 updateStats.failed++;
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'failed_count', increment: 1 }); } catch (e) {}
 }
 } catch (error) {
 tag.updateStatus = 'failed';
 updateStats.failed++;
 }
 }

 storage.remove('screenRefresh.currentTaskId');
 const taskId = currentTaskId.value;
 currentTaskId.value = '';
 try { await taskApi.completeTask(taskId, updateStats.failed > 0 ? 'partial' : 'completed', tagResults.value); } catch (e) {}

 loading.value = false;
 ElMessage.success('排队刷屏全部完成');
};

// ==================== 点灯: 批量模式 ====================

const executeBatchLight = async () => {
 if (multipleSelection.value.length === 0) {
 ElMessage.warning('请勾选要点灯的标签');
 return;
 }
 loadingLight.value = true;
 updateStats.total = multipleSelection.value.length;
 updateStats.sent = 0;
 updateStats.success = 0;
 updateStats.failed = 0;
 updateStats.pending = -1;
 multipleSelection.value.forEach(tag => { tag.updateStatus = 'updating'; });

 const cmdtoken = Date.now().toString();
 currentTaskId.value = cmdtoken;
 storage.set('screenRefresh.currentTaskId', cmdtoken);
 tagResults.value = multipleSelection.value.map(t => ({
 mac: t.mac,
 start_time: new Date().toISOString(),
 end_time: null,
 result: 'pending',
 message: ''
 }));

 if (pendingTimeout) clearTimeout(pendingTimeout);

 try { await taskApi.createTask({
 task_id: cmdtoken, type: 'light', description: '点灯(批量)',
 cmdtoken: cmdtoken, style_id: null, style_name: '',
 total_count: multipleSelection.value.length,
 tags: multipleSelection.value.map(t => t.mac)
 }); } catch (e) { console.warn('创建任务失败:', e); }

 try {
 isApiCallInProgress.value = true;
 const tagsData = multipleSelection.value.map(tag => ({
 mac: tag.mac,
 ledrgb: tag.ledrgb || form.ledrgb,
 ledmode: form.ledmode,
 timeout: parseInt(tag.outtime || form.outtime),
 lednum: '255',
 cmdtoken: cmdtoken
 }));

 const response = await screenApi.lightTagLed(tagsData, config.lightTagsLedPath);

 if (isApiSuccess(response)) {
 multipleSelection.value.forEach(tag => {
 if (tag.updateStatus === 'updating') tag.updateStatus = 'sent';
 });
 updateStats.sent = tagsData.length;
 updateStats.pending = tagsData.length - updateStats.success - updateStats.failed;
 await taskApi.updateTaskStats(cmdtoken, { field: 'sent_count', increment: tagsData.length });
 ElMessage.success(`批量点灯已发送 ${tagsData.length} 个标签，等待回调确认...`);
 } else {
 multipleSelection.value.forEach(tag => {
 if (tag.updateStatus === 'updating') tag.updateStatus = 'failed';
 });
 updateStats.failed = tagsData.length;
 await taskApi.updateTaskStats(cmdtoken, { field: 'failed_count', increment: tagsData.length });
 ElMessage.error('批量点灯请求失败');
 }
 } catch (error) {
 // 不标记为失败：PTL可能已收到请求并在处理，后续回调会更新真实状态
 ElMessage.warning('批量点灯请求超时，等待回调确认...');
 } finally {
 isApiCallInProgress.value = false;
 loadingLight.value = false;
 }

 pendingTimeout = setTimeout(async () => {
 let timeoutCount = 0;
 const now = new Date().toISOString();
 allTags.value.forEach(tag => {
 if (tag.updateStatus === 'sent') {
 tag.updateStatus = 'timeout';
 updateStats.failed++;
 updateStats.pending = Math.max(0, updateStats.pending - 1);
 timeoutCount++;
 const idx = tagResults.value.findIndex(r => r.mac === tag.mac);
 if (idx !== -1) { tagResults.value[idx].end_time = now; tagResults.value[idx].result = 'timeout'; }
 }
 });
 if (timeoutCount > 0) {
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'timeout_count', increment: timeoutCount }); } catch (e) {}
 }
 storage.remove('screenRefresh.currentTaskId');
 try { await taskApi.completeTask(cmdtoken, updateStats.failed > 0 ? 'partial' : 'completed', tagResults.value); } catch (e) {}
 }, 600000);

 // API调用完成后再检查一次：所有回调可能已在调用期间到达
 if (updateStats.pending === 0 && currentTaskId.value) {
 if (pendingTimeout) clearTimeout(pendingTimeout);
 const taskId = currentTaskId.value;
 currentTaskId.value = '';
 storage.remove('screenRefresh.currentTaskId');
 try { taskApi.completeTask(taskId, updateStats.failed > 0 ? 'partial' : 'completed', tagResults.value).catch(() => {}); } catch (e) {}
 }

};

// ==================== 点灯: 排队模式 ====================

const executeSequentialLight = async () => {
 if (multipleSelection.value.length === 0) {
 ElMessage.warning('请勾选要点灯的标签');
 return;
 }
 loadingLight.value = true;
 updateStats.total = multipleSelection.value.length;
 updateStats.sent = 0;
 updateStats.success = 0;
 updateStats.failed = 0;
 updateStats.pending = 0;
 multipleSelection.value.forEach(tag => { tag.updateStatus = 'updating'; });

 const cmdtoken = Date.now().toString();
 currentTaskId.value = cmdtoken;
 storage.set('screenRefresh.currentTaskId', cmdtoken);
 tagResults.value = multipleSelection.value.map(t => ({
 mac: t.mac,
 start_time: new Date().toISOString(),
 end_time: null,
 result: 'pending',
 message: ''
 }));

 if (pendingTimeout) clearTimeout(pendingTimeout);

 try { await taskApi.createTask({
 task_id: cmdtoken, type: 'light', description: '点灯(排队)',
 cmdtoken: cmdtoken, style_id: null, style_name: '',
 total_count: multipleSelection.value.length,
 tags: multipleSelection.value.map(t => t.mac)
 }); } catch (e) { console.warn('创建任务失败:', e); }

 const tags = multipleSelection.value;
 for (let i = 0; i < tags.length; i++) {
 const tag = tags[i];
 tag.updateStatus = 'updating';

 try {
 const data = {
 mac: tag.mac,
 ledrgb: tag.ledrgb || form.ledrgb,
 ledmode: form.ledmode,
 timeout: parseInt(tag.outtime || form.outtime),
 lednum: '255',
 cmdtoken: cmdtoken
 };

 const response = await screenApi.lightTagLed(data, config.lightTagsLedPath);

 if (isApiSuccess(response)) {
 tag.updateStatus = 'sent';
 updateStats.sent++;
 updateStats.pending++;
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'sent_count', increment: 1 }); } catch (e) {}

 const result = await waitForCallback(tag.mac, 30);
 if (result.success) {
 tag.updateStatus = 'success';
 updateStats.success++;
 updateStats.pending--;
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'success_count', increment: 1 }); } catch (e) {}
 } else if (result.timeout) {
 tag.updateStatus = 'timeout';
 updateStats.failed++;
 updateStats.pending--;
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'timeout_count', increment: 1 }); } catch (e) {}
 } else {
 tag.updateStatus = 'failed';
 updateStats.failed++;
 updateStats.pending--;
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'failed_count', increment: 1 }); } catch (e) {}
 }
 } else {
 tag.updateStatus = 'failed';
 updateStats.failed++;
 try { await taskApi.updateTaskStats(cmdtoken, { field: 'failed_count', increment: 1 }); } catch (e) {}
 }
 } catch (error) {
 tag.updateStatus = 'failed';
 updateStats.failed++;
 }
 }

 storage.remove('screenRefresh.currentTaskId');
 const taskId = currentTaskId.value;
 currentTaskId.value = '';
 try { await taskApi.completeTask(taskId, updateStats.failed > 0 ? 'partial' : 'completed', tagResults.value); } catch (e) {}

 loadingLight.value = false;
 ElMessage.success('排队点灯全部完成');
};

// ==================== 刷屏/点灯分发函数 ====================

const executeRefresh = async () => {
 switch (sendMode.value) {
 case 'batch': return executeBatchRefresh();
 case 'sequential': return executeSequentialRefresh();
 default: return executeSingleRefresh();
 }
};

const executeLight = async () => {
 switch (sendMode.value) {
 case 'batch': return executeBatchLight();
 case 'sequential': return executeSequentialLight();
 default: return executeSingleLight();
 }
};

// 页面加载时恢复数据
onMounted(async () => {
 connectResultWs();
 await loadConfig();
 await loadStyles();
 // 从localStorage恢复数据
 const savedForm = storage.get('screenRefresh.form');
 if (savedForm) {
 Object.assign(form, savedForm);
 if (savedForm.sendMode) {
 sendMode.value = savedForm.sendMode;
 }
 }
 // 从localStorage恢复选中标签
 const savedTags = storage.get('screenRefresh.selectedTags');
 if (savedTags) {
 selectedTags.value = savedTags;
 }
 await loadTags();
 // 恢复任务状态（包括已完成和运行中的任务）
 await restoreTaskState();
 // 自动加载上次选择的模版预览图和字段
 // 自动加载上次选择的模版预览图和字段
 if (form.styleid) {
 await onTemplateChange(form.styleid);
 }
});
// 页面卸载时清理
onUnmounted(() => {
 if (ws) ws.close();
 if (pendingTimeout) clearTimeout(pendingTimeout);
});
// 恢复任务状态
const restoreTaskState = async () => {
 const savedTaskId = storage.get('screenRefresh.currentTaskId');
 if (savedTaskId) {
 try {
 const task = await taskApi.getTask(savedTaskId);
 if (task) {
 updateStats.total = task.total_count || 0;
 updateStats.sent = task.sent_count || 0;
 updateStats.success = task.success_count || 0;
 updateStats.failed = (task.failed_count || 0) + (task.timeout_count || 0);
 if (task.status === 'running') {
 updateStats.pending = (task.sent_count || 0) - (task.success_count || 0) - (task.failed_count || 0) - (task.timeout_count || 0);
 if (updateStats.pending < 0) updateStats.pending = 0;
 currentTaskId.value = savedTaskId;
 } else {
 updateStats.pending = 0;
 }
 const resultMap = { pending: 'sent', success: 'success', failed: 'failed', timeout: 'timeout' };
 const tagResults = task.tag_results || [];
 tagResults.forEach(r => {
 const tag = allTags.value.find(t => t.mac === r.mac);
 if (tag) {
 const status = resultMap[r.result] || (r.result === 'sent' ? 'sent' : undefined);
 if (status) tag.updateStatus = status;
 }
 });
 return;
 }
 } catch (e) {
 console.warn('恢复任务状态失败:', e);
 }
 }
 try {
 const response = await taskApi.getTasks({ page: 1, page_size: 1 });
 if (response && response.tasks && response.tasks.length > 0) {
 const latestTask = response.tasks[0];
 updateStats.total = latestTask.total_count || 0;
 updateStats.sent = latestTask.sent_count || 0;
 updateStats.success = latestTask.success_count || 0;
 updateStats.failed = (latestTask.failed_count || 0) + (latestTask.timeout_count || 0);
 updateStats.pending = 0;
 const resultMap = { pending: 'sent', success: 'success', failed: 'failed', timeout: 'timeout' };
 const tagResults = latestTask.tag_results || [];
 tagResults.forEach(r => {
 const tag = allTags.value.find(t => t.mac === r.mac);
 if (tag) {
 const status = resultMap[r.result] || (r.result === 'sent' ? 'sent' : undefined);
 if (status) tag.updateStatus = status;
 }
 });
 }
 } catch (e) {
 console.warn('获取最近任务失败:', e);
 }
};
// 监听数据变化，保存到localStorage
const saveToStorage = () => {
 form.sendMode = sendMode.value;
 storage.set('screenRefresh.form', form);
 storage.set('screenRefresh.selectedTags', selectedTags.value);
};
setInterval(saveToStorage, 3000);
</script>

<style scoped>
.screen-refresh-page {
  padding: 20px;
}

.top-bar {
  display: flex;
  align-items: center;
}

.template-select {
  display: flex;
  align-items: center;
  gap: 10px;
}

.template-select .label {
  font-weight: bold;
}

.tag-preview {
  background-color: #f5f5f5;
  border: 2px solid #ccc;
  padding: 15px;
  border-radius: 8px;
}

.preview-header {
  background-color: #333;
  color: white;
  padding: 8px;
  text-align: center;
  font-weight: bold;
  margin-bottom: 10px;
}

.preview-content {
  padding: 10px;
}

.preview-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.preview-label {
  font-weight: bold;
  color: #666;
}

.preview-value {
  font-weight: bold;
}

.preview-value.stock {
  font-size: 24px;
  color: #e74c3c;
}

.action-buttons {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.light-config {
  margin-bottom: 20px;
}

.field-config {
  margin-bottom: 20px;
}

.execute-buttons {
  text-align: center;
  padding: 20px;
}

.filter-bar {
  margin-bottom: 10px;
}
</style>
