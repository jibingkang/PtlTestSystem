# PTL设备测试系统

一个用于测试PTL（Pick-to-Light）设备的Web系统，支持标签管理、屏幕刷新、点灯测试和回调监控。

## 技术栈

- **后端**: Python 3.9+ + FastAPI + Uvicorn
- **前端**: Vue 3 + Element Plus + Axios
- **通信**: HTTP REST API + WebSocket

## 功能特性

### 1. 标签管理
- 查询所有在线标签
- 按基站ID筛选标签
- 查看标签详细信息（电量、信号强度、版本等）
- 实时刷新标签列表

### 2. 屏幕刷新
- 支持模板刷新（核心功能）
- 支持Base64图片刷新
- 模板选择和字段配置
- LED颜色和闪烁设置
- 超时时间配置

### 3. 点灯测试
- 单独控制标签LED灯
- LED颜色选择（RGB）
- LED模式设置（常亮/闪烁）
- 蜂鸣器控制
- 快捷操作按钮

### 4. 回调监控
- 实时接收设备回调
- 电量上报监控
- 按键事件监控
- 打印请求监控
- WebSocket实时推送
- 日志筛选和导出

## 项目结构

```
PtlTestSystem/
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
├── frontend/                  # 前端项目
│   ├── src/
│   │   ├── views/            # 页面组件
│   │   │   ├── TagManage.vue      # 标签管理
│   │   │   ├── ScreenRefresh.vue  # 屏幕刷新
│   │   │   ├── LightTest.vue      # 点灯测试
│   │   │   └── CallbackMonitor.vue # 回调监控
│   │   ├── api/              # API接口封装
│   │   ├── App.vue
│   │   └── main.js
│   ├── package.json
│   └── vite.config.js
│
└── README.md                  # 项目说明
```

## 快速开始

### 1. 后端部署

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境（Windows）
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 启动服务
python main.py
```

后端服务将在 `http://localhost:3000` 启动

### 2. 前端部署

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将在 `http://localhost:5173` 启动

### 3. 访问系统

打开浏览器访问 `http://localhost:5173`

### 4. API文档

FastAPI自动生成交互式API文档：
- Swagger UI: `http://localhost:3000/docs`
- ReDoc: `http://localhost:3000/redoc`

## 配置说明

### 后端配置

编辑 `backend/app/core/config.py`：

```python
class Settings(BaseSettings):
    # PTL系统API地址
    PTL_BASE_URL: str = "http://192.168.1.200:8080"

    # 本服务配置
    SERVER_PORT: int = 3000           # API服务端口
    CALLBACK_PORT: int = 9000         # 回调接收端口

    # 回调URL配置（需要配置到PTL系统）
    CALLBACK_URL: str = "http://192.168.1.167:9000/callback"
```

### 前端配置

编辑 `frontend/vite.config.js`：

```javascript
export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:3000',
        changeOrigin: true
      }
    }
  }
})
```

## 使用流程

### 1. 查看标签
- 进入"标签管理"页面
- 点击"刷新"按钮加载所有在线标签
- 可以按基站ID筛选标签
- 点击"详情"查看标签详细信息

### 2. 刷新屏幕
- 进入"屏幕刷新"页面
- 选择目标标签
- 选择刷新方式（模板刷新/Base64图片）
- 如果选择模板刷新：
  - 选择模板
  - 填写模板字段（料号、数量等）
- 设置LED颜色和闪烁状态
- 点击"执行刷新"

### 3. 点灯测试
- 进入"点灯测试"页面
- 选择目标标签
- 设置LED颜色
- 选择LED模式（常亮/闪烁）
- 设置超时时间
- 点击"执行点灯"
- 或使用快捷按钮快速点灯

### 4. 监控回调
- 进入"回调监控"页面
- 系统自动连接WebSocket
- 实时查看设备回调消息
- 可以按类型和MAC地址筛选
- 点击"查看"查看详细数据

## 回调配置

### 配置回调URL到PTL系统

在回调监控页面，系统会自动将回调URL配置到PTL系统。回调URL格式：
```
http://[本机IP]:9000/callback/[回调类型]
```

### 支持的回调类型

1. **按键回调** (`/callback/button`)
   - 数据: `{"mac": "标签地址", "result": 1}`
   - result: 0=右下, 1=左上, 2=左中, 3=左下

2. **电量上报回调** (`/callback/report`)
   - 数据: `{"mac": "标签地址", "routerID": 1, "rssi": -51, "power": 100}`

3. **打印请求回调** (`/callback/print-request`)
   - 数据: `{"mac": "标签地址", "result": 1}`

4. **标签注册确认** (`/callback/tagRegisterAck`)
5. **基站登录确认** (`/callback/routerLoginAck`)

## 注意事项

1. **网络配置**：确保测试系统能访问PTL系统API，且PTL系统能访问测试系统的回调端口

2. **回调URL**：回调URL必须使用PTL系统可访问的IP地址，不能使用localhost

3. **WebSocket**：前端需要支持WebSocket连接

4. **日志管理**：建议定期清理日志，避免占用过多存储空间

5. **错误处理**：所有操作都有完善的错误提示和异常处理

## 开发说明

### 后端开发

- 使用FastAPI框架，支持异步操作
- 使用Pydantic进行数据验证
- 使用httpx进行异步HTTP请求
- 使用WebSocket进行实时通信

### 前端开发

- 使用Vue 3 Composition API
- 使用Element Plus组件库
- 使用Axios进行HTTP请求
- 使用WebSocket接收实时回调

## 故障排查

### 后端无法启动
- 检查Python版本（需要3.9+）
- 检查依赖是否安装：`pip list`
- 检查端口是否被占用

### 前端无法启动
- 检查Node.js版本
- 检查依赖是否安装：`npm list`
- 清除缓存：`npm cache clean --force`

### 无法连接PTL系统
- 检查PTL_BASE_URL配置是否正确
- 检查网络连接
- 检查防火墙设置

### WebSocket连接失败
- 检查后端是否正常运行
- 检查WebSocket URL是否正确
- 检查浏览器是否支持WebSocket

## 许可证

MIT License

## 联系方式

如有问题，请联系开发团队。
