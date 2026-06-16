# ScreenRefresh 状态持久化方案

## 方案选择：存数据库

数据已经在 `tasks` 表中（`sent_count`/`success_count`/`failed_count`/`timeout_count`/`tag_results_json`），无需新建表。只需：

1. `currentTaskId` 存 `localStorage` → 页面刷新后能找回任务
2. `onMounted` 时检查是否有活跃任务 → 调 `taskApi.getTask()` 恢复数据
3. 重新建立 WebSocket → 继续接收回调

## 实施步骤

### Step 1：ScreenRefresh.vue — currentTaskId 持久化到 localStorage

- 设置 `currentTaskId.value = cmdtoken` 时同步写入 `localStorage`
- 任务正常完成（`pending === 0`）或超时完成后清除 `localStorage`
- "重置"按钮也清除

### Step 2：ScreenRefresh.vue — onMounted 恢复任务状态

```javascript
const savedTaskId = storage.get('screenRefresh.currentTaskId')
if (savedTaskId) {
  const task = await taskApi.getTask(savedTaskId)
  if (task && task.status === 'running') {
    // 恢复 updateStats
    updateStats.total = task.total_count
    updateStats.sent = task.sent_count
    updateStats.success = task.success_count
    updateStats.failed = task.failed_count
    updateStats.pending = task.sent_count - task.success_count - task.failed_count - task.timeout_count
    currentTaskId.value = savedTaskId
    
    // 恢复标签 updateStatus（用 tag_results_json）
    task.tag_results.forEach(r => {
      const tag = allTags.value.find(t => t.mac === r.mac)
      if (tag) {
        tag.updateStatus = mapResultToStatus(r.result) // pending→sent, success→success, failed→failed, timeout→timeout
      }
    })
  } else {
    storage.remove('screenRefresh.currentTaskId')
  }
}
```

### Step 3：ScreenRefresh.vue — executeRefresh/executeLight 保存 taskId

- 在 `currentTaskId.value = cmdtoken` 后加 `storage.set('screenRefresh.currentTaskId', cmdtoken)`

### Step 4：ScreenRefresh.vue — handleCallbackResult 清理 taskId

- 任务完成（success + failed = total）或超时时，`storage.remove('screenRefresh.currentTaskId')`

### Step 5：ScreenRefresh.vue — 重置按钮清理

- `resetAll()` 中加 `storage.remove('screenRefresh.currentTaskId')`

### 涉及文件

| 文件 | 变更 |
|------|------|
| [ScreenRefresh.vue](file:///f:/pick/AI项目/PtlTestSystem/frontend/src/views/ScreenRefresh.vue) | 1) currentTaskId 存 localStorage 2) onMounted 恢复 3) 完成/重置时清理 |

## 数据流

```
任务开始:
  currentTaskId → localStorage + 后端 Task

页面刷新:
  onMounted → 读 localStorage → taskApi.getTask() → 恢复 updateStats + tag.updateStatus

任务完成/重置:
  清除 localStorage 中的 currentTaskId
```

## 数据库方案 vs 其他方案

| 方案 | 优点 | 缺点 |
|------|------|------|
| **存数据库（推荐）** | 数据已有，零新增；后端重启不丢 | 需一次 API 调用恢复 |
| localStorage | 即时，无网络请求 | 刷新保留，重启浏览器丢失；需实时同步 |
| IndexedDB | 容量大 | 过度设计 |

采用数据库方案 — 数据已在 `tasks` 表中，改动最小。
