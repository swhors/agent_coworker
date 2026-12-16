# agent_coworker

## introduce

에인전트 프로그램입니다. 개인 프로젝트이며, 제작중입니다.

## feature

- mcp 연동
- mcp 모듈 동적 추가/삭제
- voice2text 지원
- ollama 연동
- 기본 llm 엔진 : exaone3.5-tools:7.8b.v01
- 툴 전용 llm 엔진 : ollama/qwen2.5:7b

** 기본 엔진은 exaone3.5에 tool 태그를 추가하여 재배포한 것입니다. 자체 생성하여야 합니다.

## run

```bashrc
 crewai01 % python mcp_main.py
 crewai01 % python main.py -a chat
```
