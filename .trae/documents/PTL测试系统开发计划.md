# PTL设备测试系统开发计划

## 一、项目概述

### 1.1 项目目标
开发一个Web界面的PTL（Pick-to-Light）设备测试系统，用于测试和管理PTL标签设备，包括：
- 查看和管理标签信息
- 刷新标签屏幕（支持模板选择）
- 单独点灯测试
- 接收和查看设备回调（电量上报、按键事件等）

### 1.2 技术栈选择
- **前端**: Vue 3 + Element Plus + Axios
- **后端**: Python 3.9+ + FastAPI + Uvicorn
- **通信**: HTTP REST API + WebSocket（实时回调通知）

**技术选型说明：**
- **FastAPI优势**：现代Python Web框架，自动生成API文档，支持异步，性能优秀，类型提示完善
- **Python优势**：开发效率高，代码简洁，丰富的库支持，易于维护
- **Vue3优势**：现代化前端框架，组件化开发，界面美观，交互流畅

---

## 二、接口文档分析

### 2.1 核心功能接口

#### 标签管理接口
1. **查询所有标签** - `GET /wms/associate/queryTags`
   - 返回所有在线标签信息

2. **查询指定标签** - `POST /wms/associate/queryTagsInTagIds`
   - 请求体: `{"tags": ["mac1", "mac2"]}`
   - 返回指定标签详细信息

3. **根据基站查询标签** - `POST /wms/associate/queryTagsInRouterId`
   - 请求体: `{"routerIds": [1, 2]}`
   - 返回该基站下的所有标签

#### 屏幕刷新接口
4. **Base64图片刷新** - `POST /wms/associate/refreshScreenByImgdata`
   - 请求体:
     ```json
     {
       "mac": "标签MAC地址",
       "content": "base64图片数据",
       "ledrgb": "ff0000",
       "ledstate": 0,
       "outtime": 30,
       "cmdtoken": "命令标识"
     }
     ```

5. **模板刷新屏幕** - `POST /wms/associate/updateScreen`
   - 请求体:
     ```json
     {
       "mac": "标签MAC地址",
       "mappingtype": 694,
       "styleid": 30,
       "料号": "值",
       "出库数量": 100,
       "库存数量": "999",
       "储位号": "A1-B1-C1",
       "二维码": "123456",
       "ledrgb": "ff0000",
       "ledstate": "0",
       "outtime": "6"
     }
     ```

6. **移动方案刷新** - `POST /wms/associate/refreshMovingTags`
   - 类似模板刷新，支持移动场景

#### 点灯控制接口
7. **单独点灯** - `POST /wms/associate/lightTagsLed`
   - 请求体:
     ```json
     {
       "mac": "标签MAC地址",
       "lednum": "255",
       "timeout": 10,
       "ledrgb": "ff0000",
       "ledmode": 0,
       "buzzer": 0
     }
     ```

8. **控制货架指示器** - `POST /wms/associate/ctrlShelfIndicator`
   - 请求体:
     ```json
     {
       "mac": "指示器MAC",
       "timeout": 0,
       "ledrgb": "ffff00",
       "ledmode": 0,
       "buzzer": 0
     }
     ```

#### 模板管理接口
9. **获取所有样式** - `POST /wms/associate/getStyles`
10. **获取样式带字段** - `POST /wms/associate/getStylesWithFields`
11. **获取样式详情** - `POST /wms/associate/getStylesMsg`
    - 请求体: `{"id": 30, "name": "样式名称"}`

#### 回调管理接口
12. **查询回调设置** - `POST /wms/associate/queryCallBackSettings`
    - 返回所有已配置的回调URL

13. **设置回调** - `POST /wms/associate/setCallBackSettings`
    - 请求体:
      ```json
      {
        "description": "回调类型",
        "callBackUrl": "http://回调地址",
        "Authorization": "",
        "userid": "18"
      }
      ```

### 2.2 设备回调接口（PTL系统主动调用）

1. **按键回调** - `POST /button`
   - 数据: `{"mac": "标签地址", "result": 1}`
   - result: 0=右下, 1=左上, 2=左中, 3=左下

2. **电量上报回调** - `POST /report`
   - 数据:
     ```json
     {
       "mac": "标签地址",
       "routerID": 1,
       "rssi": -51,
       "power": 100
     }
     ```

