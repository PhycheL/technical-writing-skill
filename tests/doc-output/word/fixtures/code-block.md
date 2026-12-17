# 文件服务安装说明

## 1 安装

```yaml
server:
  host: 0.0.0.0

	port: 8080
storage:
  path: /data/files/archive/2026/backup-of-uploaded-documents-and-generated-reports-kept-for-ninety-days-before-removal
```

写好配置后，运行检查命令：

```text
check-config config.yaml
```

表 1-1 配置项

| 配置项 | 说明 |
|---|---|
| host | 监听地址 |
| port | 监听端口 |

```text
配置检查通过
```

- 打开端口
- 启动服务

```text
服务已启动
```

1. 打开浏览器。
2. 输入地址。

```text
http://localhost:8080
```

![图 1-1 登录界面](images/ui-login.png)
图 1-1 登录界面

```text
登录成功
```

### 1.1 卸载

```text
服务已停止
```

## 2 维护

维护时先停止服务。
