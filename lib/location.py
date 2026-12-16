import requests


def get_current_location_by_ip() -> dict:
    # 현재 IP 기반 위치 조회
    """현재 사용자의 대략적인 위치(도시, 위도, 경도)를 조회합니다."""
    res = requests.get("https://ipinfo.io", timeout=5).json()
    return {"city": res.get('city'),
            "region": res.get('region'),
            "loc": res.get('loc').split(',')}