3. **打印请求回调** - `POST /print-request`
   - 数据: `{"mac": "标签地址", "result": 1}`

4. **标签注册确认** - 回调类型: `tagRegisterAck`
5. **基站登录确认** - 回调类型: `routerLoginAck`

### 2.3 标签信息字段说明
```json
{
  "mac": "99.88.29.86",           // 标签MAC地址
  "routerId": 1844,               // 所属基站ID
  "power": 100,                   // 电量百分比
  "rssi": -24,                    // 信号强度
  "hardwareVersion": "4.7",       // 硬件版本
  "softwareVersion": "7.2",       // 软件版本
  "width": 400,                   // 屏幕宽度
  "height": 300,                  // 屏幕高度
  "screenType": 1,                // 屏幕类型
  "showStyle": "默认模板46",      // 当前样式
  "state": true,                  // 在线状态
  "status": 4,                    // 状态码
  "tagRegisterEN": 1              // 注册开关
}
```

---

## 三、系统架构设计

### 3.1 整体架构
```
┌─────────────────────────────────────────────────────────┐
│                     前端 (Vue3)                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │ 标签管理 │  │ 屏幕刷新 │  │ 点灯测试 │  │ 回调监控 │ │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘ │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/WebSocket
┌────────────────────┴────────────────────────────────────┐
│            后端代理服务器 (Python + FastAPI)             │
│  ┌──────────────────────────────────────────────────┐   │
│  │  API代理层 - 转发请求到PTL系统                      │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │  回调接收层 - 接收PTL设备回调并推送至前端           │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │  日志记录层 - 记录所有操作和回调                    │   │
│  └──────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP
┌────────────────────┴────────────────────────────────────┐
│                   PTL系统API服务                         │
│              (http://PTL服务器地址:端口)                  │
└─────────────────────────────────────────────────────────┘
```

### 3.2 目录结构
```
PtlTestSystem/
├── frontend/                  # 前端项目
│   ├── src/
│   │   ├── views/            # 页面组件
│   │   │   ├── TagManage.vue      # 标签管理
│   │   │   ├── ScreenRefresh.vue  # 屏幕刷新
│   │   │   ├── LightTest.vue      # 点灯测试
│   │   │   └── CallbackMonitor.vue # 回调监控
│   │   ├── components/       # 公共组件
│   │   │   ├── TagTable.vue       # 标签列表表格
│   │   │   ├── TemplateSelector.vue # 模板选择器
│   │   │   └── LogPanel.vue       # 日志面板
│   │   ├── api/              # API接口封装
│   │   │   ├── tag.js             # 标签相关API
│   │   │   ├── screen.js          # 屏幕相关API
│   │   │   ├── light.js           # 点灯相关API
│   │   │   └── callback.js        # 回调相关API
│   │   ├── utils/            # 工具函数
│   │   ├── App.vue
│   │   └── main.js
│   ├── package.json
│   └── vite.config.js
│
├── backend/                   # 后端项目
│   ├── app/                   # 应用目录
│   │   ├── api/              # API路由
│   │   │   ├── proxy.py           # API代理路由
│   │   │   └── callback.py        # 回调接收路由
│   │   ├── services/         # 业务逻辑
│   │   │   ├── ptl_service.py     # PTL接口服务
│   │   │   └── log_service.py     # 日志服务
│   │   ├── models/           # 数据模型
│   │   │   └── schemas.py         # Pydantic模型
│   │   └── core/             # 核心功能
│   │       ├── config.py          # 配置文件
│   │       └── websocket.py       # WebSocket管理
│   ├── main.py               # 应用入口
│   └── requirements.txt      # Python依赖
│
├── docs/                      # 文档
│   └── 接口文档.md
│
└── README.md                  # 项目说明
```

---

## 四、功能模块设计

### 4.1 标签管理模块

**功能点：**
- 查询并展示所有在线标签
- 支持按MAC地址、基站ID筛选标签
- 查看标签详细信息（电量、信号强度、版本等）
- 刷新标签列表
- 标签状态实时更新

