import os
import streamlit as st
import requests
import json
import base64
from typing import List, Dict, Any

# Page Config
st.set_page_config(
    page_title="Intelligent PDF Chat Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Endpoint
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Inject Premium CSS (Glassmorphism, Neon gradients, custom layout, animations)
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Plus+Jakarta+Sans:wght@300;400;500;700&display=swap" rel="stylesheet">

<style>
    /* Main settings */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        background-color: #0b0c10;
        color: #e5e7eb;
    }
    
    /* Header Gradient */
    .glowing-title {
        font-family: 'Outfit', sans-serif;
        background: linear-gradient(135deg, #6c5ce7 0%, #00dec9 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 3rem;
        margin-bottom: 0.2rem;
        text-shadow: 0 0 30px rgba(108, 92, 231, 0.3);
    }
    .author-badge {
        font-size: 0.85rem;
        background: rgba(108, 92, 231, 0.15);
        color: #00dec9;
        border: 1px solid rgba(0, 222, 201, 0.3);
        padding: 4px 10px;
        border-radius: 20px;
        display: inline-block;
        margin-bottom: 2rem;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.95);
        border-right: 1px solid rgba(108, 92, 231, 0.2);
    }
    
    /* Cards and container elements (Glassmorphism) */
    .glass-card {
        background: rgba(30, 41, 59, 0.6);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
    }
    .glass-card:hover {
        border: 1px solid rgba(108, 92, 231, 0.3);
        transform: translateY(-2px);
        box-shadow: 0 12px 40px 0 rgba(108, 92, 231, 0.15);
    }
    
    /* Chat bubbles */
    .chat-bubble {
        padding: 1rem 1.25rem;
        border-radius: 18px;
        margin-bottom: 1rem;
        max-width: 85%;
        line-height: 1.6;
        font-size: 0.95rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        display: inline-block;
        animation: fadeIn 0.4s ease-out;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .chat-bubble.user {
        background: linear-gradient(135deg, #6c5ce7 0%, #4834d4 100%);
        color: white;
        float: right;
        border-bottom-right-radius: 4px;
        clear: both;
    }
    
    .chat-bubble.assistant {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(108, 92, 231, 0.15);
        color: #e2e8f0;
        float: left;
        border-bottom-left-radius: 4px;
        clear: both;
    }
    
    /* Citations */
    .citation-container {
        margin-top: 0.5rem;
        font-size: 0.8rem;
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .citation-pill {
        background: rgba(0, 222, 201, 0.1);
        color: #00dec9;
        border: 1px solid rgba(0, 222, 201, 0.3);
        padding: 3px 8px;
        border-radius: 12px;
        font-weight: 500;
        cursor: pointer;
        transition: all 0.2s;
    }
    .citation-pill:hover {
        background: rgba(0, 222, 201, 0.25);
        transform: scale(1.05);
    }
    
    /* Flashcard CSS (Flip Animation) */
    .flashcard-wrapper {
        perspective: 1000px;
        margin: 10px 0;
    }
    .flashcard {
        width: 100%;
        height: 200px;
        position: relative;
        transform-style: preserve-3d;
        transition: transform 0.6s;
        cursor: pointer;
    }
    .flashcard.flipped {
        transform: rotateY(180deg);
    }
    .flashcard-face {
        position: absolute;
        width: 100%;
        height: 100%;
        backface-visibility: hidden;
        -webkit-backface-visibility: hidden;
        border-radius: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 1.5rem;
        text-align: center;
        font-size: 1.1rem;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.25);
    }
    .flashcard-front {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.9) 100%);
        border: 1.5px solid rgba(108, 92, 231, 0.4);
        color: #fff;
    }
    .flashcard-back {
        background: linear-gradient(135deg, rgba(108, 92, 231, 0.2) 0%, rgba(0, 222, 201, 0.1) 100%);
        border: 1.5px solid rgba(0, 222, 201, 0.4);
        color: #e5e7eb;
        transform: rotateY(180deg);
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "indexed_files" not in st.session_state:
    st.session_state.indexed_files = []
if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = []
if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}
if "flashcards_data" not in st.session_state:
    st.session_state.flashcards_data = []
if "flashcard_flipped" not in st.session_state:
    st.session_state.flashcard_flipped = {}

