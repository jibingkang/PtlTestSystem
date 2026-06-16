# PTL测试系统优化方案

## 一、问题分析

### 1.1 当前问题汇总

| 序号 | 问题描述 | 影响范围 | 优先级 |
|:---:|---------|:--------:|:-----:|
| 1 | 页面数据不会保存，刷新页面就丢失 | 所有页面 | 高 |
| 2 | 缺少配置模块，无法修改接口地址 | 全局配置 | 高 |
| 3 | 刷屏界面需要表单形式，支持按基站/型号筛选 | 屏幕刷新页面 | 高 |
| 4 | 回调接口需要标准化，支持多种回调类型 | 后端服务 | 高 |
| 5 | 界面UI需要参考图片优化 | 刷屏/点灯页面 | 中 |

---

## 二、优化方案

### 2.1 数据持久化方案

**问题**：页面数据刷新后丢失

**解决方案**：使用浏览器本地存储（localStorage）保存关键数据

**实施步骤**：

1. 创建工具函数 `src/utils/storage.js`
2. 在各页面组件中集成数据持久化逻辑
3. 支持自动加载上次保存的数据

**文件修改**：
- `src/utils/storage.js` (新增)
- `src/views/TagManage.vue`
- `src/views/ScreenRefresh.vue`
- `src/views/LightTest.vue`

---

### 2.2 配置模块方案

**问题**：无法修改接口地址配置

**解决方案**：新增配置页面，支持动态修改配置

**实施步骤**：

1. 新增配置页面 `src/views/Config.vue`
2. 后端新增配置管理API
3. 配置保存到环境变量文件 `.env`

**文件修改**：
- `src/views/Config.vue` (新增)
- `backend/app/api/config.py` (新增)
- `backend/main.py`

---

### 2.3 屏幕刷新页面优化

**问题**：刷屏界面需要表单形式，支持筛选

**参考图片分析**：
- 左侧显示标签预览
- 顶部选择模板
- 中间标签列表，支持复选框选择
- 表格形式展示标签数据
- 底部分页

**实施步骤**：

1. 重构 `ScreenRefresh.vue` 组件
2. 添加筛选功能（基站、型号等）
3. 支持批量选择标签
4. 表格形式展示数据

**文件修改**：
- `src/views/ScreenRefresh.vue`

---

### 2.4 回调接口标准化

**问题**：需要提供标准化的回调接口

**解决方案**：新增统一的回调接收端点

**回调接口设计**：

| 回调类型 | 接口路径 | 说明 |
|:--------:|---------|------|
| 按键 | `POST /callback/enterKey` | 用户按键事件 |
| 电量上报 | `POST /callback/tagPower` | 标签电量上报 |
| 刷屏结果 | `POST /callback/updateResult` | 屏幕刷新结果 |
| 点灯结果 | `POST /callback/ctrlShelfIndicatorResult` | 点灯操作结果 |
| 基站状态 | `POST /callback/routerLoginAck` | 基站在线/离线 |
| 标签注册 | `POST /callback/tagRegisterAck` | 标签注册确认 |

**文件修改**：
- `backend/app/api/callback.py`

---

### 2.5 界面UI优化

**参考图片设计要点**：

1. **顶部区域**：
   - 模板选择下拉框
   - 选择模板按钮

2. **左侧区域**：
   - 标签预览展示
   - 显示标签内容

3. **中间区域**：
   - 功能按钮（添加标签、移除标签等）
   - 亮灯配置（颜色、模式、超时时间）

4. **底部区域**：
   - 标签列表表格
   - 支持复选框选择
   - 分页导航

**文件修改**：
- `src/views/ScreenRefresh.vue`
- `src/views/LightTest.vue`

---

## 三、实施计划

### 阶段一：后端优化（优先级：高）

#### 任务1：配置管理API
- 修改 `backend/app/api/config.py`
- 新增配置查询和修改接口

#### 任务2：标准化回调接口
- 修改 `backend/app/api/callback.py`
- 添加所有标准化回调端点

### 阶段二：前端优化（优先级：高）

