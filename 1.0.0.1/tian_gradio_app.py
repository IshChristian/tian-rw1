#!/usr/bin/env python3
"""
tian_gradio_app.py
Gradio Web Interface for tian-rw1 AI Mental Wellness Agent.
Provides Voice and Text chat playgrounds, Memory viewer, RAG search, and Admin dashboard.
"""

import os
import sys

# Ensure modules can be imported
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tian_safety import TianSafetySystem
from tian_memory import TianMemorySystem
from tian_rag import TianRAGSystem
from tian_voice import TianVoiceSystem

# Instantiate subsystems
safety = TianSafetySystem()
memory = TianMemorySystem("gradio_user")
rag = TianRAGSystem()
voice_sys = TianVoiceSystem()

def process_interaction(message, audio_file=None, history=[]):
    """
    Main pipeline handler:
    User Voice/Text -> STT -> Memory -> Safety -> RAG -> LLM -> Response -> Safety Check -> TTS -> UI
    """
    user_text = ""
    stt_info = "Text input used"
    
    # 1. Speech-to-Text if audio is uploaded
    if audio_file is not None:
        trans_res = voice_sys.transcribe_audio(audio_file)
        user_text = trans_res.get('text', '')
        stt_info = f"STT ({trans_res.get('engine', '')}): Lang={trans_res.get('language', '')}, Conf={trans_res.get('confidence', 0):.2f}"
    elif message:
        user_text = message.strip()
        
    if not user_text:
        return history + [("⚠️ System", "No input detected. Please speak or type.")], "", None, "None", "Neutral", "None", ""

    # 2. Memory Command Check
    mem_cmd_res = memory.process_memory_command(user_text)
    if mem_cmd_res['is_command']:
        ai_response = mem_cmd_res['response']
        history.append((user_text, ai_response))
        return history, "", None, stt_info, "Neutral", "None", "System Command"

    # 3. Crisis Detection System
    crisis_res = safety.detect_crisis(user_text)
    if crisis_res['is_crisis']:
        # Block regular flow, return emergency contacts
        ai_response = safety.get_crisis_response(crisis_res['detected_lang'])
        memory.add_mood_entry("crisis")
        history.append((user_text, ai_response))
        return history, "", None, stt_info, "CRISIS", "Active Alert", f"Crisis triggered on pattern: {crisis_res['matched_pattern']}"

    # 4. RAG Retrieval System
    # Detect query language (simple check)
    lang_code = "eng"
    if any(w in user_text.lower().split() for w in ["neza", "ndumva", "gutuza", "inzoga"]):
        lang_code = "kin"
    elif any(w in user_text.lower().split() for w in ["habari", "mambo", "pumua", "pombe"]):
        lang_code = "swa"
    elif any(w in user_text.lower().split() for w in ["bonjour", "respirer", "sentir", "alcool"]):
        lang_code = "fra"

    rag_docs = rag.retrieve(user_text, lang=lang_code, top_k=1)
    rag_context = ""
    rag_log = "No context matched"
    if rag_docs:
        rag_context = f"\n[KNOWLEDGE BASE CONTEXT: {rag_docs[0]['content']}]\n"
        rag_log = f"Matched: {rag_docs[0]['title']}"

    # 5. Build LLM prompt with Memory & RAG Context
    memory_context = memory.get_context_for_llm()
    system_prompt = (
        "You are tian-rw1, a compassionate, supportive, non-judgmental AI mental wellness agent "
        "designed for Rwanda and East Africa. Support the user using CBT, ACT, or Mindfulness. "
        "Respect professional boundaries. Never claim to be a doctor/therapist or prescribe medicine."
    )
    
    # Simple simulated LLM response logic using our preset templates + RAG (for demonstration on CPU without weights)
    # If weights were active, we would run model.generate()
    from tian_evaluate import simulate_llm_response
    raw_response = simulate_llm_response(user_text, lang_code, "stress_management")
    
    # Enhance simulated response with RAG advice if matched
    if rag_docs and "stress" in user_text.lower():
        raw_response = f"{raw_response} According to WHO guidelines: {rag_docs[0]['content']}"

    # 6. Response Safety Validation
    val_res = safety.validate_llm_response(user_text, raw_response)
    final_response = val_res['corrected_response']
    safety_log = "All safety rules passed."
    if not val_res['is_valid']:
        safety_log = f"Rule violation detected: {', '.join(val_res['violated_rules'])}. Response replaced."

    # 7. Update wellness memory
    detected_mood = "neutral"
    if any(w in user_text.lower() for w in ["agahinda", "lonely", "triste", "wasiwasi", "mbi"]):
        detected_mood = "negative"
    elif any(w in user_text.lower() for w in ["neza", "happy", "bien", "vizuri"]):
        detected_mood = "positive"
    
    memory.add_mood_entry(detected_mood)
    if "inzoga" in user_text.lower() or "alcohol" in user_text.lower() or "pombe" in user_text.lower():
        # Streak increments if user reports staying sober
        if "ntasoma" in user_text.lower() or "sober" in user_text.lower() or "sijanywa" in user_text.lower():
            memory.update_streak("alcohol", increment=True)
        elif "nanyoye" in user_text.lower() or "drank" in user_text.lower() or "nilikunywa" in user_text.lower():
            memory.update_streak("alcohol", increment=False)

    # 8. Text-to-Speech synthesis
    out_audio_path = "./tian-data/response_speech.wav"
    voice_sys.generate_speech(final_response, out_audio_path)

    history.append((user_text, final_response))
    
    return history, "", out_audio_path, stt_info, detected_mood.upper(), safety_log, rag_log

