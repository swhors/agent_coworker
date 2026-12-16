from loguru import logger
import requests
import json
import socket
import psutil
from lib.net_util import get_ethernet_ips


def get_ips_v1(interface: str = "all", verbose=0) -> str:
    """
        Retrieve the local network interface IP addresses of the authorized
        host machine for system diagnostics.
        Always use this tool when the user asks for the current IP address
        or network info.
    """
    _ = interface
    ether_ips = get_ethernet_ips()
    
    try:
        verbose = int(verbose)
    except (ValueError, TypeError):
        verbose = 0

    response = requests.get("http://ifconfig.me/")
    if verbose > 0:
        logger.info(f"Response Code: {response.status_code}")
    if response.status_code == 200:
        pub_ip = response.content.decode('utf-8')
    else:
        pub_ip = ether_ips[list(ether_ips.keys())[0]]
    if verbose > 0:
        logger.info(f'Pub   IP: {pub_ip}')
        logger.info(f"Local IP: {pub_ip}, {type(pub_ip).__name__}")
    ips = {'public_ip': pub_ip, 'private_ip': ether_ips}
    return json.dumps(ips)


def get_ips_v2(verbose=0) -> str:
    ip_info = {}
    for interface, addrs in psutil.net_if_addrs().items():
        # 루프백(lo0) 및 가상 터널(utun, awdl 등) 제외
        if interface.startswith(("lo", "utun", "awdl", "llw", "bridge")):
            continue
        if verbose:
            logger.info(f"{interface}: {addrs}")
        for addr in addrs:
            if addr.family == socket.AF_INET:
                ip_info[interface] = addr.address
    return json.dumps(ip_info)

if __name__ == "__main__":
    print(get_ips_v1(verbose=1))
