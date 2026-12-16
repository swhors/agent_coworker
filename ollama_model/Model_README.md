# Ollama에서 Modelfile을 작성하고 커스텀 모델을 적용하는 전체 설정 절차입니다.

(터미널에서 3단계만 순서대로 실행하시면 됩니다.)

## 1단계: 기존 모델의 원본 Modelfile 추출 (가장 안전한 방법)

기존 exaone3.5:7.8b의 원본 파라미터(temperature, stop 토큰 등)를 그대로 유지하기 위해 먼저 원본 설정을 파일로 내보냅니다.
``` bash
# 작업 폴더에서 실행
ollama show exaone3.5:7.8b --modelfile > Modelfile
```

## 2단계: Modelfile 편집 (.Tools 템플릿 추가)

생성된 Modelfile을 에디터(PyCharm, VS Code, nano 등)로 열고, 상단의 FROM /Users/... 경로를 FROM exaone3.5:7.8b로 바꾼 뒤 TEMPLATE 부분을 아래처럼 수정합니다.
```dockerfile
FROM exaone3.5:7.8b

TEMPLATE """{{- if .System }}[|system|]{{ .System }}[|endofturn|]
{{ end }}{{- if .Tools }}[|system|]사용 가능한 도구 목록:
{{ .Tools }}[|endofturn|]
{{ end }}{{- range .Messages }}{{- if eq .Role "user" }}[|user|]{{ .Content }}[|endofturn|]
{{ else if eq .Role "assistant" }}[|assistant|]{{- if .Content }}{{ .Content }}{{- end }}{{- if .ToolCalls }}{{- range .ToolCalls }}{"name": "{{ .Function.Name }}", "arguments": {{ .Function.Arguments }}}{{- end }}{{- end }}[|endofturn|]
{{ else if eq .Role "tool" }}[|user|]{{ .Content }}[|endofturn|]
{{ end }}{{- end }}[|assistant|]"""

PARAMETER stop "[|endofturn|]"
```

#### Modelfile 주요 지시어 설명

| 지시어 | 역할 | 비고 |
|--|--|--|
| FROM |기반이 될 원본 모델 지정 | FROM exaone3.5:7.8b |
| TEMPLATE | 프롬프트 입출력 형식 정의 | {{ .Tools }}가 있어야 Ollama가 tools 지원 모델로 인식 |
| PARAMETER | 모델 생성 옵션(온도, 컨텍스트 길이, 정지 토큰 등) | 예: PARAMETER num_ctx 8192 (컨텍스트 확장 시) |
| SYSTEM | 모든 대화에 기본으로 깔리는 시스템 프롬프트 | 필요 시 추가 가능 |


## 3단계: 새 모델 빌드 및 확인 (ollama create)

터미널에서 Modelfile이 저장된 폴더로 이동한 뒤 새 모델을 생성합니다.
``` bash
# 1. 커스텀 모델 생성 (이름은 자유롭게 지정 가능)
ollama create exaone3.5-tools:7.8b -f Modelfile

# 2. 생성된 모델 목록 확인
ollama list

# 3. tools 기능이 정상 활성화되었는지 확인 (Capabilities에 tools가 뜨면 성공)
ollama show exaone3.5-tools:7.8b
```

## 4단계: 파이썬 프로젝트 설정 변경

생성 완료 후 파이썬 코드의 g_configs["llm"]에서 모델 이름만 교체하면 즉시 적용됩니다.
``` python
# 기존: "ollama/exaone3.5:7.8b" (또는 "openai/exaone3.5:7.8b")
"model": "ollama/exaone3.5-tools:7.8b"
```