# Refresh indexed files on startup
def refresh_indexed_files():
    try:
        response = requests.get(f"{API_URL}/documents")
        if response.status_code == 200:
            st.session_state.indexed_files = response.json().get("files", [])
    except Exception:
        pass

refresh_indexed_files()

# Main Header
st.markdown('<div class="glowing-title">Intelligent PDF Chat Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="author-badge">RAG & LLM Engine • Developed by RAGUVARAN</div>', unsafe_allow_html=True)

# Sidebar Configuration
with st.sidebar:
    st.markdown("### ⚙️ Engine Settings")
    provider = st.selectbox(
        "AI Provider",
        options=["Gemini", "OpenAI", "Ollama"],
        help="Select the AI platform to generate responses."
    )
    
    api_key = ""
    model_name = ""
    
    if provider == "Gemini":
        api_key = st.text_input("Google API Key", type="password", value=os.getenv("GOOGLE_API_KEY", ""))
        model_name = st.text_input("Gemini Model", value="gemini-1.5-flash")
    elif provider == "OpenAI":
        api_key = st.text_input("OpenAI API Key", type="password", value=os.getenv("OPENAI_API_KEY", ""))
        model_name = st.text_input("OpenAI Model", value="gpt-4o-mini")
    elif provider == "Ollama":
        api_key = "local"
        model_name = st.text_input("Local Ollama Model", value="gemma4:31b-cloud")
        ollama_embed = st.text_input("Ollama Embed Model", value="nomic-embed-text", help="Embedding model pulled in Ollama (e.g. nomic-embed-text, mxbai-embed-large)")
        os.environ["OLLAMA_EMBED_MODEL"] = ollama_embed
        st.info("Ensure Ollama is running at http://localhost:11434 with both models pulled.")
        
    st.markdown("---")
    st.markdown("### 📤 Upload PDF Documents")
    uploaded_files = st.file_uploader(
        "Upload one or more PDFs", 
        type=["pdf"], 
        accept_multiple_files=True
    )
    
    if uploaded_files:
        files_to_send = []
        for uf in uploaded_files:
            files_to_send.append(("files", (uf.name, uf.read(), "application/pdf")))
            
        if st.button("🚀 Process & Index PDFs", use_container_width=True):
            with st.spinner("Extracting text and generating vector embeddings..."):
                try:
                    payload = {"provider": provider.lower(), "api_key": api_key}
                    response = requests.post(f"{API_URL}/upload", files=files_to_send, data=payload)
                    
                    if response.status_code == 200:
                        res = response.json()
                        st.success(f"✅ Indexed: {', '.join(res['files'])}")
                        refresh_indexed_files()
                        st.rerun()
                    else:
                        st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
                except Exception as e:
                    st.error(f"Failed to connect to backend: {e}")
                    
    st.markdown("---")
    st.markdown("### 📚 Loaded Documents")
    if st.session_state.indexed_files:
        for idx, file in enumerate(st.session_state.indexed_files):
            st.markdown(f"📄 **{file}**")
            
        # Reset DB button
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🗑️ Clear Vector Database", type="secondary", use_container_width=True):
            try:
                response = requests.post(f"{API_URL}/clear")
                if response.status_code == 200:
                    st.success("Vector DB and uploaded files cleared!")
                    st.session_state.chat_history = []
                    st.session_state.indexed_files = []
                    st.session_state.quiz_data = []
                    st.session_state.flashcards_data = []
                    st.rerun()
                else:
                    st.error("Failed to clear DB.")
            except Exception as e:
                st.error(f"Connection failed: {e}")
    else:
        st.write("No files indexed. Please upload a PDF.")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "💬 Chat Assistant", 
    "📄 Document Summarization & Compare", 
    "🎯 Interactive Quiz", 
    "📇 Flashcard Cards"
])

