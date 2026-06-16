# 屏幕刷新页面：发送模式方案

## 一、需求概述

在屏幕刷新页面（ScreenRefresh.vue）增加发送模式选择，支持三种模式：
- **单个模式**：当前默认模式，逐个发送标签请求（不等待回调）
- **批量模式**：一次性发送所有勾选标签，请求体为标签对象数组
- **排队模式**：逐个发送，发完一个等待收到回调结果后再发下一个

## 二、当前架构分析

### 2.1 现有发送流程

```
前端 ScreenRefresh.vue
  executeRefresh() / executeLight()
    ├── taskApi.createTask()         创建任务记录
    ├── for (const tag of tags)      逐个循环发送
    │     ├── screenApi.updateScreen(data)  每个标签调用一次接口
    │     └── 标记 tag.updateStatus = 'sent'
    └── setTimeout(10min)           整体超时处理
```

### 2.2 后端代理逻辑 ([proxy.py](file:///f:/pick/AI项目/PtlTestSystem/backend/app/api/proxy.py#L72-L77))

```python
# 现有包装逻辑：仅当请求体是单个 dict 时才包装为数组
if body and isinstance(body, dict) and not isinstance(body, list):
    body = [body]
```

这个逻辑天然支持批量模式：当请求体是数组 `[{...}, {...}]` 时不会被再次包装。

### 2.3 回调处理

- 后端回调节点：`POST /api/callback/updateTagResult`（刷屏）和 `/api/callback/ctrlShelfIndicatorResult`（点灯）
- 回调通过 WebSocket 广播到前端
- 前端 `handleCallbackResult()` 根据 MAC 地址匹配标签并更新状态
- 回调独立到达，与发送顺序无关

## 三、方案设计

### 3.1 UI 设计

在执行按钮上方（亮灯配置区域下方）增加发送模式选择：

```
┌──────────────────────────────────────────────┐
│ 发送模式:  ○ 单个模式  ○ 批量模式  ○ 排队模式   │
├──────────────────────────────────────────────┤
│ [执行刷屏]  [执行点灯]                        │
└──────────────────────────────────────────────┘
```

- 使用 `el-radio-group` 实现
- 默认选中"单个模式"
- 选择状态保存到 `form` 对象中，随其他配置持久化到 localStorage

### 3.2 三种模式对比

| 特性 | 单个模式 | 批量模式 | 排队模式 |
|------|----------|----------|----------|
| 请求次数 | N次（标签数） | 1次 | N次 |
| 请求体格式 | 单个对象 | 对象数组 | 单个对象 |
| 等待回调 | 不等待 | 不等待 | 等待上一个完成再发 |
| 后端改动 | 无 | 无（代理已支持数组） | 无 |
| 前端改动 | 无（保持现状） | 中等 | 较大（需要 Promise 等待机制） |
| 适合场景 | 标签数少 | 标签数多，追求速度 | 需要确认每个标签结果 |

### 3.3 单个模式（保持现状）

当前代码不变，作为默认模式。

### 3.4 批量模式