**界面设计：**
```
┌─────────────────────────────────────────────────────┐
│  标签管理                                            │
├─────────────────────────────────────────────────────┤
│  筛选: [基站ID▼] [MAC地址输入框] [查询] [刷新]      │
├─────────────────────────────────────────────────────┤
│  MAC地址    │ 基站ID │ 电量 │ 信号 │ 状态 │ 操作    │
│  99.88.29.86│ 1844   │ 100% │ -24  │ 在线 │ [详情] │
│  99.26.17.85│ 1      │ 87%  │ -21  │ 在线 │ [详情] │
└─────────────────────────────────────────────────────┘
```

### 4.2 屏幕刷新模块

**功能点：**
- 选择目标标签（支持单选/多选）
- 选择刷新方式：
  - Base64图片刷新
  - 模板刷新（核心功能）
  - 移动方案刷新
- **模板选择功能**：
  - 从系统获取可用模板列表
  - 查看模板字段定义
  - 根据模板字段填写内容
  - 预览模板效果
- 设置LED颜色和闪烁状态
- 设置超时时间
- 查看刷新结果

**界面设计：**
```
┌─────────────────────────────────────────────────────┐
│  屏幕刷新                                            │
├─────────────────────────────────────────────────────┤
│  目标标签: [选择标签▼] 或 [批量选择]                │
│                                                      │
│  刷新方式: ○ Base64图片  ● 模板刷新  ○ 移动方案    │
│                                                      │
│  ┌─ 模板选择 ────────────────────────────┐         │
│  │ 模板列表: [拣货模板单列 ▼]             │         │
│  │ 模板ID: 30                             │         │
│  │                                        │         │
│  │ 字段填写:                              │         │
│  │ 料号: [____________]                   │         │
│  │ 出库数量: [______]                     │         │
│  │ 库存数量: [______]                     │         │
│  │ 储位号: [____________]                 │         │
│  │ 二维码: [____________]                 │         │
│  └────────────────────────────────────────┘         │
│                                                      │
│  LED设置: 颜色[🔴▼] 闪烁[0ms▼]  超时[30秒]         │
│                                                      │
│  [预览] [执行刷新]                                   │
└─────────────────────────────────────────────────────┘
```

### 4.3 点灯测试模块

**功能点：**
- 选择目标标签
- 设置LED颜色（RGB）
- 设置LED模式（常亮/闪烁）
- 设置闪烁周期
- 设置超时时间
- 设置蜂鸣器
- 执行点灯操作
- 查看点灯结果

**界面设计：**
```
┌─────────────────────────────────────────────────────┐
│  点灯测试                                            │
├─────────────────────────────────────────────────────┤
│  目标标签: [选择标签▼]                               │
│                                                      │
│  LED颜色: [红色▼] 或 自定义 [RGB: ff0000]          │
│  LED模式: ○ 常亮  ● 闪烁                            │
│  闪烁周期: [500] ms                                  │
│  超时时间: [10] 秒                                   │
│  蜂鸣器: ☑ 启用                                      │
│                                                      │
│  [执行点灯] [关闭所有灯]                             │
└─────────────────────────────────────────────────────┘
```

### 4.4 回调监控模块

**功能点：**
- 配置回调URL（指向本系统）
- 实时显示回调消息
- 按类型筛选回调（电量上报、按键事件、打印请求等）
- 查看回调详细信息
- 回调日志记录和导出
- WebSocket实时推送

**界面设计：**
```
┌─────────────────────────────────────────────────────┐
│  回调监控                                            │
├─────────────────────────────────────────────────────┤
│  回调配置: [配置回调URL] [查看当前配置]             │
│  筛选: [全部类型▼] [清空日志] [导出日志]            │
├─────────────────────────────────────────────────────┤
│  时间        │ 类型     │ MAC地址     │ 数据        │
│  10:23:45   │ 电量上报 │ 99.88.29.86 │ power:100   │
│  10:22:30   │ 按键事件 │ 99.26.17.85 │ result:1    │
│  10:21:15   │ 打印请求 │ 99.26.18.21 │ result:1    │
└─────────────────────────────────────────────────────┘
```

---

## 五、实施步骤

### 阶段一：后端开发（预计工作量：40%）

#### 步骤1：项目初始化
- 创建backend目录
- 创建Python虚拟环境
- 创建requirements.txt，包含依赖：fastapi, uvicorn, httpx, websockets, python-multipart
- 安装依赖：`pip install -r requirements.txt`

