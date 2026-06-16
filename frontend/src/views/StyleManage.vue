<template>
  <div class="style-manage-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>模板管理</span>
          <div class="header-actions">
            <el-button type="primary" @click="syncStyles" :loading="loading">
              <el-icon><Refresh /></el-icon>
              同步模板
            </el-button>
          </div>
        </div>
      </template>

      <!-- 统计信息 -->
      <div class="stats-row">
        <el-statistic title="模板总数" :value="styles.length" />
      </div>

      <!-- 筛选栏 -->
      <div class="filter-bar">
        <el-form :inline="true">
          <el-form-item label="模板ID">
            <el-input v-model="filter.styleId" placeholder="输入模板ID" style="width: 120px;" />
          </el-form-item>
          <el-form-item label="模板名称">
            <el-input v-model="filter.name" placeholder="输入模板名称" style="width: 200px;" />
          </el-form-item>
          <el-form-item>
            <el-button @click="filterStyles">查询</el-button>
            <el-button @click="resetFilter">重置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 模板网格 -->
      <div class="styles-grid">
        <el-card
          v-for="style in filteredStyles"
          :key="style.styleId"
          class="style-card"
          @click="selectStyle(style)"
          :class="{ selected: selectedStyle?.styleId === style.styleId }"
        >
          <div class="style-preview">
            <img
              v-if="style.previewImgName"
              :src="getPreviewUrl(style.previewImgName)"
              :alt="style.name"
              class="preview-image"
              @error="handleImageError($event, style)"
            />
            <div v-else class="no-preview">
              <el-icon size="48"><CircleCheck /></el-icon>
              <span>暂无预览图</span>
            </div>
          </div>
          <div class="style-info">
            <div class="style-name">{{ style.name }}</div>
            <div class="style-id">ID: {{ style.styleId }}</div>
            <div class="style-dimensions">{{ style.width }} × {{ style.height }}</div>
          </div>
          <div class="style-actions">
            <el-button size="small" type="info" @click.stop="showFieldDetail(style)">详情</el-button>
            <el-button size="small" type="danger" @click.stop="deleteStyle(style.styleId)">删除</el-button>
          </div>
        </el-card>
      </div>

      <!-- 字段详情对话框 -->
      <el-dialog
        v-model="fieldDetailVisible"
        :title="`模板字段详情 - ${currentStyle?.name || ''}`"
        width="800px"
      >
        <div class="field-detail-content">
          <pre>{{ formatFieldDetail(fieldDetailData, currentStyle) }}</pre>
        </div>
      </el-dialog>

      <!-- 模板详情面板 -->
      <el-card v-if="selectedStyle" title="模板详情" style="margin-top: 20px;">
        <div class="detail-content">
          <div class="detail-preview">
            <img
              v-if="selectedStyle.previewImgName"
              :src="getPreviewUrl(selectedStyle.previewImgName)"
              :alt="selectedStyle.name"
              class="detail-image"
            />
            <div v-else class="no-preview-large">
              <el-icon size="64"><CircleCheck /></el-icon>
              <span>暂无预览图</span>
            </div>
          </div>
          <div class="detail-info">
            <el-descriptions :column="2" border>
              <el-descriptions-item label="模板ID">{{ selectedStyle.styleId }}</el-descriptions-item>
              <el-descriptions-item label="模板名称">{{ selectedStyle.name }}</el-descriptions-item>
              <el-descriptions-item label="描述">{{ selectedStyle.descriptor || '-' }}</el-descriptions-item>
              <el-descriptions-item label="类型">{{ selectedStyle.type || '-' }}</el-descriptions-item>
              <el-descriptions-item label="宽度">{{ selectedStyle.width }}px</el-descriptions-item>
              <el-descriptions-item label="高度">{{ selectedStyle.height }}px</el-descriptions-item>
              <el-descriptions-item label="映射类型">{{ selectedStyle.mappingtype || '-' }}</el-descriptions-item>
              <el-descriptions-item label="背景ID">{{ selectedStyle.backgroundId || '-' }}</el-descriptions-item>
              <el-descriptions-item label="预览图" :span="2">
                {{ selectedStyle.previewImgName || '-' }}
              </el-descriptions-item>
              <el-descriptions-item label="字段列表" :span="2">
                <el-tag
                  v-for="(field, index) in parseFields(selectedStyle.styleFields)"
                  :key="index"
                  size="small"
                >
                  {{ field }}
                </el-tag>
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </div>
      </el-card>
    </el-card>
  </div>
</template>

