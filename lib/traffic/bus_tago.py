import requests
from loguru import logger
from lib.configs import load_configs
from lib.ascii import decode
from datetime import datetime
from lib.date import is_valid_date


def get_city_code(dep_city_name: str, arr_city_name: str, service_key: str, verbose=0) -> dict|None:
    """
    :param dep_city_name: dep_city_name
    :param arr_city_name: arr_city_name
    :param service_key: service_key
    :param verbose:
    :return: city_code, dict
    """
    city_code_url = "http://apis.data.go.kr/1613000/SuburbsBusInfo/GetCtyCodeList"
    city_code_params = {
        "serviceKey": service_key,
        "_type": "json"
    }

    result = requests.get(city_code_url, params=city_code_params, timeout=5)
    if verbose > 0:
        logger.info(result.status_code)
        logger.info(result.text)
    if result.status_code != 200:
        return {}

    body = result.json()
    if body is None:
        raise Exception('Body is None.')

    if 'response' not in body:
        raise Exception('Response is None.')
    body = body['response']

    if 'body' not in body:
        raise Exception('Body is None.')
    body = body['body']

    if 'items' not in body:
        raise Exception('Items is None.')
    body = body['items']

    if 'item' not in body:
        raise Exception('Item is None.')
    body = body['item']

    items = dict([(item['cityName'], item['cityCode']) for item in body])
    if verbose > 0:
        logger.info(f'items = {items}')
    cities = ",".join(items.keys())

    if dep_city_name not in cities or arr_city_name not in cities:
        return {}
    for name in items.keys():
        if dep_city_name in name:
            dep_city_name = name
        if arr_city_name in name:
            arr_city_name = name
    return {dep_city_name: items[dep_city_name],
            arr_city_name: items[arr_city_name]}


def get_term_code(city_id, term_name, service_key, verbose=0) -> dict:
    """
    :param city_id: city_id
    :param term_name: term_name
    :param service_key: service_key, 공공데이터포털에서 발급받은 Decoding 인증키 입력
    :param verbose: 디거깅 출력 유무 플래그
    :return: term_codes, dict
    """
    term_code_url = "http://apis.data.go.kr/1613000/SuburbsBusInfo/GetSuberbsBusTrminlList"
    term_code_params = {
        "serviceKey": service_key,
        "cityCode": city_id,  # 예: 성남터미널 ID
        "terminalNm": term_name,  # 예: 대전복합터미널 ID
        "numOfRows": 20,
        "pageNo": 1,
        "_type": "json"
    }

    response = requests.get(term_code_url, params=term_code_params, timeout=5).json()
    items = response["response"]["body"]["items"].get("item", [])
    total_count = response["response"]["body"]["totalCount"]
    if verbose > 0:
        logger.info(f'total_count = {total_count}')
    term_codes = {}
    for item in items:
        if verbose > 0:
            logger.info(f'item = {item}')
        term_codes[item['terminalNm']] = item['terminalId']
    return term_codes


def get_bus_schedules(dep_term_code: str,
                      arr_term_code: str,
                      start_dt: str,
                      service_key: str,
                      verbose=0) -> list[dict]:
    """
    :param dep_term_code: dep_term_code
    :param arr_term_code: arr_term_code
    :param start_dt: start_dt "20261209",  # 출발일 (YYYYMMDD)
    :param service_key: service_key, 공공데이터포털에서 발급받은 Decoding 인증키 입력
    :param verbose: 디거깅 출력 유무 플래그
    :return: bus_schedules, list[dict]
    """
    _ = verbose
    # 출발/도착 터미널 ID로 시간표 및 요금 조회
    schedule_url = "http://apis.data.go.kr/1613000/SuburbsBusInfo/GetStrtpntAlocFndSuberbsBusInfo"
    schedule_params = {
        "serviceKey": service_key,
        "depTerminalId": dep_term_code,
        "arrTerminalId": arr_term_code,
        "depPlandTime": start_dt,
        "numOfRows": 20,
        "pageNo": 1,
        "_type": "json"
    }
    res_sched = requests.get(schedule_url, params=schedule_params, timeout=5).json()
    items = res_sched["response"]["body"]["items"].get("item", [])
    bus_schedules = []
    for bus in items:
        schedule = {"등급": bus.get('gradeNm'), "출발": bus.get('depPlandTime'), "도착": bus.get('arrPlandTime'), "요금": str(bus.get('charge')) + "원"}
        bus_schedules.append(schedule)
    return bus_schedules


