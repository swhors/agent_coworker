import platform

def get_os_type():
    os_type = platform.system()
    arch = platform.machine()
    return f"{os_type.lower()}.{arch}"


if __name__=="__main__":
    print(get_os_type())
