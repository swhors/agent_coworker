import json
from loguru import logger
from lib.weather import get_weather_by_loc


def get_weather(lat, lon) -> str:
    _weather_info = get_weather_by_loc(lat, lon)
    return json.dumps(_weather_info)


if __name__ == "__main__":
    from lib.location import get_current_location_by_ip
    location = get_current_location_by_ip()
    logger.info(location)
    weather_info = get_weather_by_loc(location['loc'][0], location['loc'][1])
    logger.info(weather_info)