<script setup>import { ref, reactive, computed, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import { Refresh, CircleCheck } from '@element-plus/icons-vue';
import { syncApi, configApi } from '../api';
// 模板列表
const styles = ref([]);
const selectedStyle = ref(null);
const loading = ref(false);
// 字段详情对话框
const fieldDetailVisible = ref(false);
const currentStyle = ref(null);
const fieldDetailData = ref([]);
// 筛选条件
const filter = reactive({
 styleId: '',
 name: ''
});
// PTL系统地址
const ptlBaseUrl = ref('');
// 筛选后的模板
const filteredStyles = computed(() => {
 let result = [...styles.value];
 if (filter.styleId) {
 result = result.filter(s => s.styleId === parseInt(filter.styleId));
 }
 if (filter.name) {
 result = result.filter(s => s.name && s.name.includes(filter.name));
 }
 return result;
});
// 获取预览图URL
const getPreviewUrl = (previewImgName) => {
 if (!previewImgName) return '';
 const baseUrl = ptlBaseUrl.value || 'http://192.168.1.139';
 return `${baseUrl}/wms/${previewImgName}`;
};
// 加载模板列表
const loadStyles = async () => {
 try {
 const response = await syncApi.getLocalStyles();
 styles.value = response;
 }
 catch (error) {
 ElMessage.error('加载模板列表失败: ' + error.message);
 }
};
// 同步模板数据
const syncStyles = async () => {
 loading.value = true;
 try {
 const response = await syncApi.syncStyles();
 if (response.resultCode === 10) {
 ElMessage.success(response.resultMsg);
 await loadStyles();
 }
 else {
 ElMessage.error(response.resultMsg);
 }
 }
 catch (error) {
 ElMessage.error('同步失败: ' + error.message);
 }
 finally {
 loading.value = false;
 }
};
// 删除模板
const deleteStyle = async (styleId) => {
  if (!confirm(`确定要删除模板 ${styleId} 吗？`))
  return;
  try {
  const response = await syncApi.deleteStyle(styleId);
  if (response.resultCode === 10) {
    ElMessage.success('删除成功');
    await loadStyles();
    if (selectedStyle.value?.styleId === styleId) {
    selectedStyle.value = null;
    }
  }
  else {
    ElMessage.error(response.resultMsg);
  }
  }
  catch (error) {
    ElMessage.error('删除失败: ' + error.message);
  }
};
// 显示字段详情
const showFieldDetail = (style) => {
  currentStyle.value = style;
  fieldDetailData.value = parseFields(style.styleFields);
  fieldDetailVisible.value = true;
};
// 格式化字段详情
const formatFieldDetail = (fields, style) => {
  // 创建一个包含所有必需字段的对象
  const result = {
    "mac": "99.96.19.64",
    "mappingtype": style?.mappingtype || 0,
    "styleid": style?.styleId || 0,
    "ledrgb": "ff00",
    "ledstate": "0",
    "outtime": "0"
  };
  
  // 如果fields是数组，将所有字段添加到对象中
  if (fields && Array.isArray(fields)) {
    fields.forEach((field) => {
      if (typeof field === 'string') {
        // 避免覆盖已存在的字段
        if (!(field in result)) {
          result[field] = '***';
        }
      } else if (typeof field === 'object' && field !== null) {
        // 如果是对象，合并到结果中
        Object.assign(result, field);
      }
    });
  }
  
  return JSON.stringify(result, null, 2);
};
// 选择模板
const selectStyle = (style) => {
 selectedStyle.value = style;
};
// 解析字段列表
const parseFields = (fieldsJson) => {
 try {
 return JSON.parse(fieldsJson || '[]');
 }
 catch {
 return [];
 }
};
// 图片加载失败处理
const handleImageError = (e, style) => {
 console.error(`图片加载失败 - 模板: ${style.name}, URL: ${getPreviewUrl(style.previewImgName)}`);
 e.target.style.display = 'none';
 const noPreviewEl = e.target.parentElement.querySelector('.no-preview');
 if (noPreviewEl) {
 noPreviewEl.classList.remove('hidden');
 noPreviewEl.style.display = 'flex';
 }
};
// 筛选
const filterStyles = () => {
 loadStyles();
};
// 重置筛选
const resetFilter = () => {
 filter.styleId = '';
 filter.name = '';
};
// 获取配置
const loadConfig = async () => {
 try {
 const response = await configApi.getConfig();
 const data = response.data || response;
 ptlBaseUrl.value = data.ptl_base_url || 'http://192.168.1.88:9090';
 console.log('PTL基础URL:', ptlBaseUrl.value);
 }
 catch (error) {
 console.error('加载配置失败:', error);
 }
};
// 页面加载
onMounted(() => {
 loadConfig();
 loadStyles();
});
</script>

<style scoped>
.style-manage-page {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.stats-row {
  display: flex;
  gap: 40px;
  margin-bottom: 20px;
  padding: 15px;
  background-color: #f5f5f5;
  border-radius: 8px;
}

.filter-bar {
  margin-bottom: 20px;
}

.styles-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.style-card {
  cursor: pointer;
  transition: all 0.3s;
  border: 2px solid transparent;
}

.style-card:hover {
  border-color: #409EFF;
}

.style-card.selected {
  border-color: #409EFF;
  background-color: #e6f7ff;
}

.style-preview {
  height: 150px;
  background-color: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.preview-image {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}

.no-preview {
  display: flex;
  flex-direction: column;
  align-items: center;
  color: #999;
}

.style-info {
  padding: 10px;
}

.style-name {
  font-weight: bold;
  font-size: 14px;
}

.style-id {
  font-size: 12px;
  color: #666;
}

.style-dimensions {
  font-size: 12px;
  color: #999;
}

.style-actions {
  padding: 0 10px 10px;
}

.detail-content {
  display: flex;
  gap: 30px;
}

.detail-preview {
  width: 300px;
  height: 200px;
  background-color: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
}

.detail-image {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}

.no-preview-large {
  display: flex;
  flex-direction: column;
  align-items: center;
  color: #999;
}

.detail-info {
  flex: 1;
}

.field-detail-content {
  background-color: #f5f7fa;
  padding: 15px;
  border-radius: 4px;
  max-height: 500px;
  overflow-y: auto;
}

.field-detail-content pre {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
  font-family: 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.5;
  color: #333;
}

.no-fields {
  padding: 40px 0;
}
</style>
