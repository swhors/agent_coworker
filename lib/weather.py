import requests


def get_weather_by_loc(lat: float, lon: float) -> dict:
    """
    loc와 lon 정보로 그 지역의 날씨 정보를 가져 온다.

    :param lat: 위도
    :type lat: float
    :param lon: 경도
    :type lat: float
    """
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code"
    }
    res = requests.get(url, params=params, timeout=5)
    if res.status_code == 200:
        res = res.json()
        current = res.get("current", {})
        return {"현재 기온": str(current.get('temperature_2m')) + 'C',
                "풍속" : str(current.get('wind_speed_10m')) + 'km/h',
                "날씨 코드": current.get('weathercode'),
                "습도": str(current.get('relative_humidity_2m')) + '%'
        }
    else:
        print(f"error : code = {res.status_code}")
        return {}
