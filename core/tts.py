import io
import os
import wave
import logging

log = logging.getLogger("tts")

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")
MODEL_PATH = os.path.join(MODEL_DIR, "kokoro-v1.0.onnx")
VOICES_PATH = os.path.join(MODEL_DIR, "voices-v1.0.bin")

# Piper model paths
PIPER_DIR = os.path.join(MODEL_DIR, "piper")
PIPER_VOICES = {
    "alan": os.path.join(PIPER_DIR, "en_GB-alan-medium.onnx"),
    "southern_english_female": os.path.join(PIPER_DIR, "en_GB-southern_english_female-low.onnx"),
}

_KOKORO = None
_PIPER = {}


class BaseTTSEngine:
    async def generate(self, text: str) -> bytes:
        raise NotImplementedError


class KokoroEngine(BaseTTSEngine):
    def __init__(self, voice="bf_emma", speed=1.0):
        global _KOKORO
        self.voice = voice
        self.speed = speed
        if _KOKORO is None:
            from kokoro_onnx import Kokoro
            log.info("Loading Kokoro model from %s", MODEL_PATH)
            _KOKORO = Kokoro(MODEL_PATH, VOICES_PATH)
            log.info("Kokoro model loaded OK")

    async def generate(self, text: str) -> bytes:
        import soundfile as sf
        global _KOKORO
        samples, sample_rate = _KOKORO.create(text, voice=self.voice, speed=self.speed, lang="en-gb")
        buf = io.BytesIO()
        sf.write(buf, samples, sample_rate, format="WAV")
        buf.seek(0)
        return buf.read()


class PiperEngine(BaseTTSEngine):
    def __init__(self, voice="alan", speed=1.0):
        from piper.voice import PiperVoice
        from piper.config import SynthesisConfig
        self.voice_id = voice
        self.speed = speed
        model_path = PIPER_VOICES.get(voice, list(PIPER_VOICES.values())[0])
        if voice not in _PIPER:
            log.info("Loading Piper voice: %s from %s", voice, model_path)
            _PIPER[voice] = PiperVoice.load(model_path)
        self._syn_config = SynthesisConfig(length_scale=1.0 / max(speed, 0.3))

    def _set_speed(self, speed):
        from piper.config import SynthesisConfig
        self.speed = speed
        self._syn_config = SynthesisConfig(length_scale=1.0 / max(speed, 0.3))

    async def generate(self, text: str) -> bytes:
        pipe_voice = _PIPER[self.voice_id]
        buf = io.BytesIO()
        w = wave.open(buf, 'wb')
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(pipe_voice.config.sample_rate)
        for chunk in pipe_voice.synthesize(text, syn_config=self._syn_config):
            if chunk and hasattr(chunk, 'audio_int16_bytes'):
                w.writeframes(chunk.audio_int16_bytes)
        w.close()
        buf.seek(0)
        return buf.read()


# ── Factory ──

_PIPER_VOICE_LIST = [
    {"id": "alan", "name": "Alan (British Male)", "gender": "male", "accent": "British"},
    {"id": "southern_english_female", "name": "Southern English Female", "gender": "female", "accent": "British"},
]


def create_engine(engine_type: str = "kokoro", voice: str = "bf_emma", speed: float = 1.0) -> BaseTTSEngine:
    if engine_type == "kokoro":
        return KokoroEngine(voice=voice, speed=speed)
    elif engine_type == "piper":
        return PiperEngine(voice=voice, speed=speed)
    else:
        raise ValueError(f"Unknown TTS engine: {engine_type}")


def get_piper_voices():
    return _PIPER_VOICE_LIST
