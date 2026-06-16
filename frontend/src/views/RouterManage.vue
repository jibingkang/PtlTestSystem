<template>
  <div class="router-manage-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>基站管理</span>
          <div class="header-actions">
            <el-button type="primary" @click="syncRouters" :loading="loading">
              <el-icon><Refresh /></el-icon>
              同步基站
            </el-button>
            <el-button type="success" @click="syncAll" :loading="syncAllLoading">
              <el-icon><Refresh /></el-icon>
              同步全部
            </el-button>
          </div>
        </div>
      </template>

      <!-- 统计信息 -->
      <div class="stats-row">
        <el-statistic title="基站总数" :value="routers.length" />
        <el-statistic title="在线基站" :value="onlineCount" />
        <el-statistic title="离线基站" :value="offlineCount" />
      </div>

      <!-- 筛选栏 -->
      <div class="filter-bar">
        <el-form :inline="true">
          <el-form-item label="基站ID">
            <el-input v-model="filter.routerId" placeholder="输入基站ID" style="width: 120px;" />
          </el-form-item>
          <el-form-item label="基站名称">
            <el-input v-model="filter.name" placeholder="输入基站名称" style="width: 150px;" />
          </el-form-item>
          <el-form-item label="状态">
            <el-select v-model="filter.state" placeholder="全部" style="width: 100px;">
              <el-option label="全部" value="" />
              <el-option label="在线" :value="true" />
              <el-option label="离线" :value="false" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button @click="filterRouters">查询</el-button>
            <el-button @click="resetFilter">重置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 表格 -->
      <el-table
        :data="filteredRouters"
        style="width: 100%; margin-top: 10px;"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column prop="routerId" label="基站ID" width="100" />
        <el-table-column prop="name" label="基站名称" width="150" />
        <el-table-column prop="ip" label="IP地址" width="150" />
        <el-table-column prop="state" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.state ? 'success' : 'danger'">
              {{ scope.row.state ? '在线' : '离线' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="frequency" label="频率" width="100" />
        <el-table-column prop="hardVersion" label="硬件版本" width="120" />
        <el-table-column prop="softVersion" label="软件版本" width="120" />
        <el-table-column prop="serialNumber" label="序列号" width="150" />
        <el-table-column prop="productBatch" label="生产批次" width="120" />
        <el-table-column prop="shopid" label="门店ID" width="100" />
        <el-table-column prop="longPeriod" label="长周期" width="100" />
        <el-table-column prop="shortPeriod" label="短周期" width="100" />
        <el-table-column prop="tagRegisterEN" label="标签注册" width="100" />
        <el-table-column prop="updateState" label="更新状态" width="100" />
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
            <el-button size="small" @click="viewRouter(scope.row)">详情</el-button>
            <el-button size="small" type="danger" @click="deleteRouter(scope.row.routerId)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 批量操作 -->
      <div class="batch-actions" v-if="selectedRouters.length > 0">
        <el-button type="danger" @click="batchDelete">
          <el-icon><Delete /></el-icon>
          批量删除 ({{ selectedRouters.length }})
        </el-button>
      </div>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.currentPage"
        v-model:page-size="pagination.pageSize"
        :total="totalRouters"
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
// 基站列表
const routers = ref([]);
const selectedRouters = ref([]);
const loading = ref(false);
const syncAllLoading = ref(false);
// 筛选条件
const filter = reactive({
 routerId: '',
 name: '',
 state: ''
});
// 分页
const pagination = reactive({
 currentPage: 1,
 pageSize: 20
});
// 在线/离线数量
const onlineCount = computed(() => routers.value.filter(r => r.state).length);
const offlineCount = computed(() => routers.value.filter(r => !r.state).length);
// 筛选后的基站
const filteredRouters = computed(() => {
 let result = [...routers.value];
 if (filter.routerId) {
 result = result.filter(r => r.routerId === parseInt(filter.routerId));
 }
 if (filter.name) {
 result = result.filter(r => r.name && r.name.includes(filter.name));
 }
 if (filter.state !== '') {
 const state = filter.state === 'true';
 result = result.filter(r => r.state === state);
 }
 // 分页
 const start = (pagination.currentPage - 1) * pagination.pageSize;
 const end = start + pagination.pageSize;
 return result.slice(start, end);
});
// 总基站数
const totalRouters = computed(() => {
 let result = routers.value;
 if (filter.routerId) {
 result = result.filter(r => r.routerId === parseInt(filter.routerId));
 }
 if (filter.name) {
 result = result.filter(r => r.name && r.name.includes(filter.name));
 }
 if (filter.state !== '') {
 const state = filter.state === 'true';
 result = result.filter(r => r.state === state);
 }
 return result.length;
});
// 加载基站列表
const loadRouters = async () => {
 try {
 const response = await syncApi.getLocalRouters();
 routers.value = response;
 }
 catch (error) {
 ElMessage.error('加载基站列表失败: ' + error.message);
 }
};
// 同步基站数据
const syncRouters = async () => {
 loading.value = true;
 try {
 const response = await syncApi.syncRouters();
 if (response.resultCode === 10) {
 ElMessage.success(response.resultMsg);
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
// 同步全部数据
const syncAll = async () => {
 syncAllLoading.value = true;
 try {
 const response = await syncApi.syncAll();
 if (response.resultCode === 10) {
 response.results.forEach(r => {
 if (r.result.resultCode === 10) {
 ElMessage.success(r.type + ': ' + r.result.resultMsg);
 }
 else {
 ElMessage.error(r.type + ': ' + r.result.resultMsg);
 }
 });
 await loadRouters();
 }
 else {
 ElMessage.error('同步失败');
 }
 }
 catch (error) {
 ElMessage.error('同步失败: ' + error.message);
 }
 finally {
 syncAllLoading.value = false;
 }
};
// 删除基站
const deleteRouter = async (routerId) => {
 if (!confirm(`确定要删除基站 ${routerId} 吗？`))
 return;
 try {
 const response = await syncApi.deleteRouter(routerId);
 if (response.resultCode === 10) {
 ElMessage.success('删除成功');
 await loadRouters();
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
 if (!confirm(`确定要删除选中的 ${selectedRouters.value.length} 个基站吗？`))
 return;
 let successCount = 0;
 for (const routerId of selectedRouters.value) {
 try {
 const response = await syncApi.deleteRouter(routerId);
 if (response.resultCode === 10) {
 successCount++;
 }
 }
 catch (error) {
 console.error(`删除基站 ${routerId} 失败:`, error);
 }
 }
 ElMessage.success(`批量删除完成，成功 ${successCount}/${selectedRouters.value.length}`);
 await loadRouters();
 selectedRouters.value = [];
};
// 查看基站详情
const viewRouter = (router) => {
 ElMessage.info(`基站ID: ${router.routerId}, 名称: ${router.name}, IP: ${router.ip}`);
};
// 选择变化
const handleSelectionChange = (val) => {
 selectedRouters.value = val.map(r => r.routerId);
};
// 筛选
const filterRouters = () => {
 pagination.currentPage = 1;
};
// 重置筛选
const resetFilter = () => {
 filter.routerId = '';
 filter.name = '';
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
 loadRouters();
});
</script>

<style scoped>
.router-manage-page {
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
