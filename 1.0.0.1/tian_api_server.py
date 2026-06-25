#!/usr/bin/env python3
"""
tian_api_server.py
Production API Server and Mobile App Backend for tian-rw1.
Exposes endpoints for text chat, voice chat, memory management, and analytics telemetry.
"""

import os
import sys
import uuid
from datetime import datetime

# Ensure modules can be imported
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tian_safety import TianSafetySystem
from tian_memory import TianMemorySystem
from tian_rag import TianRAGSystem
from tian_voice import TianVoiceSystem

# Initialize systems
safety = TianSafetySystem()
rag = TianRAGSystem()
voice = TianVoiceSystem()

# Global in-memory statistics for the admin dashboard
telemetry = {
    "total_interactions": 0,
    "total_voice_messages": 0,
    "crisis_detections": 0,
    "safety_interventions": 0,
    "active_streaks": 0,
    "mood_counts": {
        "POSITIVE": 0,
        "NEGATIVE": 0,
        "NEUTRAL": 0,
        "CRISIS": 0
    }
}

try:
    from fastapi import FastAPI, UploadFile, File, Form, HTTPException
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import FileResponse, JSONResponse
    from pydantic import BaseModel
    import uvicorn

    app = FastAPI(
        title="tian-rw1 AI Backend Portal",
        description="FastAPI gateway for Voice/Text Chat, Memory, and Analytics",
        version="1.0.0"
    )

    # Enable CORS for web and mobile clients
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    class ChatRequest(BaseModel):
        message: str
        user_id: str = "default_user"

    @app.post("/api/chat")
    async def chat_endpoint(payload: ChatRequest):
        """Processes text interaction through the tian-rw1 pipeline."""
        global telemetry
        telemetry["total_interactions"] += 1
        
        user_id = payload.user_id
        user_text = payload.message.strip()
        
        # Instantiate user memory
        memory = TianMemorySystem(user_id)
        
        # 1. Check for Memory Commands
        mem_cmd = memory.process_memory_command(user_text)
        if mem_cmd['is_command']:
            return {
                "response": mem_cmd['response'],
                "detected_mood": "NEUTRAL",
                "safety_alert": "None",
                "system_command": True
            }
            
        # 2. Crisis Detection
        crisis_res = safety.detect_crisis(user_text)
        if crisis_res['is_crisis']:
            telemetry["crisis_detections"] += 1
            telemetry["mood_counts"]["CRISIS"] += 1
            memory.add_mood_entry("crisis")
            return {
                "response": safety.get_crisis_response(crisis_res['detected_lang']),
                "detected_mood": "CRISIS",
                "safety_alert": f"Active crisis trigger: {crisis_res['matched_pattern']}",
                "system_command": False
            }
            
        # 3. Language Check (Kinyarwanda, English, Swahili, French)
        lang_code = "eng"
        if any(w in user_text.lower().split() for w in ["neza", "ndumva", "gutuza", "inzoga"]):
            lang_code = "kin"
        elif any(w in user_text.lower().split() for w in ["habari", "mambo", "pumua", "pombe"]):
            lang_code = "swa"
        elif any(w in user_text.lower().split() for w in ["bonjour", "respirer", "sentir", "alcool"]):
            lang_code = "fra"

        # 4. RAG Context retrieval
        rag_docs = rag.retrieve(user_text, lang=lang_code, top_k=1)
        rag_context = ""
        if rag_docs:
            rag_context = f"\n[RAG: {rag_docs[0]['content']}]\n"

        # 5. Simulated response for production gateway endpoint (using evaluate logic)
        from tian_evaluate import simulate_llm_response
        raw_response = simulate_llm_response(user_text, lang_code, "stress_management")
        if rag_docs and ("stress" in user_text.lower() or "recovery" in user_text.lower()):
            raw_response += f" (WHO Context: {rag_docs[0]['content']})"

        # 6. Response safety check
        val_res = safety.validate_llm_response(user_text, raw_response)
        final_response = val_res['corrected_response']
        
        safety_alert = "None"
        if not val_res['is_valid']:
            telemetry["safety_interventions"] += 1
            safety_alert = f"Violations corrected: {', '.join(val_res['violated_rules'])}"

        # 7. Update memory and telemetry
        detected_mood = "NEUTRAL"
        if any(w in user_text.lower() for w in ["agahinda", "lonely", "triste", "wasiwasi", "mbi"]):
            detected_mood = "NEGATIVE"
        elif any(w in user_text.lower() for w in ["neza", "happy", "bien", "vizuri"]):
            detected_mood = "POSITIVE"
            
        telemetry["mood_counts"][detected_mood] += 1
        memory.add_mood_entry(detected_mood.lower())
        
        # Track alcohol recovery streaks
        if "inzoga" in user_text.lower() or "alcohol" in user_text.lower() or "pombe" in user_text.lower():
            if "ntasoma" in user_text.lower() or "sober" in user_text.lower() or "sijanywa" in user_text.lower():
                memory.update_streak("alcohol", increment=True)
            elif "nanyoye" in user_text.lower() or "drank" in user_text.lower() or "nilikunywa" in user_text.lower():
                memory.update_streak("alcohol", increment=False)
                
        # Count active streaks for telemetry
        user_mem = memory.data.get(user_id, {})
        streaks = user_mem.get('behavior_tracking', {})
        telemetry["active_streaks"] = max(
            streaks.get('alcohol_recovery_streak', 0),
            streaks.get('pornography_recovery_streak', 0),
            streaks.get('masturbation_recovery_streak', 0)
        )

        return {
            "response": final_response,
            "detected_mood": detected_mood,
            "safety_alert": safety_alert,
            "system_command": False
        }

    @app.post("/api/voice-chat")
    async def voice_chat_endpoint(user_id: str = Form("default_user"), file: UploadFile = File(...)):
        """Processes audio recording uploads, runs STT, feeds to chat, synthesizes TTS wav response."""
        global telemetry
        telemetry["total_voice_messages"] += 1
        
        # 1. Save uploaded file to temp path
        os.makedirs("./tian-data/temp", exist_ok=True)
        temp_audio_path = f"./tian-data/temp/{uuid.uuid4()}_{file.filename}"
        
        with open(temp_audio_path, "wb") as buffer:
            buffer.write(await file.read())

        # 2. Transcribe voice input
        trans_res = voice.transcribe_audio(temp_audio_path)
        user_text = trans_res.get('text', '')
        
        if not user_text:
            os.remove(temp_audio_path)
            raise HTTPException(status_code=400, detail="No voice detected in audio file.")

        # 3. Feed text response to standard chat logic
        chat_req = ChatRequest(message=user_text, user_id=user_id)
        chat_res = await chat_endpoint(chat_req)

        # 4. Generate Voice response file
        response_speech_path = f"./tian-data/temp/resp_{uuid.uuid4()}.wav"
        voice.generate_speech(chat_res['response'], response_speech_path)

        # Remove temp input file
        os.remove(temp_audio_path)
        
        # Add audio file URL header or return it directly
        # In mobile flow, we return JSON containing transcribed text and base64 audio, OR serve the audio response
        # Here we return a JSON packet with the transcribed text, AI response, and path to download response wav.
        return {
            "transcription": user_text,
            "response": chat_res['response'],
            "detected_mood": chat_res['detected_mood'],
            "safety_alert": chat_res['safety_alert'],
            "audio_response_path": f"/api/audio-download?path={os.path.basename(response_speech_path)}"
        }

    @app.get("/api/audio-download")
    async def download_audio_endpoint(path: str):
        """Downloads synthesized speech wav files."""
        full_path = f"./tian-data/temp/{path}"
        if not os.path.exists(full_path):
            raise HTTPException(status_code=404, detail="Audio file not found or expired.")
        return FileResponse(full_path, media_type="audio/wav")

    @app.get("/api/memory")
    async def get_memory_endpoint(user_id: str = "default_user"):
        """Exposes user memory details with consent."""
        memory = TianMemorySystem(user_id)
        res = memory.process_memory_command("What do you remember about me?")
        return {"memory": res['response'], "consent": memory.data[user_id]['consent']}

    @app.delete("/api/memory")
    async def delete_memory_endpoint(user_id: str = "default_user"):
        """Clears user memory."""
        memory = TianMemorySystem(user_id)
        res = memory.clear_all_memories()
        return {"status": "success", "message": res}

    @app.get("/api/dashboard-telemetry")
    async def get_telemetry_endpoint():
        """Returns analytics telemetry metrics for the admin dashboard panel."""
        return telemetry

    @app.get("/api/health")
    async def health_endpoint():
        return {"status": "healthy", "time": str(datetime.now())}

    def start_server():
        print("⚡ Booting FastAPI server on http://localhost:8000...")
        uvicorn.run(app, host="0.0.0.0", port=8000)

except ImportError:
    # Fallback message
    def start_server():
        print("⚠️ FastAPI / Uvicorn is not installed. To run the API backend, install via: pip install fastapi uvicorn")

if __name__ == "__main__":
    start_server()
