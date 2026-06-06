# -*- coding: utf-8 -*-
'''
@File    :   whisperASR.py
@Desc    :   Local Whisper ASR engine using faster-whisper.
             Auto-downloads model on first use. No API key needed.
             Model sizes: tiny(75MB), base(145MB), small(484MB), medium(1.5GB)
'''

import io
import base64
from ..builder import ASREngines
from ..engineBase import BaseASREngine
from digitalHuman.protocol import AudioMessage, TextMessage, AUDIO_TYPE
from digitalHuman.utils import logger, wavToMp3

__all__ = ["WhisperASR"]


@ASREngines.register("Whisper")
class WhisperASR(BaseASREngine):
    """Local Whisper ASR engine using faster-whisper.

    Models auto-download from HuggingFace on first use.
    Recommended: 'base' model for good Chinese accuracy (~145MB).
    """

    _model = None
    _model_size = None

    def _load_model(self, model_size: str, device: str, compute_type: str):
        """Lazy-load the whisper model (downloaded on first use)."""
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            raise RuntimeError(
                "faster-whisper not installed. Run: pip install faster-whisper"
            )

        if self._model is None or self._model_size != model_size:
            logger.info(f"[WhisperASR] Loading model '{model_size}' (first use will download)...")
            self._model = WhisperModel(
                model_size,
                device=device,
                compute_type=compute_type,
                download_root=None  # auto-download to cache
            )
            self._model_size = model_size
            logger.info(f"[WhisperASR] Model '{model_size}' loaded successfully.")

    async def run(self, input: AudioMessage, **kwargs) -> TextMessage:
        try:
            paramters = self.checkParameter(**kwargs)
            MODEL_SIZE = paramters.get("model_size", "base")
            DEVICE = paramters.get("device", "cpu")
            COMPUTE_TYPE = paramters.get("compute_type", "int8")
            LANGUAGE = paramters.get("language", "zh")

            # Load model (auto-downloads on first use)
            self._load_model(MODEL_SIZE, DEVICE, COMPUTE_TYPE)

            # Decode audio data
            audio_data = input.data
            if isinstance(audio_data, str):
                audio_data = base64.b64decode(audio_data)

            # Convert WAV to MP3 bytes, then save to temp file for faster-whisper
            if input.type == AUDIO_TYPE.WAV:
                audio_data = wavToMp3(audio_data)

            # Save audio to temp file (faster-whisper needs file path or numpy array)
            import tempfile
            import os
            import numpy as np
            from pydub import AudioSegment

            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
                tmp.write(audio_data)
                tmp_path = tmp.name

            try:
                # Transcribe
                segments, info = self._model.transcribe(
                    tmp_path,
                    language=LANGUAGE,
                    beam_size=5,
                    vad_filter=True,  # filter silence
                    vad_parameters=dict(
                        min_silence_duration_ms=500,
                    ),
                )

                # Collect all segments
                text_parts = []
                for segment in segments:
                    text_parts.append(segment.text)

                result = "".join(text_parts).strip()
                logger.debug(f"[WhisperASR] Result: {result}")

            finally:
                os.unlink(tmp_path)

            return TextMessage(data=result)

        except Exception as e:
            logger.error(f"[WhisperASR] Exception: {e}", exc_info=True)
            raise