# ----------------- Tab 1: Chat Assistant -----------------
with tab1:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("### 🤖 Multi-Document RAG Query Engine")
    st.markdown("Ask questions across all your loaded documents in natural language. The system retrieves the exact sections of matching PDFs and generates an answer with citations.")
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Text-to-Speech Helper Javascript
    st.markdown("""
        <script>
        function speakText(text) {
            const synth = window.speechSynthesis;
            const utterance = new SpeechSynthesisUtterance(text);
            synth.speak(utterance);
        }
        </script>
    """, unsafe_allow_html=True)
    
    # Voice Input Integration using Web Speech API
    st.markdown("##### 🎙️ Voice Input")
    
    voice_input_html = """
    <div style="background: rgba(30, 41, 59, 0.4); padding: 12px; border-radius: 8px; border: 1px solid rgba(108, 92, 231, 0.2); display: flex; align-items: center; justify-content: space-between;">
        <span id="voice-status" style="color: #c5c6c7; font-size: 0.9rem;">Voice listener idle. Click record to speak.</span>
        <button id="record-btn" onclick="startDictation()" style="background: linear-gradient(135deg, #6c5ce7 0%, #4834d4 100%); color: white; border: none; padding: 6px 12px; border-radius: 6px; cursor: pointer; font-weight: 600;">🎙️ Record</button>
    </div>
    
    <script>
    function startDictation() {
        if (window.hasOwnProperty('webkitSpeechRecognition')) {
            var recognition = new webkitSpeechRecognition();
            var statusDiv = document.getElementById('voice-status');
            var recordBtn = document.getElementById('record-btn');
            
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.lang = "en-US";
            
            recognition.onstart = function() {
                statusDiv.innerText = "Listening...";
                recordBtn.style.background = "#ff4757";
            };
            
            recognition.onerror = function(e) {
                statusDiv.innerText = "Error occurred: " + e.error;
                recordBtn.style.background = "linear-gradient(135deg, #6c5ce7 0%, #4834d4 100%)";
            };
            
            recognition.onend = function() {
                recordBtn.style.background = "linear-gradient(135deg, #6c5ce7 0%, #4834d4 100%)";
            };
            
            recognition.onresult = function(e) {
                var transcript = e.results[0][0].transcript;
                statusDiv.innerText = "Result: " + transcript;
                
                // Copy to clipboards or write to standard streamlit input
                navigator.clipboard.writeText(transcript).then(function() {
                    statusDiv.innerText = "Copied to clipboard: " + transcript + " (Paste into chat input)";
                });
            };
            
            recognition.start();
        } else {
            alert("Web Speech API not supported in this browser. Use Chrome/Edge/Safari.");
        }
    }
    </script>
    """
    st.components.v1.html(voice_input_html, height=75)

    # Render Chat History
    chat_container = st.container()
    
    with chat_container:
        for idx, chat in enumerate(st.session_state.chat_history):
            role = chat["role"]
            content = chat["content"]
            citations = chat.get("citations", [])
            
            if role == "user":
                st.markdown(f'<div class="chat-bubble user">{content}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="chat-bubble assistant">{content}</div>', unsafe_allow_html=True)
                
                # Check citations
                if citations:
                    st.markdown("<div class='citation-container' style='clear: both;'>Citations: </div>", unsafe_allow_html=True)
                    cols = st.columns(len(citations) if len(citations) < 5 else 5)
                    for c_idx, cit in enumerate(citations):
                        col = cols[c_idx % len(cols)]
                        with col:
                            # Render citation button to view details
                            with st.popover(f"📄 {cit['source']} (Page {cit['page']})"):
                                st.write(f"**Source Context Block:**")
                                st.info(cit['snippet'])
                                
                # Voice output button using speechSynthesis in client browser
                clean_content = content.replace("'", "\\'").replace("\n", " ")
                st.components.v1.html(f"""
                <button onclick="window.parent.speakText('{clean_content}')" style="background: rgba(255, 255, 255, 0.05); color: #00dec9; border: 1px solid rgba(0,222,201,0.2); padding: 4px 8px; border-radius: 6px; cursor: pointer; font-size: 0.75rem; margin-top: 5px; clear: both; display: block;">🔊 Read Answer</button>
                """, height=35)
                st.markdown("<br>", unsafe_allow_html=True)

    # Chat Input
    st.markdown("<div style='clear: both; margin-top: 20px;'></div>", unsafe_allow_html=True)
    with st.form("chat_form", clear_on_submit=True):
        user_query = st.text_input("Ask a question about the document(s):", placeholder="e.g. What are the main findings in Section 3?")
        submit_chat = st.form_submit_button("Send Query 📤")
        
    if submit_chat and user_query:
        # Append User message
        st.session_state.chat_history.append({"role": "user", "content": user_query})
        
        # Call API
        with st.spinner("Analyzing context & generating response..."):
            try:
                # Strip citations (UI-only) — backend only needs role + content
                clean_history = [
                    {"role": msg["role"], "content": msg["content"]}
                    for msg in st.session_state.chat_history[:-1]
                ]
                payload = {
                    "query": user_query,
                    "provider": provider.lower(),
                    "api_key": api_key,
                    "model_name": model_name,
                    "chat_history": clean_history
                }
                
                response = requests.post(f"{API_URL}/chat", json=payload)
                if response.status_code == 200:
                    res = response.json()
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": res["answer"],
                        "citations": res["citations"]
                    })
                    st.rerun()
                else:
                    st.error(f"RAG Error: {response.json().get('detail', 'Failed to generate response')}")
            except Exception as e:
                st.error(f"Connection to backend failed: {e}")
                
    # Export Chat History
    if st.session_state.chat_history:
        st.markdown("<br><hr>", unsafe_allow_html=True)
        chat_markdown = ""
        for msg in st.session_state.chat_history:
            chat_markdown += f"### {msg['role'].capitalize()}\n{msg['content']}\n\n"
            
        st.download_button(
            "💾 Export Chat History (Markdown)",
            data=chat_markdown,
            file_name="chat_history.md",
            mime="text/markdown"
        )

