#!/usr/bin/env python3
"""
使用SCP上传docker-compose.yml文件到远程主机
"""

import os
import paramiko

def upload_via_scp():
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
    local_file = r"E:\Qoder_workspace\mpd-alsa-docker\doc\rk3566-oect-2-fnOS-deploy\configs\docker-compose.yml"
    
    # 远程目录路径
    remote_dir = "/vol1/docker/mycontainers/mpd-alsa-docker"
    remote_file = remote_dir + "/docker-compose.yml"  # 使用正斜杠而不是os.path.join
    
    # 创建SSH客户端
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname, port=port, username=username, password=password)
        
        # 创建SFTP客户端
        sftp = ssh.open_sftp()
        
        try:
            # 确保远程目录存在
            try:
                sftp.stat(remote_dir)
            except IOError:
                sftp.mkdir(remote_dir)
                print(f"创建远程目录: {remote_dir}")
            
            # 上传文件
            sftp.put(local_file, remote_file)
            print(f"已成功上传文件: {local_file} -> {remote_file}")
            
            # 验证文件是否存在
            try:
                sftp.stat(remote_file)
                print(f"验证成功: 远程文件 {remote_file} 存在")
            except IOError:
                print(f"验证失败: 远程文件 {remote_file} 不存在")
                
        finally:
            sftp.close()
            
    except Exception as e:
        print(f"上传过程中发生错误: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    upload_via_scp()