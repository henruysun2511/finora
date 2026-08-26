import asyncio
import os
import sys
# pyrefly: ignore [missing-import]
from gtts import gTTS

# Ensure the app root is in the path so imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.llm.gemini_svc import GeminiClient
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

load_dotenv()

async def main():
    text_to_speak = "Hôm nay tôi đi ăn năm bát bún cá hết 200 đô. Sau đó đi đổ xăng hết 50 cành nữa."
    audio_path = os.path.join(os.path.dirname(__file__), "test_voice.mp3")

    print(f"Generating test audio: '{text_to_speak}'")
    tts = gTTS(text=text_to_speak, lang='vi')
    tts.save(audio_path)
    print(f"Saved audio to {audio_path}")
    
    with open(audio_path, "rb") as f:
        audio_bytes = f.read()
    
    print("\nRunning Voice-to-Receipt using Gemini Audio...")
    client = GeminiClient()
    receipt_data = await client.parse_voice_receipt(audio_bytes, mime_type="audio/mp3")
    
    print("\n--- LLM JSON Response ---")
    print(receipt_data.model_dump_json(indent=2))
    print("-------------------------")

if __name__ == "__main__":
    asyncio.run(main())
