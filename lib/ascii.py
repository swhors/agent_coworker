import re


def decode(text, encoding='utf-8'):
    # % 뒤에 16진수 두 자리([0-9a-fA-F]{2})가 연속으로 나오는 패턴을 찾아 바이트로 변환
    repl = lambda m: bytes.fromhex(m.group(0).replace('%', '')).decode(encoding)
    return re.sub(pattern=r'(?:%[0-9a-fA-F]{2})+', repl=repl, string=text)
