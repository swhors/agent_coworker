import psutil
import socket

def get_ethernet_ips() -> dict[str, str]:
    ip_info = {}
    for interface, addrs in psutil.net_if_addrs().items():
        # 루프백(lo0) 및 가상 터널(utun, awdl 등) 제외
        if interface.startswith(("lo", "utun", "awdl", "llw", "bridge")):
            continue
        for addr in addrs:
            if addr.family == socket.AF_INET:
                ip_info[interface] = addr.address
    return ip_info