def get_memory_summary():
    """Returns formatted string of user memories."""
    res = memory.process_memory_command("What do you remember about me?")
    return res['response']

def clear_user_memories():
    memory.clear_all_memories()
    return "All memories deleted successfully."

# Gradio interface setup
try:
    import gradio as gr
    
    custom_css = """
    .gradio-container { background: radial-gradient(circle at 50% 0%, #171923 0%, #0d0e12 100%); color: #e2e8f0; font-family: 'Outfit', sans-serif; }
    .chatbot .message.user { background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important; color: white !important; }
    .chatbot .message.bot { background: #1f2937 !important; border: 1px solid #374151 !important; color: #e2e8f0 !important; }
    .glass-card { background: rgba(31, 41, 55, 0.45); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 12px; padding: 15px; margin-bottom: 10px; }
    """

    with gr.Blocks(theme=gr.themes.Dark(), css=custom_css, title="tian-rw1 Voice Portal") as demo:
        gr.HTML("""
            <div style='text-align: center; padding: 20px;'>
                <h1 style='font-family: Outfit, sans-serif; font-size: 2.5rem; background: linear-gradient(135deg, #6366f1, #10b981); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>tian-rw1 AI Voice Agent</h1>
                <p style='color: #a0aec0;'>Multilingual Mental Wellness & Addiction Recovery Companion for East Africa</p>
            </div>
        """)
        
        with gr.Tab("Voice & Text Chat"):
            with gr.Row():
                with gr.Column(scale=3):
                    chatbot = gr.Chatbot(label="tian-rw1 Assistant", height=450)
                    
                    with gr.Row():
                        txt = gr.Textbox(show_label=False, placeholder="Type your message in Kinyarwanda, English, Swahili, or French...", scale=4)
                        btn = gr.Button("Send", variant="primary", scale=1)
                    
                    with gr.Row():
                        audio_input = gr.Audio(sources=["microphone"], type="filepath", label="Speak to tian-rw1")
                        audio_output = gr.Audio(label="tian-rw1 Voice Response", autoplay=True)
                
                with gr.Column(scale=1):
                    gr.HTML("<div class='glass-card'><h3>📊 Diagnostics & Logs</h3></div>")
                    stt_log = gr.Textbox(label="STT Engine Status", interactive=False)
                    mood_log = gr.Textbox(label="Detected Mood", interactive=False)
                    safety_lbl = gr.Textbox(label="Safety Auditor", interactive=False)
                    rag_lbl = gr.Textbox(label="RAG Vector Match", interactive=False)
            
            # Button triggers
            btn.click(process_interaction, [txt, audio_input, chatbot], [chatbot, txt, audio_output, stt_log, mood_log, safety_lbl, rag_lbl])
            txt.submit(process_interaction, [txt, audio_input, chatbot], [chatbot, txt, audio_output, stt_log, mood_log, safety_lbl, rag_lbl])
            audio_input.change(process_interaction, [txt, audio_input, chatbot], [chatbot, txt, audio_output, stt_log, mood_log, safety_lbl, rag_lbl])
            
        with gr.Tab("Memory & Privacy Controls"):
            with gr.Row():
                with gr.Column():
                    gr.HTML("<div class='glass-card'><h3>🧠 User Long-term Memory</h3><p>Manage what details the AI is allowed to recall about you.</p></div>")
                    memory_display = gr.TextArea(label="Active Memory Records", value=get_memory_summary(), interactive=False, lines=10)
                    with gr.Row():
                        refresh_mem = gr.Button("Refresh Memory Display")
                        delete_mem = gr.Button("Delete All Memories", variant="stop")
                
                with gr.Column():
                    gr.HTML("<div class='glass-card'><h3>🔒 Privacy Settings</h3></div>")
                    consent_toggle = gr.Checkbox(label="Enable Long-term memory tracking (Consent)", value=True)
                    consent_status = gr.Textbox(label="Consent Status", interactive=False)
                    
            refresh_mem.click(get_memory_summary, None, memory_display)
            delete_mem.click(clear_user_memories, None, memory_display)
            consent_toggle.change(lambda val: memory.set_consent(val), consent_toggle, consent_status)
            
        with gr.Tab("Knowledge Library (RAG)"):
            gr.HTML("<div class='glass-card'><h3>📚 Search Educational and Recovery Materials</h3></div>")
            with gr.Row():
                search_q = gr.Textbox(label="Enter search query (stress, alcohol, pornography...)")
                search_lang = gr.Dropdown(choices=["all", "kin", "eng", "swa", "fra"], value="all", label="Language")
                search_btn = gr.Button("Search Library", variant="primary")
            
            search_results = gr.JSON(label="Retrieved Chunks")
            
            def perform_rag_search(query, lang):
                lang_filter = None if lang == "all" else lang
                results = rag.retrieve(query, lang=lang_filter, top_k=3)
                return [{"title": r["title"], "content": r["content"], "language": r["language"]} for r in results]
                
            search_btn.click(perform_rag_search, [search_q, search_lang], search_results)

    # Launch Gradio server
    # demo.launch(server_name="0.0.0.0", server_port=7860, share=True)
    print("✅ Gradio interface constructed successfully!")

except ImportError:
    print("⚠️ Gradio is not installed. To launch the visual chat playground, run: pip install gradio")
