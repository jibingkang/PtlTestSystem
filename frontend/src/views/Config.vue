<template>
  <div class="config-page">
    <el-card>
      <template #header>
        <span>系统配置</span>
      </template>

      <el-form :model="configForm" label-width="150px">
        <el-form-item label="PTL系统地址" required>
          <el-input
            v-model="configForm.PTL_BASE_URL"
            placeholder="输入PTL系统API地址"
          />
        </el-form-item>

        <el-form-item label="服务端口" required>
          <el-input-number
            v-model="configForm.SERVER_PORT"
            :min="1"
            :max="65535"
          />
        </el-form-item>

        <el-form-item label="回调URL" required>
          <el-input
            v-model="configForm.CALLBACK_URL"
            placeholder="输入回调URL"
          />
        </el-form-item>

        <el-divider content-position="left">PTL接口路径配置</el-divider>

        <el-form-item label="控制货架指示器接口">
          <el-input
            v-model="configForm.CTRL_SHELF_INDICATOR_PATH"
            placeholder="控制货架指示器接口路径"
          />
          <span class="el-form-item__help">用于批量点灯操作</span>
        </el-form-item>

        <el-form-item label="模板刷新屏幕接口">
          <el-input
            v-model="configForm.UPDATE_SCREEN_PATH"
            placeholder="模板刷新屏幕接口路径"
          />
          <span class="el-form-item__help">用于刷屏操作</span>
        </el-form-item>

        <el-form-item label="单独点灯接口">
          <el-input
            v-model="configForm.LIGHT_TAGS_LED_PATH"
            placeholder="单独点灯接口路径"
          />
          <span class="el-form-item__help">用于单个标签点灯操作</span>
        </el-form-item>

        <el-form-item label="Base64图片刷新接口">
          <el-input
            v-model="configForm.REFRESH_SCREEN_BY_IMG_PATH"
            placeholder="Base64图片刷新接口路径"
          />
          <span class="el-form-item__help">用于图片刷屏操作</span>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="saveConfig" :loading="saving">
            保存配置
          </el-button>
          <el-button @click="loadConfig">
            刷新配置
          </el-button>
          <el-button @click="applyToPTL" :loading="applying">
            应用到PTL系统
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 回调端点信息 -->
    <el-card style="margin-top: 20px;">
      <template #header>
        <span>回调端点列表</span>
      </template>

      <el-table :data="callbackEndpoints" stripe style="width: 100%">
        <el-table-column prop="type" label="类型" width="150" />
        <el-table-column prop="description" label="说明" width="150" />
        <el-table-column prop="url" label="URL">
          <template #default="scope">
            <el-input
              :value="scope.row.url"
              readonly
              style="width: 400px"
            />
          </template>
        </el-table-column>
        <el-table-column prop="method" label="方法" width="100">
          <template #default="scope">
            <el-tag type="success">{{ scope.row.method }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { configApi } from '../api'

const configForm = reactive({
  PTL_BASE_URL: '',
  SERVER_PORT: 3000,
  CALLBACK_URL: '',
  CTRL_SHELF_INDICATOR_PATH: '',
  UPDATE_SCREEN_PATH: '',
  LIGHT_TAGS_LED_PATH: '',
  REFRESH_SCREEN_BY_IMG_PATH: ''
})

const callbackEndpoints = ref([])
const saving = ref(false)
const applying = ref(false)

const loadConfig = async () => {
  try {
    const response = await configApi.getConfig()
    // 后端返回的数据结构是 {resultCode, resultMsg, data}
    const data = response.data || response
    configForm.PTL_BASE_URL = data.ptl_base_url || data.PTL_BASE_URL || ''
    configForm.SERVER_PORT = data.server_port || data.SERVER_PORT || 3000
    configForm.CALLBACK_URL = data.callback_url || data.CALLBACK_URL || ''
    configForm.CTRL_SHELF_INDICATOR_PATH = data.ctrl_shelf_indicator_path || data.CTRL_SHELF_INDICATOR_PATH || ''
    configForm.UPDATE_SCREEN_PATH = data.update_screen_path || data.UPDATE_SCREEN_PATH || ''
    configForm.LIGHT_TAGS_LED_PATH = data.light_tags_led_path || data.LIGHT_TAGS_LED_PATH || ''
    configForm.REFRESH_SCREEN_BY_IMG_PATH = data.refresh_screen_by_img_path || data.REFRESH_SCREEN_BY_IMG_PATH || ''
  } catch (error) {
    ElMessage.error('加载配置失败: ' + error.message)
  }
}

const saveConfig = async () => {
  saving.value = true
  try {
    const response = await configApi.updateConfig(configForm)
    if (response.resultCode === 10) {
      ElMessage.success(response.resultMsg)
    } else {
      ElMessage.error(response.resultMsg)
    }
  } catch (error) {
    ElMessage.error('保存配置失败: ' + error.message)
  } finally {
    saving.value = false
  }
}

const applyToPTL = async () => {
  applying.value = true
  try {
    const response = await configApi.applyToPTL()
    if (response.resultCode === 10) {
      ElMessage.success(response.resultMsg)
    } else {
      ElMessage.warning(response.resultMsg)
    }
    
    // 显示详细结果
    if (response.datalist) {
      response.datalist.forEach(item => {
        if (item.success) {
          ElMessage.success(`${item.type}: 配置成功`)
        } else {
          ElMessage.error(`${item.type}: ${item.message}`)
        }
      })
    }
  } catch (error) {
    ElMessage.error('应用配置失败: ' + error.message)
  } finally {
    applying.value = false
  }
}

const loadCallbackEndpoints = async () => {
  try {
    const response = await configApi.getCallbackEndpoints()
    if (response.datalist) {
      callbackEndpoints.value = response.datalist
    }
  } catch (error) {
    console.error('加载回调端点失败:', error)
  }
}

onMounted(() => {
  loadConfig()
  loadCallbackEndpoints()
})
</script>

<style scoped>
.config-page {
  padding: 20px;
}
</style>
