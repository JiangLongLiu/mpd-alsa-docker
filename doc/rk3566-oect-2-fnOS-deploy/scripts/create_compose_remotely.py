#!/usr/bin/env python3
"""
通过SSH在远程主机上创建docker-compose.yml文件
"""

import paramiko

def create_docker_compose_remotely():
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

    # docker-compose.yml内容
    compose_content = """version: '3.8'

services:
  mpd-alsa:
    image: giof71/mpd-alsa:latest
    container_name: mpd-alsa-rk3566
    restart: unless-stopped
    devices:
      - /dev/snd:/dev/snd
    ports:
      - "16600:6600"
      - "18000:8000"
    environment:
      - ALSA_OUTPUT_CREATE=yes
      - ALSA_OUTPUT_NAME=CM108_USB_Sound_Card
      - ALSA_OUTPUT_DEVICE=hw:DAC
      - USER_MODE=no
      - MUSIC_DIRECTORY=/music
    volumes:
      - ./music:/music:ro
      - ./db:/db
      - ./playlists:/playlists
      - ./log:/log
      - ./user-config:/user/config
"""

    # 远程目录路径
    remote_dir = "/vol1/docker/mycontainers/mpd-alsa-docker"
    remote_file = f"{remote_dir}/docker-compose.yml"
    
    # 创建SSH客户端
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname, port=port, username=username, password=password)
        
        # 确保远程目录存在
        stdin, stdout, stderr = ssh.exec_command(f"mkdir -p {remote_dir}")
        stdout.channel.recv_exit_status()
        
        # 使用Python在远程主机上创建文件
        python_script = f"""
import os
content = '''{compose_content}'''
with open('{remote_file}', 'w') as f:
    f.write(content)
print("File created successfully")
"""
        stdin, stdout, stderr = ssh.exec_command(f"python3 -c \"{python_script}\"")
        output = stdout.read().decode()
        error = stderr.read().decode()
        
        if output:
            print(output)
        if error:
            print(f"Error: {error}")
            
    except Exception as e:
        print(f"执行过程中发生错误: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    create_docker_compose_remotely()