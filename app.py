import asyncio

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from dotenv import load_dotenv

from agents.conversation_agent import ConversationAgent

from services.sarvam_stt import (
    connect_realtime_stt,
    send_audio,
    receive_transcript,
)

from services.sarvam_tts import generate_speech
from services.voice_order_flow import VoiceOrderFlow


load_dotenv()

app = FastAPI(title="Tamil Customer Voice Agent")


@app.get("/")
async def home():
    return FileResponse("static/index.html")


@app.get("/health")
async def health():
    return {
        "status": "online",
        "agent": "ready",
        "voice_order": "enabled"
    }


@app.websocket("/chat")
async def chat(websocket: WebSocket):

    await websocket.accept()

    agent = ConversationAgent()
    messages = agent.new_conversation()

    try:
        while True:

            customer_message = await websocket.receive_text()

            if customer_message == "__RESET__":
                messages = agent.new_conversation()

                await websocket.send_json({
                    "type": "status",
                    "text": "Conversation restarted"
                })
                continue

            try:
                answer = await asyncio.to_thread(
                    agent.reply,
                    messages,
                    customer_message
                )

                await websocket.send_json({
                    "type": "answer",
                    "text": answer
                })

            except Exception as error:
                print("AI error:", error)

                await websocket.send_json({
                    "type": "error",
                    "text": "AI response failed"
                })

    except WebSocketDisconnect:
        print("Customer disconnected")


@app.websocket("/voice")
async def voice(websocket: WebSocket):

    await websocket.accept()

    agent = ConversationAgent()
    messages = agent.new_conversation()

    order_flow = VoiceOrderFlow()

    try:

        async with connect_realtime_stt() as sarvam_ws:

            await websocket.send_json({
                "type": "status",
                "text": "Voice agent connected"
            })

            # ---------------------------------
            # AGENT STARTS THE CONVERSATION
            # ---------------------------------

            greeting = (
                "வணக்கம்! TamilCart-க்கு உங்களை "
                "வரவேற்கிறோம். சொல்லுங்க, "
                "உங்களுக்கு என்ன உதவி வேண்டும்?"
            )

            greeting_audio = await asyncio.to_thread(
                generate_speech,
                greeting,
                "ta-IN"
            )

            await websocket.send_bytes(greeting_audio)

            print("Agent greeting played")

            # ---------------------------------
            # CUSTOMER AUDIO
            # ---------------------------------

            async def receive_audio():

                while True:

                    audio_data = await websocket.receive_bytes()

                    if audio_data:
                        await send_audio(
                            sarvam_ws,
                            audio_data
                        )

            # ---------------------------------
            # SPEECH RECOGNITION
            # ---------------------------------

            async def receive_sarvam():

                while True:

                    result = await receive_transcript(sarvam_ws)

                    if result["event"] == "transcript.final":

                        customer_message = result["text"].strip()

                        if not customer_message:
                            continue

                        print("Customer:", customer_message)

                        try:

                            # Check order conversation first
                            order_answer = await asyncio.to_thread(
                                order_flow.handle,
                                customer_message
                            )

                            if order_answer is not None:

                                answer = order_answer

                                print("Order flow response:", answer)

                            else:

                                # Normal AI conversation
                                answer = await asyncio.to_thread(
                                    agent.reply,
                                    messages,
                                    customer_message
                                )

                                print("AI response generated")

                            # Convert answer into Tamil voice
                            audio_data = await asyncio.to_thread(
                                generate_speech,
                                answer,
                                "ta-IN"
                            )

                            # Send voice to browser
                            await websocket.send_bytes(audio_data)

                        except Exception as error:

                            print("Voice processing error:", error)

                            await websocket.send_json({
                                "type": "error",
                                "text": "Voice response failed"
                            })

                    elif result["event"] == "error":

                        print("Sarvam STT error")

                        await websocket.send_json({
                            "type": "error",
                            "text": "Speech recognition failed"
                        })

            audio_task = asyncio.create_task(receive_audio())
            transcript_task = asyncio.create_task(receive_sarvam())

            tasks = [audio_task, transcript_task]

            try:

                await asyncio.wait(
                    tasks,
                    return_when=asyncio.FIRST_COMPLETED
                )

            finally:

                for task in tasks:
                    task.cancel()

                await asyncio.gather(
                    *tasks,
                    return_exceptions=True
                )

    except WebSocketDisconnect:

        print("Voice customer disconnected")

    except Exception as error:

        print("Voice connection error:", error)

        try:
            await websocket.send_json({
                "type": "error",
                "text": "Voice connection failed"
            })
        except Exception:
            pass