
import os
import base64

from sarvamai import SarvamAI


def generate_speech(text, language_code="ta-IN"):

    api_key = os.getenv("SARVAM_API_KEY")

    if not api_key:
        raise ValueError("SARVAM_API_KEY missing")

    client = SarvamAI(
        api_subscription_key=api_key
    )

    response = client.text_to_speech.convert(
        text=text,
        language_code=language_code,
        model="bulbul:v3",
        speaker="ritu",
        output_audio_codec="wav",
        speech_sample_rate=22050,
    )

    audio_base64 = response.audios[0]

    return base64.b64decode(audio_base64)
