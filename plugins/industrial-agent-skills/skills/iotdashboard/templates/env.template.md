# 环境变量模板（凭据只放在本机，本文件不进版本库）

> 变量名是**数据源无关**的：默认以 IoTDB 为例，换成其他 IoT / 时序数据源
> （InfluxDB、TDengine、OPC UA、Kafka、业务 API 等）时，只改 `DATASOURCE_TYPE`
> 和对应连接参数即可，页面与数据服务层不用改。

## 用法

1. 把下面的变量清单复制到项目根目录的 `.env`（或由企业秘密管理注入）。
2. 确认 `.env` 已写进 `.gitignore`，**不要提交真实值**。
3. 不要把真实值粘到聊天、截图、前端代码或任何外部/云端服务里。

## 变量清单（复制到 `.env`）

```dotenv
# 数据源类型：iotdb | influxdb | tdengine | opcua | kafka | business_api ...
DATASOURCE_TYPE=iotdb

# 只读账号（由管理员通过认可渠道交付；账号须在库侧限定为只读）
DATASOURCE_RO_USER=replace_me
DATASOURCE_RO_PASS=replace_me

# 连接位置（非秘密；与 datasource.config.yaml 对应）
DATASOURCE_HOST=replace_me
DATASOURCE_PORT=replace_me
DATASOURCE_REST_PORT=replace_me    # 仅当走 HTTP/REST 时使用

# 查询约束（有界只读）
DATASOURCE_MAX_TIME_RANGE=24h
DATASOURCE_MAX_ROWS=5000
DATASOURCE_QUERY_TIMEOUT_MS=15000

# 应用侧（示例）
APP_ENV=dev
APP_PORT=8080
```

## 安全提醒

- 真正的用户名 / 密码只存本机 `.env` 或本机秘密存储；配置模板里只写“变量名”，不写值。
- 敏感信息只留在本机，禁止上传或发送到任何外部/云端（含外部大模型、在线粘贴板、公有仓库、日志上报）。
- 发现凭据疑似泄露，立即在数据源侧轮换/作废，并按最小权限重建只读账号。
