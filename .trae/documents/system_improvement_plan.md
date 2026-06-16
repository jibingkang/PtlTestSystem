# PtlTestSystem 完善与批次任务管理方案

## 一、当前系统待完善项

### 1.1 代码缺陷（需修复）

| # | 文件 | 问题 | 影响 |
|---|------|------|------|
| 1 | `backend/main.py` L140-148 | `/api/config` 端点引用了不存在的 `settings.CALLBACK_PORT`，且与 `config.py` 路由器的 `GET /api/config` 冲突（FastAPI 会按注册顺序，第一个生效） | 访问该端点会抛 AttributeError |
| 2 | `frontend/src/views/ScreenRefresh.vue` L355 | `importText` 变量声明但未被使用 | 冗余代码 |
| 3 | `frontend/src/views/ScreenRefresh.vue` L324 | `ElDialog`、`ElUpload` 显式导入多余（Element Plus 全局注册） | 冗余代码 |
| 4 | `frontend/src/views/ScreenRefresh.vue` L392-397 | WebSocket `onmessage` JSON 解析失败被静默吞掉（空 catch） | 调试困难 |
| 5 | `frontend/src/views/ScreenRefresh.vue` L399 | WebSocket `onerror` 为空函数，无反馈 | 连接问题无法感知 |
| 6 | `frontend/src/views/StyleManage.vue` L273 | `filterStyles` 函数体为空，点击"查询"按钮无效果 | 功能残缺 |
| 7 | `frontend/src/views/ScreenRefresh.vue` L642 | 局部 `const ws` 遮蔽模块级 `let ws`(WebSocket) | 变量名混淆 |

### 1.2 功能完善建议

| # | 描述 | 优先级 |
|---|------|--------|
| A | 导入 Excel 无字段校验（如 MAC 格式） | 中 |
| B | 各页面 `loadConfig` / `loadLogs` 失败时仅 `console.error`，无用户提示 | 低 |
| C | `log_service.clear()` 只清内存，不清磁盘日志文件 | 低 |

---

## 二、批次任务管理方案

### 2.1 需求理解

当前刷屏/点灯操作是"即发即忘"模式，执行结果依赖 WebSocket 回调实时判断。用户希望将每次批量操作抽象为一个"任务"，可以：
- 查看历史任务记录（哪次操作了什么）
- 查看每次任务的成功/失败/超时统计
- 查看任务的开始和结束时间

### 2.2 数据模型设计

在 `backend/app/models/database.py` 中新增 `Task` 模型：

```python
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(32), unique=True, index=True, comment="任务唯一ID(毫秒时间戳)")
    type = Column(String(32), nullable=False, comment="任务类型: refresh / light")
    description = Column(String(200), comment="描述: 刷屏 / 点灯")
    cmdtoken = Column(String(32), comment="指令token，用于回调匹配")
    style_id = Column(Integer, comment="使用的模板ID")
    style_name = Column(String(100), comment="模板名称")
    
    total_count = Column(Integer, default=0, comment="总标签数")
    sent_count = Column(Integer, default=0, comment="已发送数")
    success_count = Column(Integer, default=0, comment="成功数(回调确认)")
    failed_count = Column(Integer, default=0, comment="失败数(含超时)")
    timeout_count = Column(Integer, default=0, comment="超时数")
    
    tags_json = Column(Text, comment="标签MAC列表 JSON")
    status = Column(String(20), default="running", comment="running / completed / partial")
    
    created_at = Column(DateTime, default=func.now(), comment="任务开始时间")
    finished_at = Column(DateTime, comment="任务结束时间")
```

**字段说明**：

