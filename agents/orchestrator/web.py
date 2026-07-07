"""AgriAdvisor Web UI — Simple chat interface using FastAPI."""

import asyncio
import os
from pathlib import Path

# Ensure GOOGLE_API_KEY is set before any ADK imports
_key = os.environ.get("GOOGLE_API_KEY", "")
if not _key:
    print("WARNING: GOOGLE_API_KEY not found in environment!")
else:
    print(f"API key loaded: {_key[:8]}...")

# Also try GEMINI_API_KEY as fallback
if not _key:
    _key = os.environ.get("GEMINI_API_KEY", "")
    if _key:
        os.environ["GOOGLE_API_KEY"] = _key
        print(f"Using GEMINI_API_KEY as fallback: {_key[:8]}...")

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.orchestrator.agent import orchestrator_agent

app = FastAPI(title="AgriAdvisor", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

runner = InMemoryRunner(agent=orchestrator_agent, app_name="agriadvisor")
sessions: dict[str, str] = {}


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


class ChatResponse(BaseModel):
    response: str
    agent_used: str = ""


HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AgriAdvisor</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #f0f4f0; height: 100vh; display: flex; flex-direction: column; }
        .header { background: linear-gradient(135deg, #2d7a3a, #4caf50); color: white; padding: 20px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .header h1 { font-size: 1.8em; margin-bottom: 5px; }
        .header p { opacity: 0.9; font-size: 0.95em; }
        .chat-container { flex: 1; overflow-y: auto; padding: 20px; max-width: 800px; margin: 0 auto; width: 100%; }
        .message { margin-bottom: 16px; display: flex; gap: 12px; animation: fadeIn 0.3s ease; }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        .message.user { flex-direction: row-reverse; }
        .avatar { width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.2em; flex-shrink: 0; }
        .message.user .avatar { background: #e3f2fd; }
        .message.bot .avatar { background: #e8f5e9; }
        .bubble { max-width: 75%; padding: 14px 18px; border-radius: 18px; line-height: 1.5; font-size: 0.95em; white-space: pre-wrap; }
        .message.user .bubble { background: #2196f3; color: white; border-bottom-right-radius: 4px; }
        .message.bot .bubble { background: white; color: #333; border-bottom-left-radius: 4px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }
        .input-area { padding: 16px 20px; background: white; border-top: 1px solid #e0e0e0; }
        .input-wrapper { max-width: 800px; margin: 0 auto; display: flex; gap: 12px; }
        input[type="text"] { flex: 1; padding: 14px 18px; border: 2px solid #e0e0e0; border-radius: 25px; font-size: 1em; outline: none; transition: border-color 0.2s; }
        input[type="text"]:focus { border-color: #4caf50; }
        button { padding: 14px 28px; background: #4caf50; color: white; border: none; border-radius: 25px; font-size: 1em; cursor: pointer; transition: background 0.2s; }
        button:hover { background: #388e3c; }
        button:disabled { background: #ccc; cursor: not-allowed; }
        .mic-btn { background: #f44336; padding: 14px 18px; border-radius: 50%; }
        .mic-btn:hover { background: #d32f2f; }
        .mic-btn.recording { background: #d32f2f; animation: pulse 1s infinite; }
        @keyframes pulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.1); } }
        .speak-btn { background: #ff9800; padding: 8px 12px; border-radius: 15px; font-size: 0.75em; margin-top: 6px; }
        .speak-btn:hover { background: #f57c00; }
        .typing { display: none; margin-bottom: 16px; }
        .typing.show { display: flex; }
        .typing .bubble { color: #999; }
        .dot-typing { display: flex; gap: 4px; align-items: center; }
        .dot-typing span { width: 8px; height: 8px; background: #999; border-radius: 50%; animation: bounce 1.4s infinite; }
        .dot-typing span:nth-child(2) { animation-delay: 0.2s; }
        .dot-typing span:nth-child(3) { animation-delay: 0.4s; }
        @keyframes bounce { 0%, 60%, 100% { transform: translateY(0); } 30% { transform: translateY(-8px); } }
        .examples { text-align: center; padding: 30px; color: #666; }
        .examples h3 { margin-bottom: 12px; color: #444; }
        .example-btn { display: inline-block; margin: 6px; padding: 10px 16px; background: white; border: 1px solid #ddd; border-radius: 20px; cursor: pointer; font-size: 0.85em; transition: all 0.2s; }
        .example-btn:hover { background: #e8f5e9; border-color: #4caf50; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🌾 AgriAdvisor</h1>
        <p>AI-Powered Agricultural Advisory System for Smallholder Farmers</p>
    </div>
    <div class="chat-container" id="chat">
        <div class="examples" id="examples">
            <h3>Try asking:</h3>
            <div class="example-btn" onclick="sendExample(this)">What should I plant this kharif season in Punjab?</div>
            <div class="example-btn" onclick="sendExample(this)">My rice leaves have brown spots and are yellowing</div>
            <div class="example-btn" onclick="sendExample(this)">Should I sell my wheat now or store it?</div>
            <div class="example-btn" onclick="sendExample(this)">I need to buy fertilizer for 2 acres</div>
            <div class="example-btn" onclick="sendExample(this)">Can I spray pesticides today given the weather?</div>
        </div>
        <div class="message bot typing" id="typing">
            <div class="avatar">🌱</div>
            <div class="bubble"><div class="dot-typing"><span></span><span></span><span></span></div></div>
        </div>
    </div>
    <div class="input-area">
        <div class="input-wrapper">
            <button class="mic-btn" onclick="toggleMic()" id="micBtn" title="Speak your question">🎤</button>
            <input type="text" id="input" placeholder="Type or speak your question..." onkeypress="if(event.key==='Enter')send()">
            <button onclick="send()" id="sendBtn">Send</button>
        </div>
    </div>
    <script>
        const chat = document.getElementById('chat');
        const input = document.getElementById('input');
        const typing = document.getElementById('typing');
        const examples = document.getElementById('examples');
        const sendBtn = document.getElementById('sendBtn');
        const micBtn = document.getElementById('micBtn');
        let recognition = null;
        let isRecording = false;
        let autoSpeak = true;

        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = true;
            recognition.lang = 'hi-IN';
            recognition.onstart = () => { console.log('Mic started'); };
            recognition.onresult = (event) => {
                let transcript = '';
                for (let i = event.resultIndex; i < event.results.length; i++) {
                    transcript += event.results[i][0].transcript;
                }
                input.value = transcript;
                if (event.results[event.results.length-1].isFinal) {
                    stopMic();
                    send();
                }
            };
            recognition.onerror = (e) => { console.error('Mic error:', e.error); alert('Mic error: ' + e.error); stopMic(); };
            recognition.onend = () => stopMic();
            micBtn.title = 'Voice input ready - click to speak';
        } else {
            micBtn.title = 'Voice not supported in this browser';
            micBtn.style.opacity = '0.5';
        }

        function toggleMic() {
            if (!recognition) {
                alert('Voice input not supported. Please use Google Chrome.');
                return;
            }
            if (isRecording) { stopMic(); } else { startMic(); }
        }

        function startMic() {
            isRecording = true;
            micBtn.classList.add('recording');
            micBtn.textContent = '⏹️';
            input.placeholder = '🎤 Listening... speak now';
            try {
                recognition.start();
            } catch(e) {
                alert('Mic error: ' + e.message);
                stopMic();
            }
        }

        function stopMic() {
            isRecording = false;
            micBtn.classList.remove('recording');
            micBtn.textContent = '🎤';
            try { recognition.stop(); } catch(e) {}
        }

        function speakText(text) {
            if (!autoSpeak) return;
            speechSynthesis.cancel();
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.lang = detectLang(text);
            utterance.rate = 0.9;
            const voices = speechSynthesis.getVoices();
            const matchVoice = voices.find(v => v.lang.startsWith(utterance.lang.split('-')[0]));
            if (matchVoice) utterance.voice = matchVoice;
            speechSynthesis.speak(utterance);
        }

        function detectLang(text) {
            if (/[\u0900-\u097F]/.test(text)) return 'hi-IN';
            if (/[\u0A00-\u0A7F]/.test(text)) return 'pa-IN';
            if (/[\u0B80-\u0BFF]/.test(text)) return 'ta-IN';
            if (/[\u0C00-\u0C7F]/.test(text)) return 'te-IN';
            if (/[\u0C80-\u0CFF]/.test(text)) return 'kn-IN';
            if (/[\u0A80-\u0AFF]/.test(text)) return 'gu-IN';
            if (/[\u0980-\u09FF]/.test(text)) return 'bn-IN';
            if (/[\u0B00-\u0B7F]/.test(text)) return 'or-IN';
            if (/[\u0D00-\u0D7F]/.test(text)) return 'ml-IN';
            return 'en-IN';
        }

        function addMessage(text, isUser) {
            if (examples) examples.style.display = 'none';
            const div = document.createElement('div');
            div.className = 'message ' + (isUser ? 'user' : 'bot');
            const avatarIcon = isUser ? '👨‍🌾' : '🌱';
            let bubbleContent = isUser ? escapeHtml(text) : renderA2UI(text);
            if (!isUser) {
                bubbleContent += '<br><button class="speak-btn" onclick="readAloud(this)">🔊 Read Aloud</button>';
            }
            div.innerHTML = '<div class="avatar">' + avatarIcon + '</div><div class="bubble" data-text="' + encodeURIComponent(text) + '">' + bubbleContent + '</div>';
            chat.insertBefore(div, typing);
            chat.scrollTop = chat.scrollHeight;
            if (!isUser && autoSpeak) speakText(text);
        }

        function readAloud(btn) {
            const bubble = btn.parentElement;
            const text = decodeURIComponent(bubble.getAttribute('data-text'));
            speakText(text);
        }

        function escapeHtml(text) {
            return text.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
        }

        function renderA2UI(text) {
            let html = escapeHtml(text);
            var lines = html.split('\\n');
            var result = '';
            for (var i = 0; i < lines.length; i++) {
                var line = lines[i];
                if (line.startsWith('## ')) {
                    result += '<div style="font-size:1.2em;font-weight:bold;margin:14px 0 8px;color:#1b5e20">' + line.substring(3) + '</div>';
                } else if (line.startsWith('### ')) {
                    result += '<div style="font-size:1.1em;font-weight:bold;margin:12px 0 6px;color:#2d7a3a">' + line.substring(4) + '</div>';
                } else if (line.startsWith('- ') || line.startsWith('* ')) {
                    result += '<div style="padding:4px 0 4px 16px;border-left:3px solid #4caf50">' + line.substring(2) + '</div>';
                } else if (line.match(/^[0-9]+\\./)) {
                    result += '<div style="padding:6px 12px;margin:4px 0;background:#f1f8e9;border-radius:8px">' + line + '</div>';
                } else {
                    result += line + '<br>';
                }
            }
            result = result.replace(/₹([0-9,]+)/g, '<span style="background:#e8f5e9;padding:2px 6px;border-radius:4px;font-weight:bold;color:#2e7d32">₹$1</span>');
            return result;
        }

        function sendExample(el) { input.value = el.textContent; send(); }

        async function send() {
            const msg = input.value.trim();
            if (!msg) return;
            input.value = '';
            addMessage(msg, true);
            typing.classList.add('show');
            sendBtn.disabled = true;

            try {
                const res = await fetch('/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({message: msg})
                });
                const data = await res.json();
                addMessage(data.response, false);
            } catch(e) {
                addMessage('Sorry, something went wrong. Please try again.', false);
            }
            typing.classList.remove('show');
            sendBtn.disabled = false;
            input.focus();
        }
    </script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML_PAGE


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    sid = request.session_id
    if sid not in sessions:
        session = await runner.session_service.create_session(
            app_name="agriadvisor", user_id=sid
        )
        sessions[sid] = session.id

    message = types.Content(
        role="user", parts=[types.Part(text=request.message)]
    )

    response_parts: list[str] = []
    max_retries = 3

    for attempt in range(max_retries):
        try:
            async for event in runner.run_async(
                user_id=sid, session_id=sessions[sid], new_message=message
            ):
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            response_parts.append(part.text)
            break
        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                await asyncio.sleep(15 * (attempt + 1))
            else:
                response_parts.append(
                    "I'm experiencing high demand right now. Please try again in a minute."
                )
                break

    full_response = "".join(response_parts) if response_parts else "I couldn't process that. Please try again."

    # Gap Fix #2: Policy Server — validate response before sending to farmer
    from security.policy_server import PolicyServer
    try:
        policy = PolicyServer()
        result = policy.validate_response(full_response)
        if not result.allowed:
            blocked_substances = [
                v.split("'")[1] for v in result.violations
                if "Banned substance" in v
            ]
            if blocked_substances:
                substance_list = ", ".join(blocked_substances)
                full_response = (
                    f"⚠️ Safety Alert: {substance_list} is a banned/restricted "
                    f"pesticide due to severe health and environmental risks.\n\n"
                    f"I cannot recommend or help purchase banned substances. "
                    f"Safe alternatives include:\n"
                    f"- Neem oil (organic, broad-spectrum)\n"
                    f"- Trichoderma (biological fungicide)\n"
                    f"- Beauveria bassiana (biological insecticide)\n"
                    f"- Pheromone traps (non-chemical)\n\n"
                    f"Please tell me which crop and pest you are dealing with, "
                    f"and I will recommend a safe, approved treatment."
                )
            else:
                full_response = (
                    "I was about to provide advice that may not be safe. "
                    "Please rephrase your question and I will help with "
                    "approved, safe farming practices."
                )
    except Exception:
        pass

    return ChatResponse(response=full_response)


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    print(f"\n🌾 AgriAdvisor Web UI starting on port {port}...")
    print(f"   Open http://localhost:{port} in your browser\n")
    uvicorn.run(app, host="0.0.0.0", port=port)
