# Docker沙箱快速开始指南

## 快速部署(5分钟)

### 1. 构建沙箱镜像

```bash
cd /Users/suifeng/Project/MetaGPT
./build-sandbox.sh
```

预期输出:
```
Building MetaGPT sandbox Docker image...
✓ Sandbox image built successfully: metagpt-sandbox:latest
```

### 2. 配置环境变量(可选)

如果需要自定义配置:

```bash
cp .env.example .env
# 编辑 .env 文件
```

默认配置已经足够安全,可以直接使用。

### 3. 启动服务

```bash
cd mgx_clone/backend
python main.py
```

### 4. 验证沙箱工作

创建一个测试项目,在Agent执行过程中:

1. Agent看到的工作目录应该是 `/workspace`
2. 无法访问 `/workspace` 之外的目录
3. 资源使用受到限制

## 配置说明

### 默认配置(推荐)

```env
ENABLE_DOCKER_SANDBOX=true      # 启用沙箱
SANDBOX_CPU_LIMIT=2.0           # 2核CPU
SANDBOX_MEMORY_LIMIT=4g         # 4GB内存
SANDBOX_TIMEOUT=1800            # 30分钟超时
SANDBOX_NETWORK_MODE=bridge     # 允许网络访问
```

### 高安全配置

如果不需要访问外部API:

```env
ENABLE_DOCKER_SANDBOX=true
SANDBOX_CPU_LIMIT=1.0           # 降低CPU限制
SANDBOX_MEMORY_LIMIT=2g         # 降低内存限制
SANDBOX_TIMEOUT=900             # 15分钟超时
SANDBOX_NETWORK_MODE=none       # 完全网络隔离
```

### 开发/调试配置

临时禁用沙箱进行调试:

```bash
export ENABLE_DOCKER_SANDBOX=false
python main.py
```

## 监控和管理

### 查看运行中的沙箱容器

```bash
docker ps | grep metagpt
```

### 查看容器资源使用

```bash
docker stats $(docker ps -q --filter "name=metagpt-")
```

### 手动清理容器

```bash
# 停止所有metagpt容器
docker stop $(docker ps -q --filter "name=metagpt-")

# 删除所有metagpt容器
docker rm $(docker ps -aq --filter "name=metagpt-")
```

### 查看容器日志

```bash
docker logs metagpt-<project-id>
```

## 常见问题

### Q: 如何知道沙箱是否启用?

A: 查看后端日志,应该看到:
```
INFO: Sandbox started for project <project-id>
INFO: Sandbox cleaned up for project <project-id>
```

### Q: 沙箱失败会怎样?

A: 系统会自动降级到非沙箱模式,并在日志中警告:
```
WARNING: Docker sandbox requested but not available. Running without isolation.
```

### Q: 如何更新沙箱镜像?

A: 重新构建镜像:
```bash
./build-sandbox.sh
```

### Q: 沙箱会影响性能吗?

A: 影响很小:
- 容器启动: 2-5秒
- 命令执行: 几乎无额外开销
- 内存开销: 每个容器约100MB

## 安全验证

### 测试1: 路径隔离

在项目生成过程中,Agent执行的 `pwd` 命令应该返回:
```
/workspace
```

而不是主机路径如:
```
/Users/suifeng/Project/MetaGPT/workspace/project_xxx
```

### 测试2: 父目录访问限制

尝试让Agent执行 `cd .. && ls`,应该无法访问 `/workspace` 之外的内容。

### 测试3: 资源限制

使用 `docker stats` 监控,CPU和内存使用应该不超过配置的限制。

## 故障排查

### 错误: "Docker image not found"

```bash
./build-sandbox.sh
```

### 错误: "Docker not available"

确保Docker正在运行:
```bash
docker ps
```

### 错误: "Permission denied"

将用户添加到docker组:
```bash
sudo usermod -aG docker $USER
# 重新登录
```

## 下一步

- 阅读完整文档: [DOCKER_SANDBOX.md](./DOCKER_SANDBOX.md)
- 自定义沙箱配置: 编辑 `.env` 文件
- 监控生产环境: 设置Docker监控和告警

## 支持

如有问题,请查看:
1. 后端日志: `mgx_clone/backend/logs/`
2. Docker日志: `docker logs <container-id>`
3. 完整文档: `DOCKER_SANDBOX.md`
