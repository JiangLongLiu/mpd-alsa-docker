#!/usr/bin/env python3
"""
SCP上传脚本 - 用于将配置文件上传到远程主机
"""

import os
import paramiko
from pathlib import Path

def upload_files_via_scp():
    # 读取密码文件获取凭据
    csv_path = r"E:\Qoder_workspace\mpd-alsa-docker\doc\rk3566-oect-2-fnOS-deploy\password.csv"
    
    # 解析CSV文件
    with open(csv_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        # 跳过标题行
        if len(lines) > 1:
            parts = lines[1].strip().split(',')
            if len(parts) >= 4:
                hostname = parts[0]
                username = parts[1]
                password = parts[2]
                port = int(parts[3])
            else:
                print("CSV格式不正确")
                return
        else:
            print("CSV文件为空或格式不正确")
            return

    # 本地文件路径
    local_config_dir = r"E:\Qoder_workspace\mpd-alsa-docker\doc\rk3566-oect-2-fnOS-deploy\configs"
    local_compose_file = os.path.join(local_config_dir, "docker-compose.yml")
    
    # 远程目录路径
    remote_dir = "/vol1/docker/mycontainers/mpd-alsa-docker"
    
    # 创建SSH客户端
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())  # 自动接受主机密钥
    
    try:
        ssh.connect(hostname, port=port, username=username, password=password)
        
        # 创建SFTP客户端
        sftp = ssh.open_sftp()
        
        try:
            # 创建远程目录
            try:
                sftp.stat(remote_dir)
            except IOError:
                sftp.mkdir(remote_dir)
                print(f"创建远程目录: {remote_dir}")
            
            # 上传docker-compose.yml文件
            remote_compose_file = os.path.join(remote_dir, "docker-compose.yml")
            sftp.put(local_compose_file, remote_compose_file)
            print(f"已上传: {local_compose_file} -> {remote_compose_file}")
            
            # 创建必要的子目录
            subdirs = ["music", "db", "playlists", "log", "user-config"]
            for subdir in subdirs:
                remote_subdir = os.path.join(remote_dir, subdir)
                try:
                    sftp.stat(remote_subdir)
                except IOError:
                    sftp.mkdir(remote_subdir)
                    print(f"创建远程子目录: {remote_subdir}")
                    
        finally:
            sftp.close()
            
    except Exception as e:
        print(f"上传过程中发生错误: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    upload_files_via_scp()