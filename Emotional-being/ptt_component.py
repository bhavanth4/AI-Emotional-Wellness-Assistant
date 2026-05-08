import streamlit.components.v1 as components
import os
import base64

# HTML/JS for a Press-and-Hold microphone button
_PTT_HTML = """
<!DOCTYPE html>
<html>
<head>
  <style>
    body {
      margin: 0;
      padding: 0;
      display: flex;
      justify-content: center;
      align-items: center;
      font-family: 'Nunito', sans-serif;
    }
    #ptt-btn {
      background: linear-gradient(135deg, #f97316, #d4a017);
      color: white;
      border: none;
      border-radius: 999px;
      padding: 12px 24px;
      font-size: 15px;
      font-weight: 600;
      cursor: pointer;
      box-shadow: 0 4px 6px rgba(0,0,0,0.3);
      transition: all 0.2s;
      display: flex;
      align-items: center;
      gap: 8px;
      user-select: none;
      -webkit-user-select: none;
    }
    #ptt-btn:active {
      transform: scale(0.95);
      background: #ef4444;
      box-shadow: 0 2px 4px rgba(0,0,0,0.3);
    }
    .recording {
      background: #ef4444 !important;
      animation: pulse 1.5s infinite;
    }
    @keyframes pulse {
      0% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.7); }
      70% { box-shadow: 0 0 0 10px rgba(239, 68, 68, 0); }
      100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
    }
  </style>
</head>
<body>
  <button id="ptt-btn">🎤 Tap to Speak</button>

  <script>
    function sendMessageToStreamlitClient(type, data) {
      const outData = Object.assign({
        isStreamlitMessage: true,
        type: type,
      }, data);
      window.parent.postMessage(outData, "*");
    }

    function init() {
      sendMessageToStreamlitClient("streamlit:componentReady", {apiVersion: 1});
      sendMessageToStreamlitClient("streamlit:setFrameHeight", {height: 60});
    }

    window.addEventListener("load", init);

    const btn = document.getElementById('ptt-btn');
    let mediaRecorder;
    let audioChunks = [];
    let isRecording = false;
    let audioContext;
    let analyser;
    let silenceTimer;

    async function startRecording() {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];
        
        // Setup Silence Detection (Voice Activity Detection)
        audioContext = new (window.AudioContext || window.webkitAudioContext)();
        analyser = audioContext.createAnalyser();
        analyser.minDecibels = -60;
        analyser.smoothingTimeConstant = 0.8;
        const microphone = audioContext.createMediaStreamSource(stream);
        microphone.connect(analyser);
        
        const dataArray = new Uint8Array(analyser.frequencyBinCount);
        
        function detectSilence() {
           analyser.getByteFrequencyData(dataArray);
           let sum = 0;
           for(let i=0; i<dataArray.length; i++) {
               sum += dataArray[i];
           }
           let average = sum / dataArray.length;
           
           if (average < 15) { // Silence threshold
               if (!silenceTimer) {
                   silenceTimer = setTimeout(() => {
                       if(mediaRecorder.state !== "inactive") {
                           stopRecording();
                       }
                   }, 2500); // 2.5 seconds of silence stops recording
               }
           } else {
               if (silenceTimer) {
                   clearTimeout(silenceTimer);
                   silenceTimer = null;
               }
           }
           
           if(mediaRecorder.state !== "inactive") {
               requestAnimationFrame(detectSilence);
           }
        }

        mediaRecorder.addEventListener("dataavailable", event => {
          audioChunks.push(event.data);
        });

        mediaRecorder.addEventListener("stop", () => {
          if (silenceTimer) { clearTimeout(silenceTimer); silenceTimer = null; }
          const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
          const reader = new FileReader();
          reader.readAsDataURL(audioBlob);
          reader.onloadend = () => {
            const base64String = reader.result;
            sendMessageToStreamlitClient("streamlit:setComponentValue", {value: {audio: base64String, ts: Date.now()}});
          }
          if (audioContext && audioContext.state !== "closed") audioContext.close();
        });

        mediaRecorder.start();
        btn.classList.add("recording");
        btn.innerText = "🎙️ Listening... (Auto-stops)";
        isRecording = true;
        
        detectSilence(); // Start monitoring audio levels
        
      } catch (err) {
        console.error("Mic error:", err);
        btn.innerText = "⚠️ Mic Error";
      }
    }

    function stopRecording() {
      if (mediaRecorder && mediaRecorder.state !== "inactive") {
        mediaRecorder.stop();
        btn.classList.remove("recording");
        btn.innerText = "🎤 Tap to Speak";
        mediaRecorder.stream.getTracks().forEach(track => track.stop());
      }
      isRecording = false;
    }

    btn.addEventListener('click', (e) => {
      e.preventDefault();
      if (!isRecording) {
        startRecording();
      } else {
        stopRecording();
      }
    });

  </script>
</body>
</html>
"""

import os

frontend_dir = os.path.join(os.path.dirname(__file__), "ptt_frontend")
os.makedirs(frontend_dir, exist_ok=True)
index_path = os.path.join(frontend_dir, "index.html")
with open(index_path, "w", encoding="utf-8") as f:
    f.write(_PTT_HTML)

_ptt_component = components.declare_component("push_to_talk", path=frontend_dir)

def push_to_talk(key=None):
    """
    Renders a push-to-talk button. 
    Returns the base64 audio data when released, or None.
    """
    import streamlit as st
    val = _ptt_component(key=key, default=None)
    if val and isinstance(val, dict) and "audio" in val and "ts" in val:
        last_ts_key = f"{key}_last_ts"
        if st.session_state.get(last_ts_key) == val["ts"]:
            return None
        st.session_state[last_ts_key] = val["ts"]
        b64_audio = val["audio"]
        if b64_audio.startswith("data:audio"):
            return base64.b64decode(b64_audio.split(",")[1])
    return None
