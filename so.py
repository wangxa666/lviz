import socket

target = '47.98.149.241'
ports = range(9000, 9999)

for port in ports:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # s.settimeout(1)
    result = s.connect_ex((target, port))
    if result == 0:
        print(f"Port {port} is =======================================================================================open")
    else:
        print(f"Port {port} is close")
    s.close()

# deb http://mirrors.tuna.tsinghua.edu.cn/ubuntu/ focal main restricted universe multiverse
# deb http://mirrors.tuna.tsinghua.edu.cn/ubuntu/ focal-updates main restricted universe multiverse
# deb http://mirrors.tuna.tsinghua.edu.cn/ubuntu/ focal-security main restricted universe multiverse
# deb http://mirrors.tuna.tsinghua.edu.cn/ubuntu/ focal-backports main restricted universe multiverse