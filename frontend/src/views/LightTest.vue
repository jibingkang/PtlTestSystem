<template>
  <div class="light-test-page">
    <el-row :gutter="20">
      <!-- 左侧：配置区域 -->
      <el-col :span="8">
        <el-card title="点灯配置">
          <!-- 目标标签选择 -->
          <el-form :model="form" label-width="100px">
            <el-form-item label="目标标签" required>
              <el-select
                v-model="form.mac"
                placeholder="选择标签"
                filterable
                style="width: 100%;"
              >
                <el-option
                  v-for="tag in filteredTags"
                  :key="tag.mac"
                  :label="tag.mac"
                  :value="tag.mac"
                />
              </el-select>
            </el-form-item>

            <el-form-item label="LED颜色" required>
              <div class="color-picker-wrapper">
                <el-color-picker v-model="form.ledrgbColor" @change="onColorChange" />
                <span class="color-value">{{ form.ledrgb }}</span>
              </div>
            </el-form-item>

            <el-form-item label="LED模式">
              <el-radio-group v-model="form.ledmode">
                <el-radio :label="0">常亮</el-radio>
                <el-radio :label="1">闪烁</el-radio>
              </el-radio-group>
            </el-form-item>

            <el-form-item label="闪烁周期" v-if="form.ledmode === 1">
              <el-input-number v-model="form.ledstate" :min="100" :step="100" />
              <span style="margin-left: 5px;">ms</span>
            </el-form-item>

            <el-form-item label="超时时间">
              <el-input-number v-model="form.timeout" :min="1" :max="300" />
              <span style="margin-left: 5px;">秒</span>
            </el-form-item>

            <el-form-item label="LED编号">
              <el-input v-model="form.lednum" placeholder="默认255（全部）" />
            </el-form-item>

            <el-form-item label="蜂鸣器">
              <el-switch v-model="form.buzzerEnabled" @change="onBuzzerChange" />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="lightTag" :loading="loading" size="large">
                <el-icon><VideoPlay /></el-icon>
                执行点灯
              </el-button>
            </el-form-item>
          </el-form>

          <!-- 快捷操作 -->
          <el-divider>快捷操作</el-divider>
          <div class="quick-buttons">
            <el-button type="success" @click="quickLight('00ff00')">
              <el-icon><CircleCheck /></el-icon>
              绿灯常亮
            </el-button>
            <el-button type="danger" @click="quickLight('ff0000')">
              <el-icon><CircleClose /></el-icon>
              红灯常亮
            </el-button>
            <el-button type="warning" @click="quickLight('ffff00')">
              <el-icon><Warning /></el-icon>
              黄灯常亮
            </el-button>
            <el-button type="primary" @click="quickLight('0000ff')">
              <el-icon><InfoFilled /></el-icon>
              蓝灯常亮
            </el-button>
            <el-button @click="turnOffLight">
              <el-icon><Close /></el-icon>
              关闭灯光
            </el-button>
          </div>
        </el-card>
      </el-col>

      <!-- 右侧：标签列表 -->
      <el-col :span="16">
        <el-card title="标签列表">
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
                <el-button @click="loadTags" :loading="loadingTags">
                  <el-icon><Refresh /></el-icon>
                  刷新
                </el-button>
              </el-form-item>
            </el-form>
          </div>

          <!-- 表格 -->
          <el-table
            :data="displayTags"
            style="width: 100%; margin-top: 10px;"
            @row-click="selectTag"
            :row-class-name="rowClassName"
          >
            <el-table-column type="selection" width="55" @selection-change="handleSelectionChange" />
            <el-table-column prop="mac" label="标签地址" width="150" />
            <el-table-column prop="state" label="状态" width="80">
              <template #default="scope">
                <el-tag :type="scope.row.state ? 'success' : 'danger'">
                  {{ scope.row.state ? '在线' : '离线' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="routerId" label="基站ID" width="100" />
            <el-table-column prop="rssi" label="信号强度" width="100" />
            <el-table-column prop="showStyle" label="模板" width="150" />
            <el-table-column label="操作" width="120">
              <template #default="scope">
                <el-button size="small" @click="lightSingleTag(scope.row.mac)">点灯</el-button>
              </template>
            </el-table-column>
          </el-table>

          <!-- 批量操作 -->
          <div class="batch-actions" v-if="selectedMacs.length > 0">
            <el-button type="primary" @click="batchLight">
              <el-icon><Upload /></el-icon>
              批量点灯 ({{ selectedMacs.length }})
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
      </el-col>
    </el-row>
  </div>
</template>

<script setup>import { ref, reactive, computed, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import { CircleCheck, CircleClose, Warning, InfoFilled, Close, Refresh, Upload, VideoPlay } from '@element-plus/icons-vue';
import { syncApi, lightApi } from '../api';
import { storage } from '../utils/storage';
// 标签列表
const tags = ref([]);
const selectedMacs = ref([]);
const loading = ref(false);
const loadingTags = ref(false);
// 表单数据
const form = reactive({
 mac: '',
 lednum: '255',
 timeout: 10,
 ledrgb: 'ff0000',
 ledrgbColor: '#ff0000',
 ledmode: 0,
 ledstate: 500,
 buzzer: 0,
 buzzerEnabled: false
});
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
// 加载标签（从本地数据库）
const loadTags = async () => {
 loadingTags.value = true;
 try {
 const response = await syncApi.getLocalTags();
 tags.value = response;
 }
 catch (error) {
 ElMessage.error('加载标签失败：' + error.message);
 }
 finally {
 loadingTags.value = false;
 }
};
// 筛选后的标签
const filteredTags = computed(() => {
 let result = [...tags.value];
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
// 显示的标签（分页）
const displayTags = computed(() => {
 const start = (pagination.currentPage - 1) * pagination.pageSize;
 const end = start + pagination.pageSize;
 return filteredTags.value.slice(start, end);
});
// 总标签数
const totalTags = computed(() => filteredTags.value.length);
// 颜色变化
const onColorChange = (color) => {
 form.ledrgb = color.replace('#', '');
};
// 蜂鸣器变化
const onBuzzerChange = (enabled) => {
 form.buzzer = enabled ? 1 : 0;
};
// 选择标签
const selectTag = (row) => {
 form.mac = row.mac;
};
// 行样式
const rowClassName = ({ row }) => {
 return row.mac === form.mac ? 'selected-row' : '';
};
// 多选变化
const handleSelectionChange = (val) => {
 selectedMacs.value = val.map(item => item.mac);
};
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
// 执行点灯
const lightTag = async () => {
 if (!form.mac) {
 ElMessage.warning('请选择目标标签');
 return;
 }
 loading.value = true;
 try {
 const data = {
 mac: form.mac,
 lednum: form.lednum,
 timeout: form.timeout,
 ledrgb: form.ledrgb,
 ledmode: form.ledmode,
 buzzer: form.buzzer
 };
 const response = await lightApi.lightTag(data);
 if (response.resultCode === 10) {
 ElMessage.success('点灯成功');
 }
 else {
 ElMessage.error('点灯失败：' + response.resultMsg);
 }
 }
 catch (error) {
 ElMessage.error('点灯失败：' + error.message);
 }
 finally {
 loading.value = false;
 }
};
// 单标签点灯
const lightSingleTag = async (mac) => {
 loading.value = true;
 try {
 const data = {
 mac: mac,
 lednum: form.lednum,
 timeout: form.timeout,
 ledrgb: form.ledrgb,
 ledmode: form.ledmode,
 buzzer: form.buzzer
 };
 const response = await lightApi.lightTag(data);
 if (response.resultCode === 10) {
 ElMessage.success(`标签 ${mac} 点灯成功`);
 }
 else {
 ElMessage.error(`标签 ${mac} 点灯失败：` + response.resultMsg);
 }
 }
 catch (error) {
 ElMessage.error('点灯失败：' + error.message);
 }
 finally {
 loading.value = false;
 }
};
// 快捷点灯
const quickLight = async (color) => {
 if (!form.mac) {
 ElMessage.warning('请选择目标标签');
 return;
 }
 loading.value = true;
 try {
 const data = {
 mac: form.mac,
 lednum: '255',
 timeout: 10,
 ledrgb: color,
 ledmode: 0,
 buzzer: 0
 };
 const response = await lightApi.lightTag(data);
 if (response.resultCode === 10) {
 ElMessage.success('点灯成功');
 }
 else {
 ElMessage.error('点灯失败：' + response.resultMsg);
 }
 }
 catch (error) {
 ElMessage.error('点灯失败：' + error.message);
 }
 finally {
 loading.value = false;
 }
};
// 关闭灯光
const turnOffLight = async () => {
 if (!form.mac) {
 ElMessage.warning('请选择目标标签');
 return;
 }
 loading.value = true;
 try {
 const data = {
 mac: form.mac,
 lednum: '255',
 timeout: 1,
 ledrgb: '000000',
 ledmode: 0,
 buzzer: 0
 };
 const response = await lightApi.lightTag(data);
 if (response.resultCode === 10) {
 ElMessage.success('灯光已关闭');
 }
 else {
 ElMessage.error('关闭失败：' + response.resultMsg);
 }
 }
 catch (error) {
 ElMessage.error('关闭失败：' + error.message);
 }
 finally {
 loading.value = false;
 }
};
// 批量点灯
const batchLight = async () => {
 if (selectedMacs.value.length === 0) {
 ElMessage.warning('请选择要点灯的标签');
 return;
 }
 loading.value = true;
 let successCount = 0;
 try {
 for (const mac of selectedMacs.value) {
 try {
 const data = {
 mac: mac,
 lednum: form.lednum,
 timeout: form.timeout,
 ledrgb: form.ledrgb,
 ledmode: form.ledmode,
 buzzer: form.buzzer
 };
 await lightApi.lightTag(data);
 successCount++;
 }
 catch (error) {
 console.error(`标签 ${mac} 点灯失败:`, error);
 }
 }
 ElMessage.success(`批量点灯完成，成功 ${successCount}/${selectedMacs.value.length}`);
 }
 catch (error) {
 ElMessage.error('批量点灯失败：' + error.message);
 }
 finally {
 loading.value = false;
 }
};
// 页面加载时恢复数据
onMounted(() => {
 const savedForm = storage.get('lightTest.form');
 if (savedForm) {
 Object.assign(form, savedForm);
 }
 loadTags();
});
// 定时保存到localStorage
const saveToStorage = () => {
 storage.set('lightTest.form', form);
};
setInterval(saveToStorage, 3000);
</script>

<style scoped>
.light-test-page {
  padding: 20px;
}

.color-picker-wrapper {
  display: flex;
  align-items: center;
  gap: 10px;
}

.color-value {
  font-family: monospace;
  font-size: 14px;
  color: #666;
}

.quick-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.filter-bar {
  margin-bottom: 10px;
}

.batch-actions {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #eee;
}

:deep(.selected-row) {
  background-color: #e6f7ff !important;
}
</style>
