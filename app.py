import streamlit as st
from M5_Search import GraphSearcher


st.set_page_config(
    page_title="Cowen GraphRAG ChatSpace",
    page_icon="🟠",
    layout="wide",
    initial_sidebar_state="expanded" # 
)

# 
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [{"title": "New Investigation", "messages": [], "tags": []}]
if "current_idx" not in st.session_state:
    st.session_state.current_idx = 0


@st.cache_resource
def get_searcher():
    
    return GraphSearcher(api_key="")

searcher = get_searcher()


st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;800&display=swap');
    
    /* 1.  */
    .stApp { background-color: #FFFFFF !important; }
    
    /* 2. */

    [data-testid="stHeader"] {
        background-color: rgba(0,0,0,0) !important;
        background-image: none !important;
        border: none !important;
        box-shadow: none !important;
    }
    
    
    [data-testid="stHeader"] button,
    [data-testid="stHeader"] > div:first-child {
        visibility: visible !important;
        color: #FF4500 !important;
        display: block !important;
    }
    

    [data-testid="stToolbar"] {
        visibility: hidden !important;
        display: none !important;
    }
    

    section[data-testid="stSidebar"] { 
        background-color: #FBFBFB !important; 
        border-right: 1.5px solid #FF4500 !important;
    }

 
    .stChatMessage {
        background-color: #FFFFFF !important;
        border: 2px solid #FF4500 !important;
        border-radius: 12px !important;
        padding: 18px !important;
        margin-bottom: 20px !important;
        max-width: 850px !important;
        margin-left: auto !important;
        margin-right: auto !important;
        box-shadow: 0 4px 15px rgba(255, 69, 0, 0.05) !important;
        color: #1A1A1A !important;
    }


    .workspace-title { 
        color: #FF4500; 
        font-family: 'Poppins', sans-serif; 
        font-weight: 800; 
        text-align: center; 
        font-size: 1.8rem; 
        padding: 20px 0;
        letter-spacing: -1px;
    }
    
    .stChatInput {
        max-width: 850px !important;
        margin: 0 auto !important;
    }


    .tag-container {
        display: flex;
        flex-wrap: wrap;
        gap: 4px;
        margin-top: -8px;
        margin-bottom: 10px;
        padding: 0 5px;
    }
    .tag-chip {
        background-color: #FFF0EB;
        color: #FF4500;
        font-size: 10px;
        padding: 1px 8px;
        border-radius: 10px;
        border: 1px solid #FFCCBC;
        font-weight: 600;
        font-family: 'Poppins';
    }
</style>
""", unsafe_allow_html=True)


with st.sidebar:
    st.markdown("### 📚 History is all we need to know")
    
   
    search_q = st.text_input("🔍 Search Title or Tag", placeholder="Filter by keyword...")
    
    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.chat_history.append({"title": f"Chat {len(st.session_state.chat_history)+1}", "messages": [], "tags": []})
        st.session_state.current_idx = len(st.session_state.chat_history) - 1
        st.rerun()
    
    st.divider()
    
    
    for i, chat in enumerate(st.session_state.chat_history):
     
        title_match = search_q.lower() in chat["title"].lower()
        tag_match = any(search_q.lower() in t.lower() for t in chat.get("tags", []))
        
        if title_match or tag_match:
            is_active = (i == st.session_state.current_idx)
            if st.button(
                f"📄 {chat['title'][:20]}", 
                key=f"hist_{i}", 
                use_container_width=True, 
                type="primary" if is_active else "secondary"
            ):
                st.session_state.current_idx = i
                st.rerun()
            
            
            if chat.get("tags"):
                tag_html = "".join([f'<span class="tag-chip">{t}</span>' for t in chat["tags"]])
                st.markdown(f'<div class="tag-container">{tag_html}</div>', unsafe_allow_html=True)

    st.divider()

    
    st.markdown("#### 🏷️ Tag Manager")
    col_t1, col_t2 = st.columns([2, 1])
    with col_t1:
        new_tag = st.text_input("Add Tag", key="tag_input", label_visibility="collapsed", placeholder="Tag name")
    with col_t2:
        if st.button("Add", use_container_width=True):
            
            if new_tag and new_tag not in st.session_state.chat_history[st.session_state.current_idx]["tags"]:
                st.session_state.chat_history[st.session_state.current_idx]["tags"].append(new_tag)


    st.markdown("<br><br>", unsafe_allow_html=True)
    st.divider()
    st.caption("Cowen GraphRAG v1.1 | 2026")


st.markdown('<div class="workspace-title">Cowen GraphRAG ChatSpace</div>', unsafe_allow_html=True)


curr_idx = st.session_state.current_idx

if curr_idx >= len(st.session_state.chat_history):
    curr_idx = 0
    st.session_state.current_idx = 0

curr_chat = st.session_state.chat_history[curr_idx]


for msg in curr_chat["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "evidence" in msg and msg["evidence"]:
            with st.expander("🔍 Trace Evidence"):
                for e in msg["evidence"]:
                    st.code(e, language="sql")


if prompt := st.chat_input("Analyze entities, risks, or connections..."):

    if not curr_chat["messages"]:
        curr_chat["title"] = prompt[:20]
    

    curr_chat["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)


    with st.chat_message("assistant"):
        with st.spinner("DeepSeek 正在穿梭知识图谱..."):
            try:
                
                entity = "Chen" if "Chen" in prompt else "Sunrise Tech"
                evidence = searcher.search_graph(entity)
                response = searcher.ask(prompt)
                
                
                st.markdown(response)
                if evidence:
                    with st.expander("🔍 Trace Evidence"):
                        for e in evidence:
                            st.code(e, language="sql")
                
              
                curr_chat["messages"].append({
                    "role": "assistant", 
                    "content": response,
                    "evidence": evidence
                })
                
            except Exception as e:
                st.error(f"Graph Search Error: {str(e)}")
    
    
    st.rerun()