#### 步骤2：配置文件
- 创建app/core/config.py
- 使用Pydantic BaseSettings管理配置
- 配置PTL服务器地址和端口
- 配置本服务端口和回调端口

#### 步骤3：数据模型
- 创建app/models/schemas.py
- 使用Pydantic定义所有请求和响应模型
- 定义标签信息、回调数据等数据结构

#### 步骤4：API代理服务
- 创建app/api/proxy.py
- 使用httpx实现异步HTTP请求
- 实现所有PTL接口的代理转发
- 统一错误处理和响应格式

#### 步骤5：回调接收服务
- 创建app/api/callback.py
- 实现/button、/report、/print-request等回调接口
- 使用WebSocket实时推送回调到前端

#### 步骤6：WebSocket管理
- 创建app/core/websocket.py
- 实现WebSocket连接管理
- 实现广播消息功能

#### 步骤7：日志服务
- 创建app/services/log_service.py
- 记录所有操作和回调
- 提供日志查询接口

#### 步骤8：应用入口
- 创建main.py
- 使用FastAPI创建应用
- 整合所有路由和服务
- 启动HTTP和WebSocket服务

### 阶段二：前端开发（预计工作量：50%）

#### 步骤9：项目初始化
- 使用Vite创建Vue3项目
- 安装Element Plus、Axios、Vue Router
- 配置开发代理

#### 步骤10：API封装
- 创建api目录
- 封装所有后端API接口
- 统一请求和响应处理

#### 步骤11：公共组件开发
- TagTable.vue - 标签列表表格组件
- TemplateSelector.vue - 模板选择器组件
- LogPanel.vue - 日志面板组件

#### 步骤12：页面开发
- TagManage.vue - 标签管理页面
- ScreenRefresh.vue - 屏幕刷新页面（含模板选择）
- LightTest.vue - 点灯测试页面
- CallbackMonitor.vue - 回调监控页面

#### 步骤13：路由配置
- 配置Vue Router
- 实现页面导航

#### 步骤14：WebSocket集成
- 连接后端WebSocket服务
- 实现回调消息实时接收和显示

### 阶段三：测试与优化（预计工作量：10%）

#### 步骤15：功能测试
- 测试所有API接口
- 测试回调接收
- 测试WebSocket实时推送

#### 步骤16：优化
- 优化界面交互
- 添加加载状态和错误提示
- 性能优化

---

## 六、关键技术点

### 6.1 API代理实现（Python + FastAPI）
```python
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
import httpx
from app.core.config import settings

router = APIRouter()

# 代理转发PTL接口请求
@router.api_route("/wms/{path:path}", methods=["GET", "POST"])
async def proxy_ptl_request(path: str, request: Request):
    try:
        # 构建目标URL
        target_url = f"{settings.PTL_BASE_URL}/wms/{path}"

        # 获取请求体
        body = await request.json() if request.method == "POST" else None

        # 发送异步请求
        async with httpx.AsyncClient() as client:
            response = await client.request(
                method=request.method,
                url=target_url,
                json=body,
                timeout=30.0
            )

        return JSONResponse(
            content=response.json(),
            status_code=response.status_code
        )
    except Exception as e:
        return JSONResponse(
            content={"error": str(e)},
            status_code=500
        )
```

### 6.2 回调接收实现（Python + FastAPI）
```python
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from app.services.log_service import log_service
from app.core.websocket import manager
from datetime import datetime

router = APIRouter()

# 接收电量上报回调
@router.post("/report")
async def receive_report(request: Request):
    data = await request.json()

    callback_data = {
        "type": "电量上报",
        "mac": data.get("mac"),
        "data": data,
        "timestamp": datetime.now().isoformat()
    }

    # 记录日志
    log_service.add(callback_data)

    # WebSocket推送到前端
    await manager.broadcast(callback_data)

    return JSONResponse(
        content={"resultCode": 10, "resultMsg": "success"}
    )

# 接收按键回调
@router.post("/button")
async def receive_button(request: Request):
    data = await request.json()

    callback_data = {
        "type": "按键事件",
        "mac": data.get("mac"),
        "data": data,
        "timestamp": datetime.now().isoformat()
    }

    log_service.add(callback_data)
    await manager.broadcast(callback_data)

    return JSONResponse(
        content={"resultCode": 10, "resultMsg": "success"}
    )
```