| 字段 | 含义 |
|------|------|
| `task_id` | 毫秒时间戳做唯一标识（如 `1687500000000`） |
| `type` | refresh / light |
| `cmdtoken` | 与 ScreenRefresh 中生成的 cmdtoken 一致，用于匹配 |
| `style_id/name` | 便于回顾用了哪个模板 |
| `total_count` | 勾选的标签总数 |
| `sent_count` | API 请求发送成功的数量 |
| `success_count` | 收到回调 result=true 的数量 |
| `failed_count` | 收到回调 result=false + API 发送失败的数量 |
| `timeout_count` | 超时未收到回调的数量（30 秒后判定） |
| `status` | running → completed（全部回调完成）/ partial（部分超时/失败） |
| `finished_at` | 所有回调处理完毕或超时后的时间 |

### 2.3 后端 API 设计

在 `backend/app/api/` 下新增 `task.py`，挂载到 `main.py`：

| 方法 | 路由 | 说明 |
|------|------|------|
| POST | `/api/tasks` | 前端发起任务时创建（传入 type/cmdtoken/style_id/style_name/total_count/tags） |
| PUT | `/api/tasks/{task_id}` | WebSocket 回调处理后更新统计数据（增量） |
| GET | `/api/tasks` | 获取任务列表（分页 + 按类型筛选） |
| GET | `/api/tasks/{task_id}` | 获取单个任务详情 |
| DELETE | `/api/tasks/{task_id}` | 删除任务 |

**创建任务 (POST)**：
```json
{
  "type": "refresh",
  "cmdtoken": "1687500000001",
  "style_id": 43,
  "style_name": "2.9-拣货模板单列",
  "total_count": 10,
  "tags": ["99.80.27.88", "99.96.19.64"]
}
```

**更新任务 (PUT)** → 由 `callback.py` 在收到回调时调用：
```json
{
  "field": "success_count",   // 或 "failed_count"
  "increment": 1              // 增量
}
```

**任务列表响应**：
```json
{
  "tasks": [...],
  "total": 50,
  "page": 1,
  "page_size": 20
}
```

### 2.4 前端设计

#### 2.4.1 在 ScreenRefresh.vue 中集成

| 阶段 | 操作 |
|------|------|
| 用户点击"执行刷屏/点灯" | 调用 `POST /api/tasks` 创建任务，记录 task_id |
| API 发送完成后 | 不更新 tasks，保持 running |
| WebSocket 收到回调 | `handleCallbackResult` 中额外调用 `PUT /api/tasks/{task_id}` 增量更新计数 |
| 所有标签处理完毕（success + failed + sent = total） | 调用 `PUT /api/tasks/{task_id}` 更新 `status=completed` 和 `finished_at` |
| 超时触发 | 调用 `PUT /api/tasks/{task_id}` 将剩余 pending → timeout_count，`status=partial` |

**需要修改的函数**：
- `executeRefresh` / `executeLight`：开头调用 POST 创建任务
- `handleCallbackResult`：每次处理回调时，PUT 更新任务统计
- 超时 `setTimeout` 回调：最终更新任务状态
- 新增 `completeTask()` 函数：检查是否所有标签已处理完毕

#### 2.4.2 任务历史页面

新增 `TaskHistory.vue` 页面，路由 `/tasks`，功能：

| 组件 | 说明 |
|------|------|
| 筛选栏 | 按类型（刷屏/点灯）、时间范围筛选 |
| 表格 | 任务ID、类型、模板、总数/成功/失败/超时、开始时间、结束时间、状态标签 |
| 详情弹窗 | 点击行展开显示标签 MAC 列表及每个标签的最终状态 |

### 2.5 数据流

```
用户点击"执行" 
  → executeRefresh() 
  → POST /api/tasks 创建任务（running）
  → 循环 send API
  → API 返回成功 → tag.status='sent'
  → PTL 回调 
  → WebSocket 收到 updateTagResult/ctrlShelfIndicatorResult
  → handleCallbackResult() 更新 tag.status='success'/'failed'
  → PUT /api/tasks/{id} 增量更新统计
  → completeTask() 检查是否全完成 → PUT /api/tasks/{id} status='completed'
  
超时 (30s):
  → 剩余 sent 标签 → 'timeout'
  → PUT /api/tasks/{id} status='partial'
```

