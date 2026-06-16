<template>
  <div class="task-history">
    <el-card>
      <template #header>
        <div class="header-actions">
          <span>任务历史</span>
          <div style="display: flex; gap: 10px; align-items: center;">
            <el-select v-model="filterType" placeholder="任务类型" clearable style="width: 130px;" @change="loadTasks">
              <el-option label="刷屏" value="refresh" />
              <el-option label="点灯" value="light" />
            </el-select>
            <el-button type="primary" @click="loadTasks">刷新</el-button>
          </div>
        </div>
      </template>

      <el-table :data="tasks" v-loading="loading" stripe style="width: 100%;" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" />
        <el-table-column type="index" label="序号" width="55" />
        <el-table-column label="任务ID" width="180">
          <template #default="scope">
            <el-tooltip :content="scope.row.task_id" placement="top">
              <span style="font-size: 12px; font-family: monospace;">{{ scope.row.task_id.substring(0, 13) }}</span>
            </el-tooltip>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="类型" width="80">
          <template #default="scope">
            <el-tag :type="scope.row.type === 'refresh' ? 'success' : 'warning'" size="small">
              {{ scope.row.description }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="style_name" label="模板" width="160" show-overflow-tooltip />
        <el-table-column label="总数" width="70" align="center">
          <template #default="scope">{{ scope.row.total_count || 0 }}</template>
        </el-table-column>
        <el-table-column label="成功" width="70" align="center">
          <template #default="scope">
            <span style="color: #67C23A; font-weight: bold;">{{ scope.row.success_count || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="失败" width="70" align="center">
          <template #default="scope">
            <span style="color: #F56C6C; font-weight: bold;">{{ scope.row.failed_count || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="超时" width="70" align="center">
          <template #default="scope">
            <span style="color: #E6A23C; font-weight: bold;">{{ scope.row.timeout_count || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90">
          <template #default="scope">
            <el-tag v-if="scope.row.status === 'running'" type="warning" size="small">进行中</el-tag>
            <el-tag v-else-if="scope.row.status === 'completed'" type="success" size="small">已完成</el-tag>
            <el-tag v-else-if="scope.row.status === 'partial'" type="danger" size="small">部分完成</el-tag>
            <el-tag v-else size="small">{{ scope.row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="开始时间" width="170">
          <template #default="scope">
            <span style="font-size: 12px;">{{ formatTime(scope.row.created_at) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="结束时间" width="170">
          <template #default="scope">
            <span style="font-size: 12px;">{{ scope.row.finished_at ? formatTime(scope.row.finished_at) : '---' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="耗时" width="90" align="center">
          <template #default="scope">
            <span v-if="scope.row.finished_at" style="font-size: 12px;">{{ calcDuration(scope.row.created_at, scope.row.finished_at) }}</span>
            <span v-else style="color: #999;">---</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="130" fixed="right">
          <template #default="scope">
            <el-button type="primary" size="small" link @click="showDetail(scope.row)">详情</el-button>
            <el-button type="danger" size="small" link @click="handleDelete(scope.row.task_id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div v-if="selectedTasks.length > 0" style="margin-top: 10px; display: flex; align-items: center; gap: 10px;">
        <el-button type="danger" @click="batchDelete">批量删除 ({{ selectedTasks.length }})</el-button>
        <span style="color: #999; font-size: 13px;">已选择 {{ selectedTasks.length }} 条记录</span>
      </div>

      <div style="margin-top: 15px; display: flex; justify-content: center;">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.page_size"
          :total="pagination.total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="loadTasks"
          @current-change="loadTasks"
        />
      </div>
    </el-card>

    <!-- 任务详情弹窗 -->
    <el-dialog v-model="detailVisible" title="任务详情" width="900px">
      <el-descriptions :column="2" border v-if="detailTask">
        <el-descriptions-item label="任务ID">{{ detailTask.task_id }}</el-descriptions-item>
        <el-descriptions-item label="类型">
          <el-tag :type="detailTask.type === 'refresh' ? 'success' : 'warning'" size="small">{{ detailTask.description }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="模板">{{ detailTask.style_name || '---' }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag v-if="detailTask.status === 'running'" type="warning" size="small">进行中</el-tag>
          <el-tag v-else-if="detailTask.status === 'completed'" type="success" size="small">已完成</el-tag>
          <el-tag v-else type="danger" size="small">部分完成</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="总数">{{ detailTask.total_count }}</el-descriptions-item>
        <el-descriptions-item label="成功">
          <span style="color: #67C23A; font-weight: bold;">{{ detailTask.success_count }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="失败">
          <span style="color: #F56C6C; font-weight: bold;">{{ detailTask.failed_count }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="超时">
          <span style="color: #E6A23C; font-weight: bold;">{{ detailTask.timeout_count }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="开始时间">{{ formatTime(detailTask.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="结束时间">{{ detailTask.finished_at ? formatTime(detailTask.finished_at) : '---' }}</el-descriptions-item>
      </el-descriptions>

      <div v-if="detailTask" style="margin-top: 15px;">
        <el-divider>标签结果 ({{ detailTask.tag_results?.length || detailTask.tags?.length || 0 }})</el-divider>
        <el-table v-if="detailTask.tag_results && detailTask.tag_results.length > 0" :data="detailTask.tag_results" size="small" max-height="300" stripe>
          <el-table-column prop="mac" label="MAC" width="140" />
          <el-table-column label="开始时间" width="170">
            <template #default="scope">{{ formatTime(scope.row.start_time) }}</template>
          </el-table-column>
          <el-table-column label="结束时间" width="170">
            <template #default="scope">{{ scope.row.end_time ? formatTime(scope.row.end_time) : '---' }}</template>
          </el-table-column>
          <el-table-column label="耗时" width="90" align="center">
            <template #default="scope">{{ calcDuration(scope.row.start_time, scope.row.end_time) }}</template>
          </el-table-column>
          <el-table-column label="结果" width="90" align="center">
            <template #default="scope">
              <el-tag v-if="scope.row.result === 'success'" type="success" size="small">成功</el-tag>
              <el-tag v-else-if="scope.row.result === 'failed'" type="danger" size="small">失败</el-tag>
              <el-tag v-else-if="scope.row.result === 'timeout'" type="warning" size="small">超时</el-tag>
              <el-tag v-else type="info" size="small">等待中</el-tag>
            </template>
          </el-table-column>
        </el-table>
        <div v-else style="max-height: 200px; overflow-y: auto;">
          <el-tag v-for="mac in detailTask.tags" :key="mac" style="margin: 3px;">{{ mac }}</el-tag>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { taskApi } from '../api';

const tasks = ref([]);
const loading = ref(false);
const filterType = ref('');
const detailVisible = ref(false);
const detailTask = ref(null);
const selectedTasks = ref([]);

const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
});

const loadTasks = async () => {
  loading.value = true;
  try {
    const params = { page: pagination.page, page_size: pagination.page_size };
    if (filterType.value) params.type = filterType.value;
    const response = await taskApi.getTasks(params);
    tasks.value = response.tasks || [];
    pagination.total = response.total || 0;
  } catch (e) {
    ElMessage.error('加载任务失败');
  } finally {
    loading.value = false;
  }
};

const showDetail = (task) => {
  detailTask.value = task;
  detailVisible.value = true;
};

const handleDelete = async (taskId) => {
  try {
    await ElMessageBox.confirm('确定删除该任务？', '提示', { type: 'warning' });
    await taskApi.deleteTask(taskId);
    ElMessage.success('任务已删除');
    loadTasks();
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败');
  }
};

const handleSelectionChange = (selection) => {
  selectedTasks.value = selection;
};

const batchDelete = async () => {
  if (selectedTasks.value.length === 0) return;
  try {
    await ElMessageBox.confirm(`确定删除选中的 ${selectedTasks.value.length} 条任务？`, '批量删除', { type: 'warning' });
    let success = 0, failed = 0;
    for (const task of selectedTasks.value) {
      try {
        await taskApi.deleteTask(task.task_id);
        success++;
      } catch (e) {
        failed++;
      }
    }
    ElMessage.success(`批量删除完成：成功 ${success} 条${failed > 0 ? `，失败 ${failed} 条` : ''}`);
    selectedTasks.value = [];
    loadTasks();
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('批量删除失败');
  }
};

const formatTime = (timeStr) => {
  if (!timeStr) return '---';
  const d = new Date(timeStr);
  const pad = (n) => n.toString().padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
};

const calcDuration = (start, end) => {
  if (!start || !end) return '---';
  const ms = new Date(end) - new Date(start);
  if (ms < 1000) return `${ms}ms`;
  if (ms < 60000) return `${(ms / 1000).toFixed(1)}s`;
  return `${Math.floor(ms / 60000)}m ${Math.floor((ms % 60000) / 1000)}s`;
};

onMounted(loadTasks);
</script>

<style scoped>
.task-history {
  padding: 0;
}
.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
