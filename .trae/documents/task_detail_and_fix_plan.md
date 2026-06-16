# 任务详情增强 & 成功率修复方案

## 一、根因分析：成功率始终为 0

### 问题链路

```
executeRefresh 发送命令
  → 前端 API 返回成功 → 调用 taskApi.updateTaskStats(cmdtoken, "sent_count")  ✅ 正确
  → 前端 API 返回失败 → 调用 taskApi.updateTaskStats(cmdtoken, "failed_count")  ✅ 正确

PTL 回调 → backend callback.py
  → 调用 update_task_stats(db, cmdtoken, "success_count")
  → 但 PTL 回传 cmdtoken = "cmd"（字面量），不是时间戳
  → get_task(db, "cmd") 返回 None → 统计落库失败 ❌

前端 handleCallbackResult
  → 用 MAC 匹配标签 → 更新 tag.updateStatus  ✅ 前端 UI 正确
  → 更新 updateStats  ✅ 前端统计面板正确
  → BUT 没有调用 taskApi.updateTaskStats 同步后端 ❌
  → pending === 0 时调用 taskApi.completeTask ✅ 但 success/failed 仍是 0
```

**结果**：数据库中 `success_count` 和 `failed_count` 始终为 0，只有 `sent_count` 有值。30 秒超时后 `timeout_count` 填充，任务标记为 `partial`。

### 修复方案

在 `handleCallbackResult` 中，每处理一个标签的回调时，同步调用 `taskApi.updateTaskStats` 更新后端数据库：

```javascript
if (success) {
  tag.updateStatus = 'success';
  updateStats.success++;
  try { await taskApi.updateTaskStats(currentTaskId.value, { field: 'success_count', increment: 1 }); } catch (e) {}
} else {
  tag.updateStatus = 'failed';
  updateStats.failed++;
  try { await taskApi.updateTaskStats(currentTaskId.value, { field: 'failed_count', increment: 1 }); } catch (e) {}
}
```

同时前后端都绕过 PTL 的 cmdtoken（因为 PTL 不返回正确值），改用前端 `currentTaskId` 匹配任务。

---

## 二、超时时间调整

| 当前值 | 修改为 | 原因 |
|--------|--------|------|
| 30,000ms (30秒) | 600,000ms (10分钟) | 标签更新速度慢，30秒内大量标签尚未开始更新 |

涉及文件：[ScreenRefresh.vue](file:///f:/pick/AI项目/PtlTestSystem/frontend/src/views/ScreenRefresh.vue) 中的 `setTimeout(..., 30000)` 改为 `setTimeout(..., 600000)`。

---

## 三、每个标签的详细记录

### 数据存储

在 Task 模型中新增 `tag_results_json` TEXT 字段，存储每个标签的详细结果：

```json
[
  {
    "mac": "99.80.27.88",
    "start_time": "2026-06-16T11:20:30.123",   // API请求时间
    "end_time": "2026-06-16T11:21:05.456",       // 收到回调时间
    "result": "success",                          // success / failed / timeout
    "message": "Data Success"                     // 回调返回的消息
  },
  ...
]
```

### 时间记录

| 时间点 | 记录位置 | 值 |
|--------|----------|-----|
| `start_time` | `executeRefresh` / `executeLight` 发送 API 请求时 | `new Date().toISOString()` |
| `end_time` | `handleCallbackResult` 收到回调时 | `new Date().toISOString()` (来自 callback `timestamp`) |

### 前端展示

在 TaskHistory.vue 的详情弹窗中，标签列表从简单的 `<el-tag>` 列表改为表格：

| MAC | 开始时间 | 结束时间 | 耗时 | 结果 |
|-----|----------|----------|------|------|
| 99.80.27.88 | 11:20:30 | 11:21:05 | 35s | 成功 |
| 99.96.19.64 | 11:20:30 | 11:22:10 | 100s | 成功 |

### 数据写入时机

- `executeRefresh`/`executeLight`：API 发送时记录 `start_time`，初始 `result = "pending"`
- `handleCallbackResult`：收到回调时补充 `end_time`，更新 `result = "success"/"failed"`
- 超时处理：超时时将仍为 `"pending"` 的标签设为 `result = "timeout"`
- `completeTask`：任务完成时将 `tag_results_json` 写入数据库

---

## 四、性能影响评估

| 维度 | 影响 | 说明 |
|------|------|------|
| 数据库存储 | 极低 | 100 个标签的 JSON 约 5-8KB，万次任务约 50-80MB |
| 查询性能 | 极低 | task_id 有唯一索引，单次查询 < 1ms |
| 前端渲染 | 低 | 详情弹窗仅在点击时加载单个任务的数据 |
| 实时回调处理 | 低 | 每个回调多加一个 updateTaskStats API 调用（异步） |
| 内存 | 极低 | allTags 数组中每个标签多 2 个字段（startTime, endTime） |

**结论**：性能影响可忽略不计，不会影响系统正常运行。

---

## 五、实施步骤

### Step 1：修复成功率统计
- [ ] 1.1 `ScreenRefresh.vue` `handleCallbackResult` 中，每个标签状态变更时调用 `taskApi.updateTaskStats`
- [ ] 1.2 `handleCallbackResult` 改为 async 函数
- [ ] 1.3 同样在超时处理中调用 `taskApi.updateTaskStats` 更新 timeout_count
- [ ] 1.4 `callback.py` 中 `except: pass` 加 `logger.warning`

### Step 2：超时时间调整
- [ ] 2.1 `executeRefresh` 和 `executeLight` 中 `setTimeout` 从 30000 改为 600000

### Step 3：数据库模型扩展
- [ ] 3.1 `database.py` Task 模型新增 `tag_results_json` TEXT 字段

### Step 4：前端记录每个标签的详细数据
- [ ] 4.1 `executeRefresh`/`executeLight` 中 API 发送时记录 `startTime`
- [ ] 4.2 `handleCallbackResult` 中记录 `endTime` 和 `result`
- [ ] 4.3 `completeTask` 时将标签结果写入 `tag_results_json`
- [ ] 4.4 超时处理中为未完成的标签补充结果

### Step 5：后端 Task API 更新
- [ ] 5.1 `task.py` 创建任务时支持传入 `tag_results`
- [ ] 5.2 `crud.py` 新增 `update_task_results` 函数
- [ ] 5.3 `complete_task` 支持传入 `tag_results_json`

### Step 6：TaskHistory.vue 展示增强
- [ ] 6.1 详情弹窗中标签列表改为表格展示
- [ ] 6.2 表格列：MAC、开始时间、结束时间、耗时、结果

---

## 六、涉及文件

| 文件 | 操作 | 说明 |
|------|------|------|
| `frontend/src/views/ScreenRefresh.vue` | 修改 | 1) handleCallbackResult 加 updateTaskStats 2) 超时改 600s 3) 记录 tag startTime/endTime 4) completeTask 时写 tag_results |
| `frontend/src/views/TaskHistory.vue` | 修改 | 详情弹窗表格化展示每个标签结果 |
| `frontend/src/api/index.js` | 修改 | taskApi.completeTask 支持传 tag_results 参数 |
| `backend/app/models/database.py` | 修改 | Task 模型加 tag_results_json 字段 |
| `backend/app/models/crud.py` | 修改 | 新增 update_task_results；complete_task 支持 tag_results |
| `backend/app/api/task.py` | 修改 | complete_task 接口支持 tag_results |
| `backend/app/api/callback.py` | 修改 | except:pass 加 logger.warning + 补充 ctrlShelfIndicatorResult 的 cmdtoken |