**前端** ([ScreenRefresh.vue](file:///f:/pick/AI项目/PtlTestSystem/frontend/src/views/ScreenRefresh.vue))：

新增 `executeBatchRefresh()` 和 `executeBatchLight()` 函数：

```javascript
const executeBatchRefresh = async () => {
  // ... 校验、重置统计、创建任务（同现有逻辑）
  
  // 构建数组请求体
  const tagsData = multipleSelection.value.map(tag => ({
    mac: tag.mac,
    mappingtype: form.mappingtype,
    styleid: form.styleid,
    ledrgb: tag.ledrgb || form.ledrgb,
    ledstate: tag.ledstate || '0',
    outtime: tag.outtime || form.outtime.toString(),
    cmdtoken: cmdtoken,
    ...tag.customFields
  }))

  try {
    // 一次发送所有标签
    const response = await screenApi.updateScreen(tagsData, config.updateScreenPath)
    
    if (response && response.resultCode === 10) {
      // 全部发送成功
      multipleSelection.value.forEach(tag => {
        tag.updateStatus = 'sent'
      })
      updateStats.sent = tagsData.length
      updateStats.pending = tagsData.length
      // 批量更新任务 sent_count
      await taskApi.updateTaskStats(cmdtoken, { 
        field: 'sent_count', 
        increment: tagsData.length 
      })
    } else {
      // 请求整体失败，所有标签标记失败
      multipleSelection.value.forEach(tag => {
        tag.updateStatus = 'failed'
      })
      updateStats.failed = tagsData.length
    }
  } catch (error) {
    // 网络错误，所有标签标记失败
    multipleSelection.value.forEach(tag => {
      tag.updateStatus = 'failed'
    })
    updateStats.failed = tagsData.length
  }
  
  // 超时处理等与单次模式相同
}
```

**后端**：[proxy.py](file:///f:/pick/AI项目/PtlTestSystem/backend/app/api/proxy.py#L72-L77) 无需修改。当请求体是数组 `[{...}, {...}]` 时，`isinstance(body, list)` 为 True，不会被包装为 `[[{...}, {...}]]`，而是直接转发 `[{...}, {...}]` 给 PTL 系统。

**关键点**：
- 前端直接将数组传给 `screenApi.updateScreen()`，不经过循环
- 后端代理自动识别数组不做包装，转发给 PTL 系统
- PTL 系统返回的结果格式不同（可能是数组或含总数的结果），但回调仍按每个标签独立到达
- 批量模式的任务记录仍创建一条，统计更新在一次操作中完成

### 3.5 排队模式

这是最复杂的模式，需要等待前一个标签的回调到达后才发送下一个。

**核心机制**：Promise + 回调映射表

```javascript
// 全局回调等待映射：{ mac: { resolve, reject, timer } }
const callbackWaiters = new Map()
```

**修改 `handleCallbackResult`**（[ScreenRefresh.vue](file:///f:/pick/AI项目/PtlTestSystem/frontend/src/views/ScreenRefresh.vue#L413-L461)）：

在现有回调处理逻辑中增加 Promise 解析：

```javascript
// 在 handleCallbackResult 末尾增加：
if (callbackWaiters.has(mac)) {
  const waiter = callbackWaiters.get(mac)
  clearTimeout(waiter.timer)
  callbackWaiters.delete(mac)
  if (success) {
    waiter.resolve({ mac, success: true })
  } else {
    waiter.resolve({ mac, success: false })
  }
}
```

**新增 `waitForCallback()` 工具函数**：

```javascript
const waitForCallback = (mac, timeoutSec = 30) => {
  return new Promise((resolve) => {
    const timer = setTimeout(() => {
      callbackWaiters.delete(mac)
      resolve({ mac, success: false, timeout: true })
    }, timeoutSec * 1000)
    callbackWaiters.set(mac, { resolve, timer })
  })
}
```

**新增 `executeSequentialRefresh()` 函数**：

```javascript
const executeSequentialRefresh = async () => {
  // ... 校验、重置统计、创建任务

  const tags = multipleSelection.value
  for (let i = 0; i < tags.length; i++) {
    const tag = tags[i]
    tag.updateStatus = 'updating'
    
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
      }
      
      const response = await screenApi.updateScreen(data, config.updateScreenPath)
      
      if (response && response.resultCode === 10) {
        tag.updateStatus = 'sent'
        updateStats.sent++
        updateStats.pending++
        await taskApi.updateTaskStats(cmdtoken, { field: 'sent_count', increment: 1 })
        
        // ★ 等待回调结果
        const result = await waitForCallback(tag.mac, 30) // 每个标签等30秒
        
        if (result.success) {
          tag.updateStatus = 'success'
          updateStats.success++
          updateStats.pending--
          await taskApi.updateTaskStats(cmdtoken, { field: 'success_count', increment: 1 })
        } else if (result.timeout) {
          tag.updateStatus = 'timeout'
          updateStats.failed++ 
          updateStats.pending--
          await taskApi.updateTaskStats(cmdtoken, { field: 'timeout_count', increment: 1 })
        } else {
          tag.updateStatus = 'failed'
          updateStats.failed++
          updateStats.pending--
          await taskApi.updateTaskStats(cmdtoken, { field: 'failed_count', increment: 1 })
        }
      } else {
        tag.updateStatus = 'failed'
        updateStats.failed++
        await taskApi.updateTaskStats(cmdtoken, { field: 'failed_count', increment: 1 })
        // API 发送失败，继续下一个（不等回调）
      }
    } catch (error) {
      tag.updateStatus = 'failed'
      updateStats.failed++
      // 网络错误，继续下一个
    }
  }
  
  // 所有标签处理完成
  storage.remove('screenRefresh.currentTaskId')
  await taskApi.completeTask(cmdtoken, ...)
}
```

**排队模式对比当前模式的关键区别**：
- 当前模式：发送标签1（标记sent）→ 发送标签2（标记sent）→ ... → 全部发送完毕后等回调。回调独立返回，谁先到达先更新谁。
- 排队模式：发送标签1 → 等回调1 → 更新结果 → 发送标签2 → 等回调2 → 更新结果 → ...

### 3.6 主执行函数重构

将现有的 `executeRefresh()` 和 `executeLight()` 改为模式分发函数：

```javascript
const executeRefresh = async () => {
  switch (sendMode.value) {
    case 'batch':
      return executeBatchRefresh()
    case 'sequential':
      return executeSequentialRefresh()
    default:
      return executeSingleRefresh()  // 原逻辑重命名
  }
}
```

`executeLight()` 同理。

## 四、需要修改的文件

| 文件 | 修改内容 |
|------|----------|
| [ScreenRefresh.vue](file:///f:/pick/AI项目/PtlTestSystem/frontend/src/views/ScreenRefresh.vue) | ①增加模式选择UI ②增加`sendMode`响应式变量 ③重构executeRefresh/executeLight为模式分发 ④新增executeBatchRefresh/executeBatchLight ⑤新增executeSequentialRefresh/executeSequentialLight ⑥新增callbackWaiters映射和waitForCallback函数 ⑦修改handleCallbackResult增加Promise解析 ⑧持久化sendMode到localStorage |
| [proxy.py](file:///f:/pick/AI项目/PtlTestSystem/backend/app/api/proxy.py) | 无需修改（代理逻辑已支持数组请求体） |
| [index.js](file:///f:/pick/AI项目/PtlTestSystem/frontend/src/api/index.js) | 无需修改（现有API方法已足够） |

## 五、状态持久化

- `sendMode` 存入 `form` 对象（如 `form.sendMode`），随 `saveToStorage` 定时器自动持久化
- 页面刷新时从 localStorage 恢复 `sendMode` 选择
- 排队模式中 `callbackWaiters` 是运行时数据，页面刷新后需要重新建立（但排队模式刷新后可降级处理：通过 `restoreTaskState()` 从数据库恢复最终状态）

## 六、验证步骤

1. 启动前端开发服务器，打开屏幕刷新页面
2. 选择模板，勾选若干标签
3. 切换为"单个模式"，执行刷屏，确认与之前行为一致
4. 切换为"批量模式"，执行刷屏，打开浏览器 DevTools Network 面板确认只发了一次请求，请求体为数组
5. 切换为"排队模式"，执行刷屏，观察标签状态逐个变化（发送标签1→等回调→标签1变成功→发送标签2→...）
6. 刷新页面，确认统计和状态正确恢复
7. 点灯操作同样测试三种模式
