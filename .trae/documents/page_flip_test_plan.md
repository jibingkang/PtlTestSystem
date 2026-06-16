# 按键翻页测试模块 - 优化方案

## 一、需求分析

| 需求点 | 描述 |
|--------|------|
| 翻页测试界面 | 独立页面，布局与屏幕刷新页面类似 |
| 模板选择 | 选择模板后显示模板字段和灯的参数 |
| 数据管理 | 新增/删除翻页数据记录，保存到数据库 |
| 同一MAC多数据 | 同一标签可添加多条数据，按键1/3循环翻页 |
| 当前数据标注 | 表单标注当前展示的是第几条数据 |
| 按键映射 | 按键1=上翻页，按键3=下翻页，按键0=确认 |

## 二、设计方案

### 2.1 现有代码分析

**按键回调格式**（[callback.py](file:///f:/pick/AI项目/PtlTestSystem/backend/app/api/callback.py#L27-L55)）：

```json
{
  "type": "按键事件",
  "sub_type": "enterKey",
  "mac": "99.80.27.66",
  "result": 1,
  "timestamp": "2026-06-16T..."
}
```

按键值映射（[callback.py:373-378](file:///f:/pick/AI项目/PtlTestSystem/backend/app/api/callback.py#L373-L378)）：
- `result=0` → 右下（确认按键）
- `result=1` → 左上（用作上翻页）
- `result=2` → 左中
- `result=3` → 左下（用作下翻页）

**现有刷屏流程**（[ScreenRefresh.vue](file:///f:/pick/AI项目/PtlTestSystem/frontend/src/views/ScreenRefresh.vue)）：
- 选择模板 → 解析 `styleFields` 为动态表单列
- 亮灯配置：`ledrgb`、`ledmode`、`outtime`
- 标签表格：MAC + 状态 + 模板字段 + 亮灯参数
- 执行刷屏：调用 `screenApi.updateScreen(tagsData, config.updateScreenPath)`

### 2.2 数据库模型设计

新建 `page_flip_records` 表：

```python
class PageFlipRecord(Base):
    __tablename__ = "page_flip_records"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    mac = Column(String(50), index=True, nullable=False)
    style_id = Column(Integer, nullable=False)
    style_name = Column(String(100))
    mappingtype = Column(Integer, default=791)
    # 亮灯参数
    ledrgb = Column(String(10), default="ff0000")
    ledmode = Column(Integer, default=0)
    outtime = Column(Integer, default=30)
    # 模板动态字段（JSON存储）
    fields_json = Column(Text, comment="模板字段JSON")
    created_at = Column(DateTime, default=datetime.now)
```

### 2.3 翻页状态管理

翻页状态**仅在内存中维护**（不存储数据库），刷新页面后重置为第1条：

```javascript
// 每个MAC的当前页码索引
const pageIndexMap = reactive({});  // { "99.80.27.66": 0, "99.80.27.72": 2 }

// 根据MAC分组数据
const groupedByMac = computed(() => {
  // 返回 { mac: [record1, record2, ...] }
});

// 当前活跃的翻页记录
const activeRecords = computed(() => {
  // 根据pageIndexMap返回每个MAC当前页码对应的记录
});
```

### 2.4 核心翻页流程

```
按键回调(enterKey) → WebSocket通知前端
  ↓
判断 result:
  result=1 → 上翻页：pageIndexMap[mac]--（循环，到第一页时跳到最后一页）
  result=3 → 下翻页：pageIndexMap[mac]++（循环，到最后一页时跳到第一页）
  result=0 → 确认（可扩展）
  ↓
获取当前页码对应的数据记录
  ↓
调用 screenApi.updateScreen() 刷屏
  ↓
标签屏幕显示新数据
```

### 2.5 页面布局

与 [ScreenRefresh.vue](file:///f:/pick/AI项目/PtlTestSystem/frontend/src/views/ScreenRefresh.vue) 类似的布局：

```
┌─────────────────────────────────────────────────────┐
│ [模板选择 ▼]   [刷新模板]                           │  ← 顶部栏
├──────────────────┬──────────────────────────────────┤
│  模板预览图      │  亮灯配置                        │
│                  │  [亮灯颜色 ▼] [亮灯模式 ▼]       │
│                  │  [超时时间]                       │
│                  │  [添加数据] [批量导入] [清空]    │
│                  │                                  │
│                  │  翻页功能: [● 开启 ○ 关闭]       │
│                  │  当前翻页状态: 已连接/未连接      │
├──────────────────┴──────────────────────────────────┤
│  MAC        │ 字段1  │ 字段2  │ ledrgb │ ... │ 操作  │
│  99.80.27.66│ 值1    │ 值1    │ ff0000 │     │ [删除]│
│  99.80.27.66│ 值2    │ 值2    │ ff0000 │     │ [删除]│  ← 同一MAC多条
│  99.80.27.72│ 值1    │ 值1    │ 00ff00 │     │ [删除]│
├─────────────────────────────────────────────────────┤
│  分页                                               │
└─────────────────────────────────────────────────────┘

活跃记录标识：
  当前展示: MAC=99.80.27.66 第 1/3 条  ← 表格上方显示
  MAC=99.80.27.72 第 1/1 条
```

### 2.6 数据表格样式

每条记录用不同背景色区分：
- 当前激活的页码记录用浅绿色背景高亮
- 同一MAC的多条数据分组显示，添加 `row-class-name` 区分

## 三、文件修改清单

| 文件 | 操作 | 说明 |
|------|------|------|
| `frontend/src/views/PageFlipTest.vue` | **新建** | 翻页测试主页面 |
| `frontend/src/router/index.js` | 修改 | 添加路由 `/pageflip` |
| `backend/app/models/database.py` | 修改 | 新增 `PageFlipRecord` 模型 |
| `backend/app/models/crud.py` | 修改 | 新增翻页数据的CRUD操作 |
| `backend/app/api/page_flip.py` | **新建** | 翻页数据API路由 |
| `backend/app/main.py` | 修改 | 注册新路由 |
| `frontend/src/api/index.js` | 修改 | 添加翻页数据API |

## 四、详细实现步骤

### 步骤1：新建数据库模型

在 [database.py](file:///f:/pick/AI项目/PtlTestSystem/backend/app/models/database.py) 中添加 `PageFlipRecord`：

```python
class PageFlipRecord(Base):
    __tablename__ = "page_flip_records"
    id = Column(Integer, primary_key=True, autoincrement=True)
    mac = Column(String(50), index=True, nullable=False)
    style_id = Column(Integer, nullable=False)
    style_name = Column(String(100))
    mappingtype = Column(Integer, default=791)
    ledrgb = Column(String(10))
    ledmode = Column(Integer, default=0)
    outtime = Column(Integer, default=30)
    fields_json = Column(Text, comment="模板字段JSON")
    created_at = Column(DateTime, default=datetime.now)
```

### 步骤2：添加CRUD操作

在 [crud.py](file:///f:/pick/AI项目/PtlTestSystem/backend/app/models/crud.py) 中添加：
- `create_flip_record(db, data)` — 创建翻页数据
- `get_flip_records(db, style_id)` — 按模板ID查询
- `delete_flip_record(db, record_id)` — 删除记录
- `delete_flip_by_mac(db, mac)` — 按MAC删除所有记录

### 步骤3：新建后端API

创建 [page_flip.py](file:///f:/pick/AI项目/PtlTestSystem/backend/app/api/page_flip.py)：

```python
GET    /api/flip/records?style_id=xx  → 获取翻页记录
POST   /api/flip/records              → 新增翻页记录
DELETE /api/flip/records/{id}         → 删除单条记录
DELETE /api/flip/records/mac/{mac}    → 按MAC批量删除
DELETE /api/flip/records              → 清空全部记录
```

### 步骤4：注册后端路由

在 [main.py](file:///f:/pick/AI项目/PtlTestSystem/backend/app/main.py) 中：
```python
from app.api.page_flip import router as page_flip_router
app.include_router(page_flip_router, prefix="/api/flip")
```

### 步骤5：前端API封装

在 [index.js](file:///f:/pick/AI项目/PtlTestSystem/frontend/src/api/index.js) 中添加：
```javascript
export const flipApi = {
  getRecords(styleId) { return api.get('/flip/records', { params: { style_id: styleId } }) },
  createRecord(data) { return api.post('/flip/records', data) },
  deleteRecord(id) { return api.delete(`/flip/records/${id}`) },
  deleteByMac(mac) { return api.delete(`/flip/records/mac/${mac}`) },
  clearAll() { return api.delete('/flip/records') },
}
```

### 步骤6：创建前端页面 `PageFlipTest.vue`

核心结构：
- **模板部分**：复用 ScreenRefresh.vue 的模板选择、字段显示、亮灯配置布局
- **翻页开关**：`el-switch` 控制是否监听按键事件
- **WebSocket连接**：独立连接，监听 `type === '按键事件'` 的消息，防抖 500ms
- **添加数据对话框**：MAC输入框 + 模板动态字段 + 亮灯参数
- **翻页逻辑**：
  ```javascript
  const handleKeyEvent = (data) => {
    if (!flipEnabled.value) return;
    const mac = data.mac;
    const result = data.result;
    const records = getRecordsByMac(mac);
    if (records.length === 0) return;
    
    let idx = pageIndexMap[mac] || 0;
    if (result === 1) idx = idx > 0 ? idx - 1 : records.length - 1;  // 上翻（循环）
    if (result === 3) idx = idx < records.length - 1 ? idx + 1 : 0;  // 下翻（循环）
    pageIndexMap[mac] = idx;
    
    // 触发刷屏
    const record = records[idx];
    screenApi.updateScreen([{
      mac: record.mac,
      mappingtype: record.mappingtype,
      styleid: record.style_id,
      ledrgb: record.ledrgb,
      ledstate: record.ledmode.toString(),
      outtime: record.outtime.toString(),
      cmdtoken: Date.now().toString(),
      ...parseFields(record.fields_json)
    }]);
  };
  ```
- **活跃数据标识**：表格中通过 `row-class-name` 高亮当前页码对应的行，表格上方显示 "MAC xxx 第 N/M 条"

### 步骤7：注册前端路由

在 [router/index.js](file:///f:/pick/AI项目/PtlTestSystem/frontend/src/router/index.js) 中添加：
```javascript
{
  path: '/pageflip',
  name: 'PageFlipTest',
  component: () => import('../views/PageFlipTest.vue')
}
```

## 五、风险与注意事项

| 风险 | 处理方式 |
|------|----------|
| 按键防抖 | WebSocket回调中使用500ms防抖，同一MAC同一按键值短时间内不重复处理 |
| WebSocket断连 | 3秒自动重连机制 |
| 翻页数据为空 | 无数据时不响应按键事件 |
| 翻页状态丢失 | 刷新页面后重置为第1条（内存状态），数据本身在数据库不丢失 |
| 批量刷屏并发 | 翻页只对单个MAC触发一次刷屏，不存在并发问题 |

## 六、简化决策

| 决策项 | 选择 | 理由 |
|--------|------|------|
| 翻页状态存储 | **内存**（不存数据库） | 翻页状态是临时的，重启/刷新后从第1条开始即可 |
| 数据持久化 | **数据库** | 翻页数据需长期保存和复用 |
| 翻页循环 | **支持** | 第一页按1跳到最后一页，反之亦然 |
| 按键处理 | **前端WebSocket** | 回调已通过WebSocket推送，前端直接处理即可 |

## 七、验证方案

| 验证项 | 操作 | 预期结果 |
|--------|------|----------|
| 数据添加 | 填写MAC和字段，点击添加 | 数据保存到数据库，表格刷新显示 |
| 同一MAC多条 | 同一MAC添加2条记录 | 表格显示2行，翻页状态显示"第1/2条" |
| 上翻页 | 开启翻页，按按键1 | 页码-1，高亮行变化，触发刷屏接口 |
| 下翻页 | 开启翻页，按按键3 | 页码+1，高亮行变化，触发刷屏接口 |
| 翻页循环 | 到最后一页按下翻页 | 回到第一页；第一页按上翻页到最后一页 |
| 关闭翻页 | 关闭开关 | 按键事件不触发翻页 |
| 数据删除 | 点击删除按钮 | 记录从数据库和表格中移除 |
| 刷新页面 | 刷新浏览器 | 翻页状态重置为第1条，数据仍在 |