#### 任务3：数据持久化工具
- 创建 `src/utils/storage.js`
- 实现localStorage封装

#### 任务4：配置页面
- 创建 `src/views/Config.vue`
- 集成配置管理功能

#### 任务5：路由配置
- 修改 `src/router/index.js`
- 添加配置页面路由

### 阶段三：界面优化（优先级：中）

#### 任务6：屏幕刷新页面重构
- 参考图片重构 `src/views/ScreenRefresh.vue`
- 添加筛选和批量操作功能

#### 任务7：点灯测试页面优化
- 优化 `src/views/LightTest.vue`
- 统一UI风格

---

## 四、关键代码实现

### 4.1 数据持久化工具

```javascript
// src/utils/storage.js
export const storage = {
  // 获取数据
  get(key, defaultValue = null) {
    try {
      const value = localStorage.getItem(key)
      return value ? JSON.parse(value) : defaultValue
    } catch {
      return defaultValue
    }
  },

  // 设置数据
  set(key, value) {
    localStorage.setItem(key, JSON.stringify(value))
  },

  // 删除数据
  remove(key) {
    localStorage.removeItem(key)
  },

  // 清空所有数据
  clear() {
    localStorage.clear()
  }
}
```

### 4.2 回调接口设计

```python
# backend/app/api/callback.py
@router.post("/enterKey")
async def receive_enter_key(request: Request):
    """按键回调"""
    data = await request.json()
    callback_data = {
        "type": "按键事件",
        "mac": data.get("mac"),
        "data": data,
        "timestamp": datetime.now().isoformat()
    }
    log_service.add(callback_data)
    await manager.broadcast(callback_data)
    return JSONResponse({"resultCode": 10, "resultMsg": "success"})


@router.post("/tagPower")
async def receive_tag_power(request: Request):
    """电量上报回调"""
    data = await request.json()
    callback_data = {
        "type": "电量上报",
        "mac": data.get("mac"),
        "power": data.get("power"),
        "data": data,
        "timestamp": datetime.now().isoformat()
    }
    log_service.add(callback_data)
    await manager.broadcast(callback_data)
    return JSONResponse({"resultCode": 10, "resultMsg": "success"})
```

### 4.3 配置管理API

```python
# backend/app/api/config.py
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from app.core.config import settings
import os

router = APIRouter(prefix="/config", tags=["配置管理"])

@router.get("/")
async def get_config():
    """获取当前配置"""
    return JSONResponse({
        "ptl_base_url": settings.PTL_BASE_URL,
        "server_port": settings.SERVER_PORT,
        "callback_port": settings.CALLBACK_PORT,
        "callback_url": settings.CALLBACK_URL
    })

@router.put("/")
async def update_config(data: dict):
    """更新配置（写入.env文件）"""
    env_content = []
    if "PTL_BASE_URL" in data:
        env_content.append(f"PTL_BASE_URL={data['PTL_BASE_URL']}")
    if "SERVER_PORT" in data:
        env_content.append(f"SERVER_PORT={data['SERVER_PORT']}")
    if "CALLBACK_PORT" in data:
        env_content.append(f"CALLBACK_PORT={data['CALLBACK_PORT']}")
    if "CALLBACK_URL" in data:
        env_content.append(f"CALLBACK_URL={data['CALLBACK_URL']}")
    
    with open(".env", "w") as f:
        f.write("\n".join(env_content))
    
    return JSONResponse({"message": "配置更新成功，需要重启服务生效"})
```

---

## 五、注意事项

1. **配置热更新**：修改配置后需要重启后端服务才能生效
2. **localStorage限制**：存储大小有限（约5MB），避免存储大量数据
3. **回调安全性**：回调接口建议添加IP白名单验证
4. **数据同步**：localStorage仅存储于当前浏览器，多设备间不会同步

---

## 六、后续扩展

1. **配置热重载**：实现配置文件监听，自动重载配置
2. **数据同步**：使用后端数据库存储用户配置
3. **权限管理**：添加配置修改权限验证
4. **配置历史**：记录配置修改历史，支持回滚