### 2.6 CRUD 扩展

在 `backend/app/models/crud.py` 中新增 Task 相关操作：

- `create_task(db, task_data)` → 创建任务
- `update_task_stats(db, task_id, field, increment)` → 增量更新统计字段
- `complete_task(db, task_id, status)` → 更新状态和结束时间
- `get_tasks(db, type, page, page_size)` → 分页查询
- `get_task(db, task_id)` → 单任务详情
- `delete_task(db, task_id)` → 删除

---

## 三、实施步骤

### Step 1：修复代码缺陷
- [ ] 1.1 删除 `main.py` L140-148 重复的 `/api/config` 端点
- [ ] 1.2 删除 `ScreenRefresh.vue` 中未使用的 `importText`
- [ ] 1.3 删除 `ScreenRefresh.vue` 中多余的 `ElDialog, ElUpload` 导入
- [ ] 1.4 `ScreenRefresh.vue` WebSocket 错误处理加 `console.warn`
- [ ] 1.5 修复 `StyleManage.vue` `filterStyles` 函数
- [ ] 1.6 重命名 Excel 导出中的 `ws` 为 `worksheet`

### Step 2：后端 Task 模型
- [ ] 2.1 `database.py` 新增 `Task` 模型
- [ ] 2.2 `crud.py` 新增 Task CRUD 函数
- [ ] 2.3 数据库迁移（`create_tables` 中注册 Task）

### Step 3：后端 Task API
- [ ] 3.1 创建 `backend/app/api/task.py`，实现 CRUD 路由
- [ ] 3.2 `main.py` 注册 task router
- [ ] 3.3 `callback.py` 在回调处理中调用 `update_task_stats`

### Step 4：前端 Task 集成
- [ ] 4.1 `api/index.js` 新增 `taskApi` 模块
- [ ] 4.2 `ScreenRefresh.vue` 在执行时创建任务、回调时更新任务
- [ ] 4.3 创建 `TaskHistory.vue` 任务历史页面
- [ ] 4.4 `router/index.js` 注册 `/tasks` 路由
- [ ] 4.5 `App.vue` 导航菜单新增入口

### Step 5：可选完善
- [ ] 5.1 ScreenRefresh 统计面板新增"查看历史任务"链接跳转
- [ ] 5.2 任务详情弹窗展示每个标签的最终状态

---

## 四、涉及文件清单

| 文件 | 操作 | 说明 |
|------|------|------|
| `backend/main.py` | 修改 | 删除重复端点，注册 task router |
| `backend/app/models/database.py` | 修改 | 新增 Task 模型 |
| `backend/app/models/crud.py` | 修改 | 新增 Task CRUD |
| `backend/app/api/task.py` | 新建 | Task API 路由 |
| `backend/app/api/callback.py` | 修改 | 回调时更新任务统计 |
| `frontend/src/api/index.js` | 修改 | 新增 taskApi |
| `frontend/src/views/ScreenRefresh.vue` | 修改 | 集成任务创建/更新，修复缺陷 |
| `frontend/src/views/StyleManage.vue` | 修改 | 修复空函数 |
| `frontend/src/views/TaskHistory.vue` | 新建 | 任务历史页面 |
| `frontend/src/router/index.js` | 修改 | 注册 /tasks 路由 |
| `frontend/src/App.vue` | 修改 | 导航新增入口 |

---

## 五、验证方式

1. **代码缺陷修复**：前后端重启无报错，各页面功能正常
2. **任务创建**：执行刷屏/点灯后，后端日志显示 `POST /api/tasks 201`
3. **任务更新**：收到回调后，后端日志显示 `PUT /api/tasks/{id} 200`
4. **任务历史**：访问 `/tasks` 页面，能看到历史任务及统计数据
5. **超时处理**：30 秒未收到回调的标签显示"响应超时"，任务状态为 partial
