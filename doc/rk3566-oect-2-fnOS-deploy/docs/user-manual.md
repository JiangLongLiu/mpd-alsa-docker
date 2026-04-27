# RK3566-OECT-2-fnOS MPD-ALSA 部署最终用户操作手册

## 概述
本手册介绍了如何在RK3566-OECT-2-fnOS主机上部署和管理mpd-alsa-docker容器服务，实现高质量音频播放功能。

## 系统要求
- 远程主机: RK3566-OECT-2-fnOS (192.168.123.54)
- USB声卡: CM108 USB Audio Device
- Docker和Docker Compose已安装
- 端口16600 (MPD) 和 18000 (HTTPD) 可用
- SSH访问权限

## 部署步骤

### 1. 准备工作
- 创建部署分支: `git checkout -b rk3566-oect-2-fnOS-deploy`
- 设置本地工作目录: `E:\Qoder_workspace\mpd-alsa-docker\doc\rk3566-oect-2-fnOS-deploy\`
- 准备SSH凭据文件: `password.csv`

### 2. 配置文件准备
- 创建docker-compose.yml文件，包含以下配置:
  - 镜像: giof71/mpd-alsa:latest
  - 端口映射: 16600:6600, 18000:8000
  - 设备映射: /dev/snd
  - 环境变量: ALSA_OUTPUT_CREATE=yes等
- 使用docker-compose-desensitizer进行脱敏处理

### 3. 文件传输
- 使用SCP脚本上传配置文件到远程主机
- 确保文件位于: `/vol1/docker/mycontainers/mpd-alsa-docker/`

### 4. 容器部署
- 使用SSH命令启动容器: `docker compose up -d`
- 验证容器运行状态: `docker compose ps`

### 5. 功能测试
- 检查端口监听状态
- 上传测试音频文件
- 使用mpc命令测试播放功能

## 日常操作

### 启动容器
```bash
ssh root@192.168.123.54
cd /vol1/docker/mycontainers/mpd-alsa-docker
docker compose up -d
```

### 停止容器
```bash
ssh root@192.168.123.54
cd /vol1/docker/mycontainers/mpd-alsa-docker
docker compose down
```

### 查看容器状态
```bash
ssh root@192.168.123.54
docker ps | grep mpd-alsa
```

### 查看日志
```bash
ssh root@192.168.123.54
docker logs mpd-alsa-rk3566
```

### 更新配置
1. 修改本地docker-compose.yml文件
2. 使用SCP脚本上传新配置
3. 重启容器: `docker compose down && docker compose up -d`

## 故障排除

### 端口冲突
- 检查端口占用: `ss -tuln | grep 16600` 或 `ss -tuln | grep 18000`
- 修改docker-compose.yml中的端口映射

### USB声卡未识别
- 检查USB设备: `lsusb | grep -i cm108`
- 确认声卡已正确连接到主机

### 容器无法启动
- 检查Docker服务状态
- 查看容器日志: `docker logs mpd-alsa-rk3566`
- 验证配置文件语法

## 安全注意事项
- 定期更新SSH密码
- 不要将包含敏感信息的文件提交到版本控制
- 使用脱敏工具处理配置文件
- 限制对MPD服务的访问权限

## 维护建议
- 定期更新Docker镜像
- 监控容器资源使用情况
- 备份重要配置文件和播放列表
- 定期检查系统日志