from typing import Optional
import edge_tts
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

app = FastAPI(title="DeskBot Edge-TTS Relay")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class SpeechRequest(BaseModel):
    model: str = "edge-tts"
    input: str
    voice: Optional[str] = "vi-VN-HoaiMyNeural"
    response_format: Optional[str] = "mp3"


@app.get("/v1/health")
async def health():
    return {"status": "ready", "engine": "edge-tts"}


@app.post("/v1/audio/speech")
async def speech(req: SpeechRequest):
    text = (req.input or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Input text is empty")

    voice = (req.voice or "vi-VN-HoaiMyNeural").strip()
    comm = edge_tts.Communicate(text=text, voice=voice, rate="+0%")
    buf = bytearray()
    async for chunk in comm.stream():
        if chunk.get("type") == "audio" and chunk.get("data"):
            buf.extend(chunk["data"])

    if not buf:
        raise HTTPException(status_code=502, detail="Empty audio from edge-tts")

    return Response(content=bytes(buf), media_type="audio/mpeg")
