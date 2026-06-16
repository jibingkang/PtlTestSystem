<template>
  <div class="tag-manage-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>标签管理</span>
          <div class="header-actions">
            <el-button type="primary" @click="syncTags" :loading="loading">
              <el-icon><Refresh /></el-icon>
              同步标签
            </el-button>
          </div>
        </div>
      </template>

      <!-- 统计信息 -->
      <div class="stats-row">
        <el-statistic title="标签总数" :value="tags.length" />
        <el-statistic title="在线标签" :value="onlineCount" />
        <el-statistic title="离线标签" :value="offlineCount" />
      </div>

      <!-- 筛选栏 -->
      <div class="filter-bar">
        <el-form :inline="true">
          <el-form-item label="基站ID">
            <el-select v-model="filter.routerId" placeholder="选择基站">
              <el-option label="全部" value="" />
              <el-option
                v-for="router in routers"
                :key="router.routerId"
                :label="`基站 ${router.routerId}`"
                :value="router.routerId"
              />
            </el-select>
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
        :data="filteredTags"
        style="width: 100%; margin-top: 10px;"
        @selection-change="handleSelectionChange"
        :height="500"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column type="index" label="序号" width="55" />
        <el-table-column prop="mac" label="标签地址" width="130" />
        <el-table-column prop="state" label="状态" width="80">
          <template #default="scope">
            <el-tag :type="scope.row.state ? 'success' : 'danger'">
              {{ scope.row.state ? '在线' : '离线' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="routerId" label="基站ID" width="80" />
        <el-table-column prop="rssi" label="信号强度" width="100" />
        <el-table-column prop="power" label="电量" width="80" />
        <el-table-column prop="manufacture" label="制造商" width="100" />
        <el-table-column prop="hardwareVersion" label="硬件版本" width="100" />
        <el-table-column prop="softwareVersion" label="软件版本" width="100" />
        <el-table-column prop="screenType" label="屏幕类型" width="100" />
        <el-table-column prop="shopNumber" label="门店编号" width="100" />
        <el-table-column prop="showStyle" label="当前样式" width="150" />
        <el-table-column prop="width" label="宽度" width="80" />
        <el-table-column prop="height" label="高度" width="80" />
        <el-table-column prop="serialNumber" label="序列号" width="120" />
        <el-table-column prop="productionBatch" label="生产批次" width="100" />
        <el-table-column prop="createdAt" label="创建时间" width="180">
          <template #default="scope">
            {{ formatDate(scope.row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column prop="updatedAt" label="更新时间" width="180">
          <template #default="scope">
            {{ formatDate(scope.row.updatedAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="scope">
            <el-button size="small" @click="viewTag(scope.row)">详情</el-button>
            <el-button size="small" type="danger" @click="deleteTag(scope.row.mac)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 批量操作 -->
      <div class="batch-actions" v-if="selectedTags.length > 0">
        <el-button type="danger" @click="batchDelete">
          <el-icon><Delete /></el-icon>
          批量删除 ({{ selectedTags.length }})
        </el-button>
      </div>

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
</template>

<script setup>import { ref, reactive, computed, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import { Refresh, Delete } from '@element-plus/icons-vue';
import { syncApi } from '../api';
// 标签列表
const tags = ref([]);
const routers = ref([]);
const selectedTags = ref([]);
const loading = ref(false);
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
// 在线/离线数量
const onlineCount = computed(() => tags.value.filter(t => t.state).length);
const offlineCount = computed(() => tags.value.filter(t => !t.state).length);
// 筛选后的标签
const filteredTags = computed(() => {
 let result = [...tags.value];
 if (filter.routerId !== '') {
 result = result.filter(t => t.routerId === filter.routerId);
 }
 if (filter.mac) {
 result = result.filter(t => t.mac.includes(filter.mac));
 }
 if (filter.state !== '') {
 const state = filter.state === 'true';
 result = result.filter(t => t.state === state);
 }
 // 分页
 const start = (pagination.currentPage - 1) * pagination.pageSize;
 const end = start + pagination.pageSize;
 return result.slice(start, end);
});
// 总标签数
const totalTags = computed(() => {
 let result = tags.value;
 if (filter.routerId !== '') {
 result = result.filter(t => t.routerId === filter.routerId);
 }
 if (filter.mac) {
 result = result.filter(t => t.mac.includes(filter.mac));
 }
 if (filter.state !== '') {
 const state = filter.state === 'true';
 result = result.filter(t => t.state === state);
 }
 return result.length;
});
// 加载标签列表
const loadTags = async () => {
 try {
 const response = await syncApi.getLocalTags();
 tags.value = response;
 }
 catch (error) {
 ElMessage.error('加载标签列表失败: ' + error.message);
 }
};
// 加载基站列表（用于筛选）
const loadRouters = async () => {
 try {
 const response = await syncApi.getLocalRouters();
 routers.value = response;
 }
 catch (error) {
 console.error('加载基站列表失败:', error);
 }
};
// 同步标签数据
const syncTags = async () => {
 loading.value = true;
 try {
 const response = await syncApi.syncTags();
 if (response.resultCode === 10) {
 ElMessage.success(response.resultMsg);
 await loadTags();
 await loadRouters();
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
// 删除标签
const deleteTag = async (mac) => {
 if (!confirm(`确定要删除标签 ${mac} 吗？`))
 return;
 try {
 const response = await syncApi.deleteTag(mac);
 if (response.resultCode === 10) {
 ElMessage.success('删除成功');
 await loadTags();
 }
 else {
 ElMessage.error(response.resultMsg);
 }
 }
 catch (error) {
 ElMessage.error('删除失败: ' + error.message);
 }
};
// 批量删除
const batchDelete = async () => {
 if (!confirm(`确定要删除选中的 ${selectedTags.value.length} 个标签吗？`))
 return;
 let successCount = 0;
 for (const mac of selectedTags.value) {
 try {
 const response = await syncApi.deleteTag(mac);
 if (response.resultCode === 10) {
 successCount++;
 }
 }
 catch (error) {
 console.error(`删除标签 ${mac} 失败:`, error);
 }
 }
 ElMessage.success(`批量删除完成，成功 ${successCount}/${selectedTags.value.length}`);
 await loadTags();
 selectedTags.value = [];
};
// 查看标签详情
const viewTag = (tag) => {
 ElMessage.info(`标签MAC: ${tag.mac}, 基站ID: ${tag.routerId}, RSSI: ${tag.rssi}`);
};
// 选择变化
const handleSelectionChange = (val) => {
 selectedTags.value = val.map(t => t.mac);
};
// 筛选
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
// 格式化日期
const formatDate = (dateStr) => {
 if (!dateStr)
 return '';
 const date = new Date(dateStr);
 return date.toLocaleString('zh-CN');
};
// 页面加载
onMounted(() => {
 loadTags();
 loadRouters();
});
</script>

<style scoped>
.tag-manage-page {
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
  margin-bottom: 10px;
}

.batch-actions {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #eee;
}
</style>
