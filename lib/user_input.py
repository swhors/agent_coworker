import os
import sys
import queue
import logging
import platform
import tempfile
import threading
import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write

os.environ["CT2_VERBOSE"] = "-1"
os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"
for logger_name in ("faster_whisper", "httpx", "huggingface_hub"):
    logging.getLogger(logger_name).setLevel(logging.ERROR)

from faster_whisper import WhisperModel

# 2. Whisper 모델 1회 초기화
if platform.system() == "Darwin" and platform.machine() == "arm64":
    _device, _compute_type = "mps", "float16"
else:
    _device, _compute_type = "cpu", "int8"

stt_model = WhisperModel(
    "small",
    device=_device,
    compute_type=_compute_type,
    local_files_only=True,
)


def get_simultaneous_input(
    fs: int = 16000,
    silence_threshold: float = 0.015,
    silence_duration: float = 1.5,
) -> str:
    """
    키보드 입력과 마이크 음성 감지를 동시에 실행하여 먼저 완료된 입력을 반환합니다.
    - silence_threshold: 말소리로 인식할 음량 임계값 (환경에 맞게 0.01~0.03 조정)
    - silence_duration: 말을 멈춘 후 녹음을 종료할 무음 대기 시간(초)
    """
    result_queue = queue.Queue()
    stop_event = threading.Event()

    # [스레드 1] 키보드 입력 감시
    def keyboard_listener():
        try:
            text = input("\nI (입력 또는 바로 말씀하세요) : ").strip()
            if text and not stop_event.is_set():
                stop_event.set()
                result_queue.put(("text", text))
        except EOFError:
            pass

    # [스레드 2] 마이크 실시간 음성 감지 및 자동 녹음
    def voice_listener():
        chunk_duration = 0.2  # 0.2초 단위로 오디오 청크 수집
        chunk_samples = int(fs * chunk_duration)
        recorded_chunks = []
        is_speaking = False
        silence_time = 0.0

        with sd.InputStream(samplerate=fs, channels=1, dtype="float32") as stream:
            while not stop_event.is_set():
                data, _ = stream.read(chunk_samples)
                # 현재 오디오 청크의 음량(RMS) 계산
                volume = np.sqrt(np.mean(data ** 2))

                if volume > silence_threshold:
                    if not is_speaking:
                        is_speaking = True
                        sys.stdout.write("\r🎙️  음성 감지됨... 듣는 중...   ")
                        sys.stdout.flush()
                    silence_time = 0.0
                    recorded_chunks.append(data.copy())
                elif is_speaking:
                    recorded_chunks.append(data.copy())
                    silence_time += chunk_duration
                    # 일정 시간(1.5초) 이상 침묵하면 발화 종료로 간주하고 변환 시작
                    if silence_time >= silence_duration:
                        stop_event.set()
                        sys.stdout.write("\r⏳  음성 변환 중...              \n")
                        sys.stdout.flush()

                        audio_np = np.concatenate(recorded_chunks, axis=0)
                        audio_int16 = (audio_np * 32767).astype(np.int16)
                        
                        with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as tmp:
                            write(tmp.name, fs, audio_int16)
                            segments, _ = stt_model.transcribe(
                                tmp.name,
                                language="ko",
                                beam_size=5,
                                vad_filter=True,
                            )
                            transcribed = " ".join(s.text.strip() for s in segments).strip()

                        if transcribed:
                            print(f"인식된 음성: {transcribed}")
                            result_queue.put(("voice", transcribed))
                        else:
                            # 잡음이었다면 다시 대기하도록 빈 값 반환
                            result_queue.put(("empty", ""))
                        break

    t_kb = threading.Thread(target=keyboard_listener, daemon=True)
    t_mic = threading.Thread(target=voice_listener, daemon=True)
    t_kb.start()
    t_mic.start()

    # 둘 중 하나가 결과를 넣을 때까지 대기
    input_type, final_text = result_queue.get()
    return final_text