### 6.3 WebSocket管理（Python）
```python
from fastapi import WebSocket
from typing import List
import json

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()
```

### 6.4 配置管理（Python + Pydantic）
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # PTL系统API地址
    PTL_BASE_URL: str = "http://192.168.1.200:8080"

    # 本服务配置
    SERVER_PORT: int = 3000
    CALLBACK_PORT: int = 9000

    # 回调URL配置
    CALLBACK_URL: str = "http://本机IP:9000/callback"

    class Config:
        env_file = ".env"

settings = Settings()
```

### 6.5 模板选择实现（前端Vue3）
```javascript
// 获取模板列表
const getTemplates = async () => {
  const response = await api.getStyles();
  templates.value = response.data.datalist;
};

// 获取模板字段
const getTemplateFields = async (templateId) => {
  const response = await api.getStylesMsg({ id: templateId });
  currentTemplate.value = response.data;
};

// 根据模板刷新屏幕
const refreshByTemplate = async () => {
  const data = {
    mac: selectedTag.value,
    mappingtype: currentTemplate.value.mappingtype,
    styleid: currentTemplate.value.id,
    ...formFields.value,  // 用户填写的字段
    ledrgb: ledColor.value,
    ledstate: ledState.value,
    outtime: timeout.value
  };
  await api.updateScreen(data);
};
```

### 6.6 WebSocket实时推送（前端Vue3）
```javascript
// 前端连接WebSocket
const ws = new WebSocket('ws://localhost:3000/ws');

ws.onmessage = (event) => {
  const callback = JSON.parse(event.data);
  callbackList.value.unshift(callback);
};

ws.onopen = () => {
  console.log('WebSocket连接成功');
};

ws.onerror = (error) => {
  console.error('WebSocket错误:', error);
};
```

---

## 七、配置说明

### 7.1 后端配置（backend/app/core/config.py）
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # PTL系统API地址
    PTL_BASE_URL: str = "http://192.168.1.200:8080"

    # 本服务配置
    SERVER_PORT: int = 3000           # API服务端口
    CALLBACK_PORT: int = 9000         # 回调接收端口

    # 回调URL配置（需要配置到PTL系统）
    CALLBACK_URL: str = "http://本机IP:9000/callback"

    class Config:
        env_file = ".env"

settings = Settings()
```

### 7.2 Python依赖（backend/requirements.txt）
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
httpx==0.25.2
websockets==12.0
python-multipart==0.0.6
pydantic==2.5.2
pydantic-settings==2.1.0
python-dotenv==1.0.0
```

### 7.3 前端配置（frontend/vite.config.js）
```javascript
export default {
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:3000',
        changeOrigin: true
      }
    }
  }
};
```

---

## 八、使用流程

### 8.1 系统部署
1. **后端部署**：
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate  # Windows
   pip install -r requirements.txt
   python main.py
   ```

2. **前端部署**：
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

3. **访问系统**：打开浏览器访问 `http://localhost:5173`

4. **API文档**：FastAPI自动生成API文档，访问 `http://localhost:3000/docs`

### 8.2 回调配置
1. 在回调监控页面点击"配置回调URL"
2. 系统自动将回调URL配置到PTL系统
3. PTL设备触发回调时，本系统自动接收并显示

### 8.3 测试流程
1. **查看标签**：在标签管理页面查看所有在线标签
2. **刷新屏幕**：选择标签 → 选择模板 → 填写字段 → 执行刷新
3. **点灯测试**：选择标签 → 设置LED参数 → 执行点灯
4. **监控回调**：在回调监控页面实时查看设备上报信息

---

## 九、注意事项

1. **网络配置**：确保测试系统能访问PTL系统API，且PTL系统能访问测试系统的回调端口
2. **回调URL**：回调URL必须使用PTL系统可访问的IP地址，不能使用localhost
3. **WebSocket**：前端需要支持WebSocket连接
4. **日志管理**：建议定期清理日志，避免占用过多存储空间
5. **错误处理**：所有操作需要完善的错误提示和异常处理

---

## 十、后续扩展

1. **批量操作**：支持批量刷新屏幕、批量点灯
2. **模板管理**：支持自定义模板和模板预览
3. **数据统计**：统计标签在线率、电量分布等
4. **告警功能**：低电量告警、离线告警
5. **历史记录**：操作历史查询和回放
