# RK3566-OECT-2-fnOS MPD-ALSA 部署项目

## 项目概述
本项目实现了将mpd-alsa-docker容器部署到RK3566-OECT-2-fnOS主机的完整流程，支持CM108 USB声卡的高质量音频播放。

## 目录结构
```
rk3566-oect-2-fnOS-deploy/
├── configs/              # 配置文件目录
│   ├── docker-compose.yml
│   └── .env
├── scripts/              # 自动化脚本
│   ├── scp_upload.py
│   ├── upload_audio.py
│   └── create_compose_remotely.py
├── docs/                 # 文档目录
│   ├── user-manual.md
│   └── deployment-guide.md
├── progress/             # 进度跟踪
│   └── deployment-progress.md
├── password.csv          # SSH凭据文件
└── HiddenCove.mp3        # 测试音频文件
```

## 部署流程
1. **准备工作** - 创建分支和环境
2. **环境检查** - 验证远程主机条件
3. **配置准备** - 创建和脱敏配置文件
4. **文件传输** - 上传配置到远程主机
5. **容器部署** - 启动和管理容器
6. **功能测试** - 验证服务可用性

## 关键组件
- **远程主机**: 192.168.123.54 (RK3566-OECT-2-fnOS)
- **USB声卡**: CM108 USB Audio Device
- **服务端口**: 16600 (MPD), 18000 (HTTPD)
- **容器镜像**: giof71/mpd-alsa:latest

## 文档索引
- [最终用户操作手册](docs/user-manual.md) - 日常操作和维护指南
- [部署进度记录](progress/deployment-progress.md) - 部署过程跟踪

## 自动化脚本
- `scp_upload.py` - 配置文件上传脚本
- `upload_audio.py` - 音频文件上传脚本
- `create_compose_remotely.py` - 远程配置文件创建脚本

## 安全说明
- SSH凭据存储在password.csv文件中
- 使用docker-compose-desensitizer处理敏感配置
- 不要将包含凭据的文件提交到版本控制

## 故障排除
常见问题和解决方案请参阅[最终用户操作手册](docs/user-manual.md)中的故障排除章节。