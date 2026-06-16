# 点灯接口响应格式兼容方案

## 一、问题分析

用户反馈：执行点灯后直接提示"更新失败"。

用户怀疑原因是点灯接口 PTL 响应格式与刷屏接口不同：
- **刷屏**：`{ "resultCode": 10, "resultMsg": "success" }`
- **点灯**：`{ "datalist": [], "resultCode": 10, "resultMsg": "success" }`

虽然两者顶层都有 `resultCode: 10`，理论上 `response.resultCode === 10` 应该为 `true`，但排查发现前端实际上收到的响应可能不是预期格式。问题出在前端 API 调用路径和代理转发链路上：

### 1.1 前端调用链路差异

| 接口 | 前端默认路径 | 后端匹配路由 | 代理目标 |
|------|-------------|-------------|---------|
| 刷屏 | `/wms/associate/refreshMovingTags` | `@router.post("/refreshMovingTags")` | `{ptl}/wms/associate/refreshMovingTags` |
| 点灯 | `/wms/associate/lightMovingTagsLed/v2` | `@router.api_route("/{path:path}")` 通配路由 | `{ptl}/wms/associate/lightMovingTagsLed/v2` |

刷屏有**专用显式端点**（[proxy.py#L220](file:///f:/pick/AI项目/PtlTestSystem/backend/app/api/proxy.py#L220)），而点灯只能通过**通配路由**转发。

### 1.2 关键发现：前端配置文件中的路径差异

前端 [ScreenRefresh.vue](file:///f:/pick/AI项目/PtlTestSystem/frontend/src/views/ScreenRefresh.vue) 中：

```javascript
// 第345-349行
const config = reactive({
  updateScreenPath: '/wms/associate/refreshMovingTags',
  lightTagsLedPath: '/wms/associate/lightMovingTagsLed/v2',
  ptlBaseUrl: 'http://192.168.1.88:9090'
});
```

`lightTagsLedPath` 默认是 `/wms/associate/lightMovingTagsLed/v2`，但这个路径在 `loadConfig()` 时**可能被数据库配置覆盖**为 `/wms/associate/lightTagsLed`。

### 1.3 根本原因分析

问题可能不是 `resultCode` 检查本身失败，而是以下原因之一：

1. **代理转发时请求体包装导致 PTL 响应异常**：代理将单对象包装为 `[{...}]`，某些 PTL 端点可能返回错误而非预期格式
2. **代理返回非 JSON 响应**：PTL 可能返回非标准格式，`response.json()` 解析失败，返回空对象 `{}`
3. **前端 axios 拦截器吞掉了响应细节**：`response => response.data` 在异常时返回 `undefined`
4. **`config.lightTagsLedPath` 被空值覆盖**：数据库没有配置时，前端可能把路径覆盖为空字符串

## 二、解决方案

### 方案核心思路：让后端代理归一化响应格式，前端增强兼容性

**后端改动**：
- 在代理层对所有写操作响应做格式归一化，确保无论 PTL 返回什么格式，前端都能拿到 `{resultCode, resultMsg}` 标准格式

**前端改动**：
- 增强 `resultCode` 检查逻辑，兼容多种响应格式
- 增加响应日志打印，方便排查问题

---

### 2.1 后端代理层归一化（proxy.py）

**修改位置**：[proxy.py](file:///f:/pick/AI项目/PtlTestSystem/backend/app/api/proxy.py) 第129-152行，`proxy_ptl_request` 函数的响应返回部分

**当前代码**：
```python
return JSONResponse(
    content=response_content if response_content is not None else {},
    status_code=response.status_code
)
```

**修改后**：对数组包装类接口增加响应归一化

```python
# 归一化写操作接口的响应格式
# 有些 PTL 接口返回 {datalist: [], resultCode: 10, resultMsg: "..."}
# 有些返回 [{resultCode: 10, resultMsg: "..."}]
# 统一返回 {resultCode, resultMsg} 格式
normalized_response = response_content

if path in array_apis or any(path.startswith(api) for api in array_apis):
    if isinstance(normalized_response, list) and len(normalized_response) > 0:
        # 响应是数组，取第一个元素的 resultCode/resultMsg
        first = normalized_response[0]
        normalized_response = {
            "resultCode": first.get("resultCode", 0),
            "resultMsg": first.get("resultMsg", "")
        }
    elif isinstance(normalized_response, dict):
        # 保底：不管有没有 datalist，确保 resultCode 和 resultMsg 存在
        if "resultCode" not in normalized_response and "datalist" in normalized_response:
            normalized_response["resultCode"] = 10
            normalized_response["resultMsg"] = "success"

return JSONResponse(
    content=normalized_response if normalized_response is not None else {},
    status_code=response.status_code
)
```

**归一化逻辑**：
1. 如果 PTL 返回的是数组 `[{resultCode: 10, ...}]`，取第一个元素的结果
2. 如果 PTL 返回的是对象但有 `datalist` 没 `resultCode`，补充 `resultCode: 10`
3. 如果 PTL 返回正常 `{resultCode: 10, resultMsg: "success"}`，原样透传

### 2.2 前端增强兼容检查

**修改位置**：[ScreenRefresh.vue](file:///f:/pick/AI项目/PtlTestSystem/frontend/src/views/ScreenRefresh.vue)

所有 `resultCode === 10` 的判断共有 6 处（executeSingleRefresh、executeSingleLight、executeBatchRefresh、executeBatchLight、executeSequentialRefresh、executeSequentialLight）。

提取为公共工具函数，在所有模式中复用：

```javascript
// 判断 API 响应是否成功，兼容多种 PTL 响应格式
const isApiSuccess = (response) => {
  if (!response) return false;
  if (response.resultCode === 10) return true;
  // 兼容 datalist 包裹格式: {datalist: [{resultCode: 10}]}
  if (Array.isArray(response.datalist) && response.datalist.length > 0) {
    return response.datalist.every(item => item.resultCode === 10);
  }
  // 兼容数组响应格式: [{resultCode: 10}]
  if (Array.isArray(response) && response.length > 0) {
    return response.every(item => item.resultCode === 10);
  }
  return false;
};

// 获取 API 错误消息
const getApiErrorMsg = (response) => {
  if (!response) return '未知错误';
  return response.resultMsg || response.resultMessage || 
    (Array.isArray(response) && response[0]?.resultMsg) || '未知错误';
};
```

然后将所有 `if (response && response.resultCode === 10)` 替换为 `if (isApiSuccess(response))`，所有 `response?.resultMsg || '未知错误'` 替换为 `getApiErrorMsg(response)`。

### 2.3 增加调试日志

在 `config` 加载完成后打印实际使用的路径，方便排查配置问题：

```javascript
// 在 loadConfig 成功后加一行
console.log('当前点灯路径:', config.lightTagsLedPath);
```

在 Light API 调用返回后加 `console.log` 打印响应内容：

```javascript
const response = await screenApi.lightTagLed(data, config.lightTagsLedPath);
console.log('点灯响应:', JSON.stringify(response));
```

## 三、需要修改的文件

| 文件 | 修改内容 | 影响范围 |
|------|----------|----------|
| [proxy.py](file:///f:/pick/AI项目/PtlTestSystem/backend/app/api/proxy.py) | 在 `proxy_ptl_request` 返回前对写操作响应做格式归一化 | 后端所有 PTL 代理转发 |
| [ScreenRefresh.vue](file:///f:/pick/AI项目/PtlTestSystem/frontend/src/views/ScreenRefresh.vue) | ①新增 `isApiSuccess()` 和 `getApiErrorMsg()` 工具函数<br>②所有 6 处 `resultCode` 检查替换为工具函数<br>③`loadConfig` 后增加路径日志 | 前端所有发送模式 |

## 四、验证步骤

1. 重启后端服务
2. 打开浏览器 DevTools Console
3. 勾选标签，切换到"单个模式"，执行点灯
4. 观察 Console 中的"点灯响应"日志，确认响应格式
5. 确认点灯标签状态显示"已发送"（而非"更新失败"）
6. 切换到"批量模式"和"排队模式"，分别测试点灯
7. 确认三种模式下的刷屏操作也不受影响
