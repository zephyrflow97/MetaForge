# 安全更新: Docker沙箱隔离

## 🔒 重要安全改进

本次更新实现了Docker沙箱隔离,解决了Agent直接访问主机文件系统的安全问题。

## 🚨 之前存在的安全问题

1. **工作目录暴露**: Agent可以看到主机真实路径
2. **文件系统访问不受限**: 可以通过 `..` 访问父目录
3. **命令执行无沙箱**: 直接在主机bash执行命令
4. **无资源限制**: CPU、内存、磁盘、网络均无限制
5. **共享Python进程**: 所有agent运行在同一进程中

## ✅ 现在的安全保障

1. **完全文件系统隔离**: Agent只能看到 `/workspace`
2. **目录访问限制**: 无法突破容器边界
3. **沙箱命令执行**: 所有命令在隔离容器内执行
4. **资源限制**: 默认2核CPU、4GB内存
5. **进程隔离**: 每个项目独立容器

## 🚀 快速开始

### 1. 构建沙箱镜像

```bash
./build-sandbox.sh
```

### 2. 启动服务

```bash
cd mgx_clone/backend
python main.py
```

就这么简单! 沙箱会自动工作。

## 📋 验证安装

运行测试脚本:

```bash
python test_sandbox.py
```

预期输出:
```
============================================================
Docker Sandbox Implementation Test
============================================================
Testing Docker availability...
✓ Docker is available and running

Testing sandbox lifecycle...
  Starting sandbox container...
  ✓ Container started: abc123def456
  ✓ Command executed successfully: /workspace
  ✓ File access works: Hello from host!
  ✓ Directory isolation test completed
  ✓ Stats retrieved successfully
  ✓ Sandbox stopped and cleaned up

Testing Terminal integration...
  ✓ Sandbox started for Terminal test
  ✓ Terminal command execution works
  ✓ Terminal shows isolated path: /workspace
  ✓ Terminal test completed

============================================================
✓ All tests passed!
============================================================
```

## 📚 文档

- **快速开始**: [SANDBOX_QUICKSTART.md](./SANDBOX_QUICKSTART.md) - 5分钟部署指南
- **完整文档**: [DOCKER_SANDBOX.md](./DOCKER_SANDBOX.md) - 技术细节和架构
- **实施总结**: [IMPLEMENTATION_SUMMARY.md](./IMPLEMENTATION_SUMMARY.md) - 实施清单
- **配置示例**: [.env.example](./.env.example) - 环境变量配置

## ⚙️ 配置选项

创建 `.env` 文件(可选):

```env
# 启用沙箱(默认: true)
ENABLE_DOCKER_SANDBOX=true

# CPU限制(默认: 2.0核)
SANDBOX_CPU_LIMIT=2.0

# 内存限制(默认: 4g)
SANDBOX_MEMORY_LIMIT=4g

# 超时时间(默认: 1800秒 = 30分钟)
SANDBOX_TIMEOUT=1800

# 网络模式(默认: bridge)
# bridge: 允许网络访问
# none: 完全网络隔离
SANDBOX_NETWORK_MODE=bridge
```

## 🔧 故障排查

### Docker未运行

```bash
# macOS
# 启动 Docker Desktop

# Linux
sudo systemctl start docker
```

### 镜像未构建

```bash
./build-sandbox.sh
```

### 权限问题

```bash
sudo usermod -aG docker $USER
# 重新登录
```

### 临时禁用沙箱(调试用)

```bash
export ENABLE_DOCKER_SANDBOX=false
python main.py
```

## 📊 性能影响

- **容器启动**: 2-5秒
- **命令执行**: 几乎无额外开销
- **内存开销**: 每容器约100MB
- **磁盘开销**: 镜像约500MB

## 🛡️ 安全建议

### 生产环境
- ✅ 始终启用沙箱
- ✅ 使用网络隔离或限制
- ✅ 设置合理的资源限制
- ✅ 定期清理未使用的容器
- ✅ 监控容器资源使用

### 开发环境
- 可以临时禁用沙箱进行调试
- 使用 `bridge` 网络模式
- 适当提高资源限制

## 🔍 监控

### 查看运行中的容器

```bash
docker ps | grep metagpt
```

### 查看资源使用

```bash
docker stats $(docker ps -q --filter "name=metagpt-")
```

### 查看日志

```bash
docker logs metagpt-<project-id>
```

## 🆘 获取帮助

1. 查看快速开始指南: [SANDBOX_QUICKSTART.md](./SANDBOX_QUICKSTART.md)
2. 查看完整文档: [DOCKER_SANDBOX.md](./DOCKER_SANDBOX.md)
3. 运行测试脚本: `python test_sandbox.py`
4. 查看后端日志: `mgx_clone/backend/logs/`

## 📝 更新日志

### 2024-12-07
- ✅ 实现Docker沙箱隔离
- ✅ 添加资源限制
- ✅ 实现自动生命周期管理
- ✅ 添加完整文档和测试
- ✅ 保持向后兼容

## 🎯 下一步

1. 运行测试验证安装: `python test_sandbox.py`
2. 阅读快速开始指南: [SANDBOX_QUICKSTART.md](./SANDBOX_QUICKSTART.md)
3. 根据需要调整配置: 编辑 `.env` 文件
4. 启动服务: `cd mgx_clone/backend && python main.py`

---

**重要**: 这是一个重大的安全改进。建议所有用户更新并启用沙箱功能。