def search_bus_schedules(dep_city_name: str,
                         dep_term_name: str,
                         arr_city_name: str,
                         arr_term_name: str,
                         start_dt: str,
                         verbose = 0):
    """
    :param dep_city_name: dep_city_name
    :param dep_term_name: dep_term_name
    :param arr_city_name: arr_city_name
    :param arr_term_name: arr_term_name
    :param start_dt: start_dt
    :param verbose: verbose
    :return: bus_schedules, list[dict]
    """
    configs = load_configs()
    _service_key = None
    if 'openapi' in configs and 'data_portal' in configs['openapi'] and 'service_key' in configs['openapi']['data_portal']:
        _service_key = configs['openapi']['data_portal']['service_key']
        if len(_service_key) <= 0:
            raise Exception("서비스 키가 없습니다.")
    else:
        raise Exception("서비스 키가 없습니다.")
    _service_key = decode(_service_key)
    if verbose > 0:
        logger.info(f'service_key: {_service_key}')

    if not dep_city_name or not arr_city_name:
        raise Exception("도시명 정보가 없습니다. [" + dep_city_name + " -> " + arr_city_name + "]")

    city_codes = get_city_code(dep_city_name=dep_city_name,
                               arr_city_name=arr_city_name,
                               service_key=_service_key,
                               verbose=verbose)
    if not dep_term_name or not arr_term_name or not city_codes:
        raise Exception("더미널 이름 정보가 없습니다. [" + dep_term_name + " -> " + arr_term_name + "]")
    if verbose > 0:
        logger.info(f'city_codes: {city_codes}, {type(city_codes).__name__}')
        logger.info(f'city_codes: {city_codes.keys()}')
    keys = list(city_codes.keys())
    dep_city_name = str(keys[0])
    arr_city_name = str(keys[1])
    if verbose > 0:
        logger.info(f'dep_term_name: {dep_term_name}')
        logger.info(f'arr_city_name: {arr_city_name}')

    dep_term_codes = get_term_code(city_id=city_codes[dep_city_name],
                                   term_name=dep_term_name,
                                   service_key=_service_key,
                                   verbose=verbose)
    if not dep_term_codes:
        raise Exception("출발 터미널 정보가 없습니다. [" + dep_city_name + "." + dep_term_name + "]")

    if verbose > 0:
        logger.info(f'dep_term_codes: {dep_term_codes}')

    arr_term_codes = get_term_code(city_id=city_codes[arr_city_name],
                                   term_name=arr_term_name,
                                   service_key=_service_key,
                                   verbose=verbose)
    if not arr_term_codes:
        raise Exception("도착 터미널 정보가 없습니다. [" + arr_city_name + "." + arr_term_name + "]")

    if verbose > 0:
        logger.info(f'arr_term_codes: {arr_term_codes}')

    all_schedules = []
    for dep_term_name in dep_term_codes:
        logger.info(f'dep_term_code_info: {dep_term_codes[dep_term_name]}')
        dep_term_code = dep_term_codes[dep_term_name]
        for arr_term_name in arr_term_codes:
            logger.info(f'dep_term_code_info: {arr_term_codes[arr_term_name]}')
            arr_term_code = arr_term_codes[arr_term_name]
            if verbose > 0:
                logger.info(f'codes: {dep_term_code} => {arr_term_code}')
            schedules = get_bus_schedules(dep_term_code=dep_term_code,
                                          arr_term_code=arr_term_code,
                                          start_dt=start_dt,
                                          service_key=_service_key,
                                          verbose=verbose)
            all_schedules.append({"departure": dep_term_name, "arrival": arr_term_name, "schedules":schedules})
    return all_schedules


if __name__ == "__main__":
    _dep_city_name = "경기도"
    _arr_city_name = "강원도"
    _dep_term_name = "인덕원"
    _arr_term_name = "강릉"
    _start_dt = "20261209"
    _verbose = 1

    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("-s", "--start", action="store", dest="depart", default=None)
    parser.add_argument("-a", "--arrival", action="store", dest="arrival", default=None)
    parser.add_argument("-d", "--date", action="store", dest="date", default=None)
    args = parser.parse_args()

    if not args.depart or not args.arrival:
        raise Exception("출발지와 도착치 정보가 없습니다.")

    if "." not in args.depart or "." not in args.arrival:
        raise Exception("터미널 정보는 [도시명].[터미널] 형태이어야 합니다.")

    _dep_city_name, _dep_term_name = args.depart.split(".")
    _arr_city_name, _arr_term_name = args.arrival.split(".")

    if args.date is not None and is_valid_date(args.date) == False:
        raise Exception("시간 정보가 틀립니다. 시간 정보는 \"YYYYMMDD\"과 같아야 합니다. ")
    if args.date is None:
        _start_dt = datetime.today().strftime("%Y%m%d")
    else:
        _start_dt = args.date

    _all_schedules = search_bus_schedules(dep_city_name=_dep_city_name,
                                          dep_term_name=_dep_term_name,
                                          arr_city_name=_arr_city_name,
                                          arr_term_name=_arr_term_name,
                                          start_dt=_start_dt,
                                          verbose=_verbose)
    if not _all_schedules:
        logger.info(f'Have no bus schedules for {_dep_term_name}->{_arr_term_name}.')
    else:
        logger.info(f"Schedules for {_dep_term_name}->{_arr_term_name}:")
        for _schedules in _all_schedules:
            logger.info(str(_schedules["departure"] + " --> " + _schedules["arrival"]))
            for _schedule in _schedules["schedules"]:
                logger.info(_schedule)