# ----------------- Tab 2: Summarization & Compare -----------------
with tab2:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("### 📄 Document Analysis & Comparison")
    st.markdown("Quickly generate structured document summaries or run custom comparisons across all your PDFs side-by-side.")
    st.markdown("</div>", unsafe_allow_html=True)
    
    col_sum1, col_sum2 = st.columns(2)
    
    with col_sum1:
        st.markdown("#### 📝 Overall Document Summarization")
        if st.button("Generate Executive Summary", use_container_width=True):
            if not st.session_state.indexed_files:
                st.warning("Please upload and index documents first!")
            else:
                with st.spinner("Synthesizing summaries..."):
                    try:
                        payload = {"provider": provider.lower(), "api_key": api_key, "model_name": model_name}
                        response = requests.post(f"{API_URL}/summarize", json=payload)
                        if response.status_code == 200:
                            st.markdown("---")
                            st.markdown(response.json()["summary"])
                        else:
                            st.error("Summarization failed.")
                    except Exception as e:
                        st.error(f"API Error: {e}")
                        
    with col_sum2:
        st.markdown("#### ⚖️ Compare Documents Side-by-Side")
        compare_query = st.text_input("What would you like to compare?", placeholder="e.g. Compare methodology or key metrics across papers")
        if st.button("Compare Information", use_container_width=True):
            if not st.session_state.indexed_files:
                st.warning("Please upload and index documents first!")
            elif not compare_query:
                st.warning("Please enter a query to compare.")
            else:
                with st.spinner("Retrieving facts & comparing..."):
                    try:
                        payload = {"query": compare_query, "provider": provider.lower(), "api_key": api_key, "model_name": model_name}
                        response = requests.post(f"{API_URL}/compare", json=payload)
                        if response.status_code == 200:
                            st.markdown("---")
                            st.markdown(response.json()["comparison"])
                        else:
                            st.error("Comparison failed.")
                    except Exception as e:
                        st.error(f"API Error: {e}")

