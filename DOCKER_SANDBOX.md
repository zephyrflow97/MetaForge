# Docker Sandbox 隔离方案

## 概述

为了解决Agent直接访问主机文件系统的安全问题,我们实现了基于Docker的沙箱隔离方案。

## 安全问题

在原始实现中存在以下安全隐患:

1. **工作目录暴露**: Agent可以看到主机的真实路径(如 `/Users/suifeng/Project/MetaGPT`)
2. **文件系统访问不受限**: 可以通过 `..` 访问父目录,突破workspace限制
3. **命令执行无沙箱**: Terminal工具直接在主机bash中执行命令
4. **无资源限制**: CPU、内存、磁盘、网络均无限制
5. **共享Python进程**: 所有agent运行在同一进程中,可能相互干扰

## 解决方案

### 架构设计

```
┌─────────────────────────────────────────────────┐
│           Host (mgx_clone backend)              │
│  ┌──────────────────────────────────────────┐   │
│  │      MetaGPT Service (Orchestrator)      │   │
│  └────────────┬─────────────────────────────┘   │
│               │ Docker API                       │
│  ┌────────────▼─────────────────────────────┐   │
│  │      Docker Container Manager            │   │
│  └────────────┬─────────────────────────────┘   │
└───────────────┼──────────────────────────────────┘
                │
    ┌───────────┴───────────┬──────────────┐
    │                       │              │
┌───▼────────┐  ┌──────────▼───┐  ┌──────▼──────┐
│ Container  │  │  Container   │  │  Container  │
│ Project-1  │  │  Project-2   │  │  Project-3  │
│            │  │              │  │             │
│ /workspace │  │  /workspace  │  │ /workspace  │
│ (isolated) │  │  (isolated)  │  │ (isolated)  │
└────────────┘  └──────────────┘  └─────────────┘
```

### 核心特性

1. **文件系统隔离**
   - 容器内工作目录固定为 `/workspace`
   - Agent看不到主机真实路径
   - 通过volume映射主机目录到容器 `/workspace`
   - 只读挂载必要的代码和配置

2. **资源限制**
   - CPU: 默认2核心
   - 内存: 默认4GB
   - 磁盘: 10GB(通过Docker配置)
   - 网络: 可选隔离或限速

3. **命令执行隔离**
   - 所有Terminal命令在容器内执行
   - 容器使用非root用户运行
   - 禁用危险系统调用

4. **生命周期管理**
   - 项目开始时创建容器
   - 项目完成后自动清理
   - 超时自动终止(默认30分钟)

## 使用方法

### 1. 构建沙箱镜像

```bash
# 使用提供的脚本
./build-sandbox.sh

# 或手动构建
docker build -f Dockerfile.sandbox -t metagpt-sandbox:latest .
```

### 2. 配置环境变量

复制 `.env.example` 到 `.env` 并根据需要修改:

```bash
cp .env.example .env
```

配置选项:

```env
# 启用/禁用沙箱
ENABLE_DOCKER_SANDBOX=true

# CPU限制(核心数)
SANDBOX_CPU_LIMIT=2.0

# 内存限制
SANDBOX_MEMORY_LIMIT=4g

# 超时时间(秒)
SANDBOX_TIMEOUT=1800

# 网络模式: bridge, none, host
SANDBOX_NETWORK_MODE=bridge

# Docker镜像
SANDBOX_IMAGE=metagpt-sandbox:latest
```

### 3. 启动服务

```bash
cd mgx_clone/backend
python main.py
```

### 4. 禁用沙箱(开发/调试)

如果需要临时禁用沙箱:

```bash
export ENABLE_DOCKER_SANDBOX=false
python main.py
```

## 验证隔离效果

### 测试1: 路径隔离

在Agent执行时,运行 `pwd` 命令应该返回 `/workspace` 而不是主机路径。

### 测试2: 父目录访问

尝试访问 `cd ..` 应该无法突破 `/workspace` 目录。

### 测试3: 资源限制

监控容器资源使用:

```bash
docker stats metagpt-<project-id>
```

### 测试4: 网络隔离

如果设置 `SANDBOX_NETWORK_MODE=none`,容器应该无法访问外部网络。

## 架构细节

### 文件结构

```
MetaGPT/
├── Dockerfile.sandbox              # 沙箱镜像定义
├── build-sandbox.sh                # 构建脚本
├── .env.example                    # 环境变量示例
├── DOCKER_SANDBOX.md              # 本文档
├── mgx_clone/backend/
│   ├── core/
│   │   └── config.py              # 配置(已添加沙箱选项)
│   ├── services/
│   │   ├── docker_sandbox.py      # Docker沙箱管理器
│   │   └── metagpt_service.py     # MetaGPT服务(已集成沙箱)
│   └── api/
│       └── websocket.py           # WebSocket处理器(已集成沙箱)
└── metagpt/tools/libs/
    └── terminal.py                # Terminal工具(已支持沙箱)
```

### 关键组件

#### 1. DockerSandbox (docker_sandbox.py)

负责Docker容器的生命周期管理:

- `start()`: 启动容器
- `exec_command()`: 在容器内执行命令
- `stop()`: 停止并清理容器
- `get_stats()`: 获取资源使用统计

#### 2. Terminal (terminal.py)

修改后支持沙箱执行:

- 如果提供了 `sandbox` 参数,命令在容器内执行
- 否则使用原有的本地执行逻辑(向后兼容)

#### 3. MetaGPTService (metagpt_service.py)

集成沙箱管理:

- 项目开始时创建沙箱
- 配置使用容器内路径 `/workspace`
- 项目结束时清理沙箱

## 性能影响

- **启动开销**: 容器启动约2-5秒
- **执行开销**: 命令执行几乎无额外开销
- **内存开销**: 每个容器约100MB基础内存
- **磁盘开销**: 镜像约500MB,每个容器约10MB

## 故障排查

### 问题1: Docker镜像未找到

```
Error: Docker image metagpt-sandbox:latest not found
```

解决: 运行 `./build-sandbox.sh` 构建镜像

### 问题2: Docker守护进程未运行

```
Error: Docker not available
```

解决: 启动Docker Desktop或Docker服务

### 问题3: 权限错误

```
Error: Permission denied
```

解决: 确保当前用户在docker组中:
```bash
sudo usermod -aG docker $USER
```

### 问题4: 容器无法访问网络

如果需要访问外部API(如OpenAI),确保:
```env
SANDBOX_NETWORK_MODE=bridge
```

## 安全最佳实践

1. **生产环境**: 始终启用沙箱 (`ENABLE_DOCKER_SANDBOX=true`)
2. **网络隔离**: 如果不需要外部API,使用 `SANDBOX_NETWORK_MODE=none`
3. **资源限制**: 根据服务器配置调整CPU和内存限制
4. **定期清理**: 定期清理未使用的容器和镜像
5. **监控**: 监控容器资源使用和异常行为

## 未来改进

1. **更细粒度的权限控制**: 使用AppArmor或SELinux
2. **网络策略**: 实现白名单机制,只允许访问特定域名
3. **磁盘配额**: 限制每个项目的磁盘使用
4. **审计日志**: 记录所有命令执行和文件访问
5. **多租户隔离**: 为不同用户使用不同的网络命名空间

## 参考资料

- [Docker Security](https://docs.docker.com/engine/security/)
- [Docker Resource Constraints](https://docs.docker.com/config/containers/resource_constraints/)
- [Python Docker SDK](https://docker-py.readthedocs.io/)
