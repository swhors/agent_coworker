import os
from tempfile import TemporaryDirectory
import sounddevice as sd
from scipy.io.wavfile import write
from faster_whisper import WhisperModel
from lib.os_util import get_os_type
from loguru import logger

os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"
if get_os_type() == "darwin.arm64":
    device = "mps"
    compute_type = "float16"
else:
    device = "cpu"
    compute_type = "int8"

def file_to_text(media_file: str, verbose=1):
    model = WhisperModel("small",
                         device=device,
                         compute_type=compute_type,
                         local_files_only=True)
    
    if media_file.split(".")[-1] not in ["mp3", "wav"]:
        raise Exception("Not supported file type")
    
    segments, info = model.transcribe(
        media_file,
        language="ko",
        beam_size=5,
        vad_filter=True
        )
    if verbose > 0:
        logger.info(f"감지된 언어: {info.language} (확률: {info.language_probability:.2f})")

    _full_text = " ".join(s.text.strip() for s in segments)

    if verbose > 0:
        logger.info(f"\n전체 결과 ==> {_full_text}")
    
    return _full_text


def mic_to_text(waiting_sec=10, verbose=1):
    _ = waiting_sec
    
    if verbose == 0:
        import logging
        os.environ["CT2_VERBOSE"] = "-1"
        logging.getLogger("faster_whisper").setLevel(logging.ERROR)
        logging.getLogger("httpx").setLevel(logging.WARNING)
        logging.getLogger("huggingface_hub").setLevel(logging.WARNING)
    
    with TemporaryDirectory() as tmpdir:
        _voice_file = f"{tmpdir}/mic_input.wav"
        fs = 16000  # Whisper 권장 샘플레이트(16kHz)
        seconds = 5  # 녹음 시간(초)
        _recording = sd.rec(int(seconds * fs), samplerate=fs, channels=1, dtype="int16")
        sd.wait()
        write(_voice_file, fs, _recording)
        model = WhisperModel("small",
                             device=device,
                             compute_type=compute_type,
                             local_files_only=True)
        segments, _ = model.transcribe(_voice_file, language="ko", vad_filter=True)
        _full_text = " ".join(s.text.strip() for s in segments)
        if verbose > 0:
            logger.info("인식 결과:", _full_text)
        return _full_text


if __name__ == "__main__":
    import argparse
    _verbose = 1
    parser = argparse.ArgumentParser()
    parser.add_argument("-d", "--data", dest="in_data_type", help="input data type, [file/mic]", default="file", type=str)
    parser.add_argument("-f", "--file", dest="file_name", help="input voice file name", action="store", type=str)
    parser.add_argument("-w", "--waiting", dest="waiting_sec", help="waiting time in sec for recording", action="store", type=int, default=10)
    args = parser.parse_args()
    
    if args.in_data_type == "file":
        if args.file_name is None:
            raise Exception("Please input file name")
        full_text = file_to_text(media_file=args.file_name, verbose=_verbose)
        print(full_text)
    elif args.in_data_type == "mic":
        full_text = mic_to_text(waiting_sec=int(args.waiting_sec), verbose=_verbose)
        print(full_text)
    else:
        raise Exception("Input data type is missing.")