# ----------------- Tab 3: Interactive Quiz -----------------
with tab3:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("### 🎯 Educational Quiz Generator")
    st.markdown("Generate multiple-choice questions dynamically from your uploaded documents to test your understanding.")
    st.markdown("</div>", unsafe_allow_html=True)
    
    if st.button("📝 Generate New Quiz from PDFs", use_container_width=True):
        if not st.session_state.indexed_files:
            st.warning("Please upload and index documents first!")
        else:
            with st.spinner("Generating quiz questions..."):
                try:
                    payload = {"provider": provider.lower(), "api_key": api_key, "model_name": model_name}
                    response = requests.post(f"{API_URL}/quiz", json=payload)
                    if response.status_code == 200:
                        raw_quiz = response.json()["quiz"]
                        # Clean JSON code wrapper if LLM outputs markdown code blocks
                        if "```json" in raw_quiz:
                            raw_quiz = raw_quiz.split("```json")[1].split("```")[0].strip()
                        elif "```" in raw_quiz:
                            raw_quiz = raw_quiz.split("```")[1].split("```")[0].strip()
                        
                        st.session_state.quiz_data = json.loads(raw_quiz)
                        st.session_state.quiz_answers = {}
                        st.success("Quiz Generated!")
                    else:
                        st.error("Failed to generate quiz.")
                except Exception as e:
                    st.error(f"API Error parsing quiz: {e}")
                    
    # Render Quiz
    if st.session_state.quiz_data:
        st.markdown("<hr>", unsafe_allow_html=True)
        correct_count = 0
        total_questions = len(st.session_state.quiz_data)
        
        for q_idx, q in enumerate(st.session_state.quiz_data):
            st.markdown(f"#### Q{q_idx+1}: {q['question']}")
            
            # Use unique key for radios
            answer_idx = st.radio(
                "Options:",
                options=q["options"],
                key=f"quiz_q_{q_idx}",
                index=None
            )
            
            st.session_state.quiz_answers[q_idx] = answer_idx
            
            # If user selected an answer, display result
            if answer_idx is not None:
                selected_num = q["options"].index(answer_idx)
                correct_num = int(q["answer"])
                
                if selected_num == correct_num:
                    st.success("✅ Correct!")
                    correct_count += 1
                else:
                    st.error(f"❌ Incorrect. The correct answer is: {q['options'][correct_num]}")
                    
                st.info(f"💡 **Explanation:** {q['explanation']}")
            st.markdown("---")
            
        if any(v is not None for v in st.session_state.quiz_answers.values()):
            answered_all = len([v for v in st.session_state.quiz_answers.values() if v is not None])
            st.metric("🏆 Your Score", f"{correct_count} / {answered_all}")

# ----------------- Tab 4: Flashcards -----------------
with tab4:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("### 📇 Smart Flashcard Cards")
    st.markdown("Extract key terminology and concepts from your PDFs and study them with interactive flip-cards.")
    st.markdown("</div>", unsafe_allow_html=True)
    
    if st.button("📇 Generate Study Flashcards", use_container_width=True):
        if not st.session_state.indexed_files:
            st.warning("Please upload and index documents first!")
        else:
            with st.spinner("Generating flashcards..."):
                try:
                    payload = {"provider": provider.lower(), "api_key": api_key, "model_name": model_name}
                    response = requests.post(f"{API_URL}/flashcards", json=payload)
                    if response.status_code == 200:
                        raw_fc = response.json()["flashcards"]
                        # Clean JSON
                        if "```json" in raw_fc:
                            raw_fc = raw_fc.split("```json")[1].split("```")[0].strip()
                        elif "```" in raw_fc:
                            raw_fc = raw_fc.split("```")[1].split("```")[0].strip()
                            
                        st.session_state.flashcards_data = json.loads(raw_fc)
                        st.session_state.flashcard_flipped = {i: False for i in range(len(st.session_state.flashcards_data))}
                        st.success("Flashcards Generated!")
                    else:
                        st.error("Failed to generate flashcards.")
                except Exception as e:
                    st.error(f"API Error parsing flashcards: {e}")
                    
    # Render Flashcards
    if st.session_state.flashcards_data:
        st.markdown("<hr>", unsafe_allow_html=True)
        
        # Grid of flashcards
        cols = st.columns(3)
        for idx, fc in enumerate(st.session_state.flashcards_data):
            col = cols[idx % 3]
            
            with col:
                # Track flip state using buttons in combination with container
                is_flipped = st.session_state.flashcard_flipped.get(idx, False)
                
                # Visual CSS Flip implementation
                flip_class = "flipped" if is_flipped else ""
                
                card_html = f"""
                <div class="flashcard-wrapper">
                    <div class="flashcard {flip_class}">
                        <div class="flashcard-face flashcard-front">
                            <div>
                                <strong style="color:#00dec9;">FRONT (Question/Term)</strong><br><br>
                                {fc['front']}
                            </div>
                        </div>
                        <div class="flashcard-face flashcard-back">
                            <div>
                                <strong style="color:#6c5ce7;">BACK (Answer/Definition)</strong><br><br>
                                {fc['back']}
                            </div>
                        </div>
                    </div>
                </div>
                """
                st.markdown(card_html, unsafe_allow_html=True)
                
                # Button to trigger flip
                btn_label = "👁️ Reveal Answer" if not is_flipped else "🔄 Reset Front"
                if st.button(btn_label, key=f"flip_btn_{idx}", use_container_width=True):
                    st.session_state.flashcard_flipped[idx] = not is_flipped
                    st.rerun()
