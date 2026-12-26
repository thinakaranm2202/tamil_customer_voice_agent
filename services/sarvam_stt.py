import os
import base64
from contextlib import asynccontextmanager

from sarvamai import (
    AsyncSarvamAI,
    RealtimeAudioInput,
    RealtimeFlush,
    RealtimeEnd,
)


@asynccontextmanager
async def connect_realtime_stt():

    api_key = os.getenv("SARVAM_API_KEY")

    if not api_key:
        raise ValueError("SARVAM_API_KEY missing in .env")

    client = AsyncSarvamAI(
        api_subscription_key=api_key
    )

    async with client.speech_to_text_realtime_streaming.connect(
        model="saaras:v4",
        language_code="auto",
        stream_type="fast",
        mode="transcribe",
        encoding="linear16",
        sample_rate="16000",
    ) as websocket:

        yield websocket


async def send_audio(websocket, pcm_audio: bytes):

    if not pcm_audio:
        return

    message = RealtimeAudioInput(
        audio=base64.b64encode(pcm_audio).decode("utf-8")
    )

    await websocket.send_realtime_audio_input(message)


async def receive_transcript(websocket):

    event = await websocket.recv()

    return {
        "event": getattr(event, "event", "unknown"),
        "text": getattr(event, "text", ""),
        "language": getattr(event, "language", None),
        "language_confidence": getattr(
            event, "language_confidence", None
        ),
    }


async def flush_audio(websocket):
    await websocket.send_realtime_flush(RealtimeFlush())


async def end_audio(websocket):
    await websocket.send_realtime_end(RealtimeEnd())