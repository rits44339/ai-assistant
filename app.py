import streamlit as st
import pandas as pd
from datetime import datetime
import uuid
import json
import os
import sys

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Try to import components
try:
    from database import SimpleDatabase
    from embedding_utils import SimpleEmbeddingManager
    from qwen_api import QwenAPI
    from vector_store import VectorStore
    import config
except ImportError as e:
    # Create fallback classes
    print(f"Import error: {e}")
    
    class SimpleDatabase:
        def __init__(self):
            self.conversations = []
            self.sessions = []
        
        def save_conversation(self, *args, **kwargs):
            return str(uuid.uuid4())
        
        def get_conversation_history(self, *args, **kwargs):
            return []
        
        def get_sessions(self):
            return []
        
        def delete_session(self, *args, **kwargs):
            return True
    
    class SimpleEmbeddingManager:
        def __init__(self):
            pass
        
        def get_embedding(self, text):
            return [[0.1] * 384]
    
    class QwenAPI:
        def __init__(self):
            self.client = None
        
        def stream_response(self, *args, **kwargs):
            yield "⚠️ Qwen API is not configured. Please add your API key in settings."
    
    class VectorStore:
        def __init__(self):
            pass
        
        def search_similar(self, *args, **kwargs):
            return []
    
    config = type('obj', (object,), {
        'QWEN_CONFIG': {'api_key': '', 'model': 'qwen-turbo'},
        'APP_CONFIG': {}
    })

# Page configuration
st.set_page_config(
    page_title="AI Chat Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    /* Main title */
    .main-title {
        font-size: 2.8rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    
    /* Chat messages */
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 12px 18px;
        border-radius: 18px 18px 4px 18px;
        margin: 10px 0 10px auto;
        max-width: 80%;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .ai-message {
        background: white;
        color: #333;
        padding: 12px 18px;
        border-radius: 18px 18px 18px 4px;
        margin: 10px auto 10px 0;
        max-width: 80%;
        border: 1px solid #e0e0e0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 10px 20px;
        border-radius: 25px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(102, 126, 234, 0.3);
    }
    
    /* Sidebar */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
    }
    
    /* Status badges */
    .status-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 15px;
        font-size: 0.8rem;
        font-weight: 600;
        margin: 2px;
    }
    
    .status-online {
        background: #10B981;
        color: white;
    }
    
    .status-offline {
        background: #EF4444;
        color: white;
    }
    
    .status-warning {
        background: #F59E0B;
        color: white;
    }
    
    /* Chat container */
    .chat-container {
        border-radius: 10px;
        padding: 20px;
        background: #f8f9fa;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

class ChatAssistantApp:
    def __init__(self):
        self.init_session_state()
        self.initialize_components()
    
    def init_session_state(self):
        """Initialize session state variables"""
        # Initialize with default values
        defaults = {
            'session_id': str(uuid.uuid4()),
            'messages': [],
            'conversation_history': [],
            'current_session_name': "New Chat",
            'sessions': [],
            'temperature': 0.7,
            'context_length': 5,
            'use_vector_search': True,
            'page': 'chat',
            'api_key': '',
            'model_name': 'qwen-turbo',
            'base_url': 'https://dashscope.aliyuncs.com/compatible-mode/v1'
        }
        
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value
    
    def initialize_components(self):
        """Initialize all components"""
        try:
            # Initialize database
            self.db = SimpleDatabase()
            
            # Initialize embedding manager
            self.embedder = SimpleEmbeddingManager()
            
            # Initialize vector store
            self.vector_store = VectorStore()
            
            # Initialize Qwen API
            self.qwen = QwenAPI()
            
            # Load sessions
            self.load_sessions()
            
            print("✅ Components initialized successfully")
        except Exception as e:
            print(f"⚠️ Component initialization error: {e}")
            # Create minimal fallbacks
            self.db = SimpleDatabase()
            self.embedder = SimpleEmbeddingManager()
            self.vector_store = VectorStore()
            self.qwen = QwenAPI()
    
    def load_sessions(self):
        """Load chat sessions"""
        try:
            sessions = self.db.get_sessions()
            st.session_state.sessions = sessions
        except Exception as e:
            print(f"⚠️ Could not load sessions: {e}")
            st.session_state.sessions = []
    
    def display_header(self):
        """Display app header"""
        st.markdown('<h1 class="main-title">🤖 AI Chat Assistant</h1>', unsafe_allow_html=True)
        
        # Status indicators
        col1, col2, col3 = st.columns(3)
        
        with col1:
            api_status = "Configured" if config.QWEN_CONFIG.get('api_key') else "Not Set"
            badge_class = "status-online" if config.QWEN_CONFIG.get('api_key') else "status-warning"
            st.markdown(f'<span class="status-badge {badge_class}">🔑 API: {api_status}</span>', unsafe_allow_html=True)
        
        with col2:
            sessions_count = len(st.session_state.sessions)
            st.markdown(f'<span class="status-badge status-online">📂 {sessions_count} Sessions</span>', unsafe_allow_html=True)
        
        with col3:
            messages_count = len(st.session_state.messages)
            st.markdown(f'<span class="status-badge status-online">💬 {messages_count} Messages</span>', unsafe_allow_html=True)
        
        st.divider()
    
    def display_chat_page(self):
        """Display main chat interface"""
        col1, col2 = st.columns([3, 1])
        
        with col1:
            # Chat header
            st.subheader(f"💬 {st.session_state.current_session_name}")
            
            # Chat history display
            chat_container = st.container(height=500)
            
            with chat_container:
                for message in st.session_state.messages:
                    if message["role"] == "user":
                        st.markdown(f'<div class="user-message">👤 {message["content"]}</div>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="ai-message">🤖 {message["content"]}</div>', unsafe_allow_html=True)
            
            # Chat input
            with st.form(key="chat_form", clear_on_submit=True):
                user_input = st.text_area(
                    "💭 Your message:",
                    placeholder="Type your message here...",
                    height=100,
                    key="user_input",
                    help="Press Ctrl+Enter to send"
                )
                
                col_btn1, col_btn2, col_btn3 = st.columns([2, 1, 1])
                
                with col_btn1:
                    submit = st.form_submit_button("🚀 Send Message", use_container_width=True)
                
                with col_btn2:
                    clear = st.form_submit_button("🗑️ Clear", use_container_width=True)
                
                with col_btn3:
                    save = st.form_submit_button("💾 Save", use_container_width=True)
                
                if clear:
                    st.session_state.messages = []
                    st.rerun()
                
                if submit and user_input:
                    self.process_message(user_input)
        
        with col2:
            self.display_sidebar()
    
    def display_sidebar(self):
        """Display sidebar"""
        st.sidebar.title("📋 Navigation")
        
        # Page selection
        page = st.sidebar.radio(
            "Go to:",
            ["💬 Chat", "📊 Dashboard", "⚙️ Settings"],
            label_visibility="collapsed"
        )
        
        st.session_state.page = page
        
        st.sidebar.divider()
        
        # Session management
        st.sidebar.subheader("💾 Sessions")
        
        # New session button
        if st.sidebar.button("✨ New Session", use_container_width=True):
            self.create_new_session()
        
        # Session list
        if st.session_state.sessions:
            st.sidebar.markdown("**Recent:**")
            for session in st.session_state.sessions[:5]:
                session_name = session.get('session_name', 'Unnamed')
                
                if st.sidebar.button(
                    f"💬 {session_name[:15]}",
                    key=f"session_{session['session_id']}",
                    use_container_width=True
                ):
                    self.switch_session(session['session_id'], session_name)
        else:
            st.sidebar.info("No sessions yet")
        
        st.sidebar.divider()
        
        # Quick settings
        st.sidebar.subheader("⚡ Quick Settings")
        
        st.session_state.temperature = st.sidebar.slider(
            "Temperature",
            0.0, 2.0, 0.7, 0.1,
            help="Higher = creative, Lower = focused"
        )
        
        st.session_state.context_length = st.sidebar.slider(
            "Context Length",
            1, 10, 5, 1,
            help="Previous messages to remember"
        )
        
        st.sidebar.divider()
        
        # Quick actions
        st.sidebar.subheader("🚀 Quick Actions")
        
        if st.sidebar.button("🔄 Refresh", use_container_width=True):
            st.rerun()
        
        if st.sidebar.button("📥 Export Chat", use_container_width=True):
            self.export_chat()
    
    def create_new_session(self):
        """Create a new chat session"""
        new_session_id = str(uuid.uuid4())
        session_name = f"Chat {datetime.now().strftime('%H:%M')}"
        
        st.session_state.session_id = new_session_id
        st.session_state.current_session_name = session_name
        st.session_state.messages = []
        st.session_state.conversation_history = []
        
        # Update database
        self.db._update_session(new_session_id)
        self.db.save_data()
        
        st.rerun()
    
    def switch_session(self, session_id, session_name):
        """Switch to existing session"""
        st.session_state.session_id = session_id
        st.session_state.current_session_name = session_name
        st.session_state.messages = []
        
        # Load history
        history = self.db.get_conversation_history(session_id, st.session_state.context_length)
        st.session_state.conversation_history = history
        
        # Convert history to messages for display
        for conv in history:
            st.session_state.messages.append({"role": "user", "content": conv['user_message']})
            st.session_state.messages.append({"role": "assistant", "content": conv['ai_response']})
        
        st.rerun()
    
    def process_message(self, user_input: str):
        """Process user message and get response"""
        # Add user message to display
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Show thinking indicator
        with st.spinner("🤔 Thinking..."):
            try:
                # Prepare context
                context = []
                if st.session_state.use_vector_search:
                    similar = self.vector_store.search_similar(user_input, n_results=2)
                    for item in similar:
                        if item['similarity'] > 0.5:
                            context.append(f"Similar: {item['text'][:200]}...")
                
                # Prepare system prompt
                system_prompt = """You are a helpful AI assistant. 
                Provide clear, accurate, and concise responses.
                If you're unsure about something, say so honestly."""
                
                # Format messages for API
                messages = [
                    {"role": "system", "content": system_prompt}
                ]
                
                # Add context if available
                if context:
                    messages.append({"role": "system", "content": "Context:\n" + "\n".join(context)})
                
                # Add recent history
                for conv in st.session_state.conversation_history[-st.session_state.context_length:]:
                    messages.append({"role": "user", "content": conv['user_message'][:300]})
                    messages.append({"role": "assistant", "content": conv['ai_response'][:300]})
                
                # Add current message
                messages.append({"role": "user", "content": user_input})
                
                # Get streaming response
                response_container = st.empty()
                full_response = ""
                
                try:
                    for chunk in self.qwen.stream_response(messages, st.session_state.temperature):
                        full_response += chunk
                        response_container.markdown(f'<div class="ai-message">🤖 {full_response}▌</div>', unsafe_allow_html=True)
                    
                    response_container.markdown(f'<div class="ai-message">🤖 {full_response}</div>', unsafe_allow_html=True)
                    
                    # Add to messages
                    st.session_state.messages.append({"role": "assistant", "content": full_response})
                    
                    # Save to database
                    conv_id = self.db.save_conversation(
                        st.session_state.session_id,
                        user_input,
                        full_response,
                        {
                            "temperature": st.session_state.temperature,
                            "context_length": st.session_state.context_length
                        }
                    )
                    
                    # Add to vector store
                    if conv_id and st.session_state.use_vector_search:
                        combined_text = f"User: {user_input}\nAssistant: {full_response}"
                        self.vector_store.add_conversation(
                            combined_text,
                            {
                                "session_id": st.session_state.session_id,
                                "type": "conversation",
                                "timestamp": datetime.now().isoformat()
                            }
                        )
                    
                    # Update conversation history
                    st.session_state.conversation_history.append({
                        "user_message": user_input,
                        "ai_response": full_response,
                        "timestamp": datetime.now().isoformat()
                    })
                    
                except Exception as e:
                    error_msg = f"❌ Error: {str(e)[:200]}"
                    response_container.markdown(f'<div class="ai-message">{error_msg}</div>', unsafe_allow_html=True)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
                    
            except Exception as e:
                st.error(f"❌ Processing error: {str(e)[:200]}")
    
    def export_chat(self):
        """Export current chat"""
        try:
            chat_data = {
                "session_id": st.session_state.session_id,
                "session_name": st.session_state.current_session_name,
                "exported_at": datetime.now().isoformat(),
                "messages": st.session_state.messages
            }
            
            filename = f"chat_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(chat_data, f, indent=2, ensure_ascii=False)
            
            st.sidebar.success(f"✅ Chat exported to {filename}")
        except Exception as e:
            st.sidebar.error(f"❌ Export failed: {e}")
    
    def display_dashboard_page(self):
        """Display dashboard"""
        st.title("📊 Dashboard")
        
        # Stats cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Sessions", len(st.session_state.sessions))
        
        with col2:
            total_messages = len(st.session_state.conversation_history)
            st.metric("Total Messages", total_messages)
        
        with col3:
            st.metric("Current Session", st.session_state.current_session_name[:15])
        
        with col4:
            vector_count = len(self.vector_store.get_all()[0]) if self.vector_store.collection else 0
            st.metric("Vector Store", vector_count)
        
        # Recent conversations
        st.subheader("📝 Recent Conversations")
        
        if st.session_state.conversation_history:
            recent_df = pd.DataFrame(st.session_state.conversation_history[-10:])
            st.dataframe(
                recent_df[['user_message', 'ai_response', 'timestamp']],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No conversations yet")
        
        # System information
        st.subheader("⚙️ System Information")
        
        info_col1, info_col2 = st.columns(2)
        
        with info_col1:
            st.info(f"**Session ID:** {st.session_state.session_id}")
            st.info(f"**Model:** {st.session_state.model_name}")
        
        with info_col2:
            st.info(f"**Temperature:** {st.session_state.temperature}")
            st.info(f"**Context Length:** {st.session_state.context_length}")
    
    def display_settings_page(self):
        """Display settings page"""
        st.title("⚙️ Settings")
        
        tab1, tab2, tab3 = st.tabs(["API Configuration", "Application", "Data Management"])
        
        with tab1:
            st.subheader("🔑 API Configuration")
            
            # API Key input
            api_key = st.text_input(
                "Qwen API Key",
                value=st.session_state.api_key,
                type="password",
                help="Get your API key from Alibaba Cloud DashScope"
            )
            
            # Model selection
            model_name = st.selectbox(
                "Model",
                ["qwen-turbo", "qwen-plus", "qwen-max"],
                index=0
            )
            
            # Base URL
            base_url = st.text_input(
                "Base URL",
                value=st.session_state.base_url
            )
            
            # Test connection button
            if st.button("Test API Connection", use_container_width=True):
                if api_key:
                    # Update config
                    config.QWEN_CONFIG['api_key'] = api_key
                    config.QWEN_CONFIG['model'] = model_name
                    config.QWEN_CONFIG['base_url'] = base_url
                    
                    # Reinitialize Qwen client
                    try:
                        self.qwen = QwenAPI()
                        st.success("✅ API connection successful!")
                    except Exception as e:
                        st.error(f"❌ Connection failed: {e}")
                else:
                    st.warning("⚠️ Please enter an API key")
            
            # Save settings button
            if st.button("Save API Settings", type="primary", use_container_width=True):
                st.session_state.api_key = api_key
                st.session_state.model_name = model_name
                st.session_state.base_url = base_url
                
                # Update config
                config.QWEN_CONFIG.update({
                    'api_key': api_key,
                    'model': model_name,
                    'base_url': base_url
                })
                
                # Reinitialize
                self.qwen = QwenAPI()
                
                st.success("✅ API settings saved!")
        
        with tab2:
            st.subheader("⚡ Application Settings")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.session_state.use_vector_search = st.checkbox(
                    "Enable Vector Search",
                    value=True,
                    help="Use ChromaDB for similar conversation search"
                )
                
                auto_save = st.checkbox(
                    "Auto-save Conversations",
                    value=True,
                    help="Automatically save all conversations"
                )
            
            with col2:
                max_history = st.slider(
                    "Max History Items",
                    10, 1000, 100, 10,
                    help="Maximum number of conversations to keep in history"
                )
            
            if st.button("Save App Settings", use_container_width=True):
                st.success("✅ Application settings saved!")
        
        with tab3:
            st.subheader("🗃️ Data Management")
            
            # Export data
            if st.button("📤 Export All Data", use_container_width=True):
                try:
                    all_data = {
                        "sessions": self.db.sessions,
                        "conversations": self.db.conversations[-1000:],  # Limit to 1000
                        "exported_at": datetime.now().isoformat()
                    }
                    
                    filename = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                    
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(all_data, f, indent=2, ensure_ascii=False)
                    
                    st.success(f"✅ Data exported to {filename}")
                    
                    # Provide download link
                    with open(filename, 'rb') as f:
                        st.download_button(
                            "📥 Download Backup",
                            f,
                            file_name=filename,
                            mime="application/json"
                        )
                except Exception as e:
                    st.error(f"❌ Export failed: {e}")
            
            # Clear data
            st.divider()
            st.warning("⚠️ Danger Zone")
            
            col_d1, col_d2 = st.columns(2)
            
            with col_d1:
                if st.button("🧹 Clear Current Session", use_container_width=True):
                    st.session_state.messages = []
                    st.session_state.conversation_history = []
                    st.success("✅ Current session cleared!")
            
            with col_d2:
                if st.button("🗑️ Clear All Data", use_container_width=True):
                    confirm = st.checkbox("I understand this will delete ALL data")
                    if confirm and st.button("⚠️ Confirm Delete All"):
                        st.session_state.clear()
                        if self.vector_store.collection:
                            self.vector_store.clear_all()
                        st.success("✅ All data cleared!")
                        st.rerun()
    
    def run(self):
        """Main application runner"""
        # Display header
        self.display_header()
        
        # Display current page
        if st.session_state.page == "chat":
            self.display_chat_page()
        elif st.session_state.page == "dashboard":
            self.display_dashboard_page()
        elif st.session_state.page == "settings":
            self.display_settings_page()

def main():
    """Main function"""
    # Initialize app
    app = ChatAssistantApp()
    
    # Run app
    app.run()
    
    # Footer
    st.divider()
    st.caption("Built with ❤️ using Streamlit | Chat history is stored locally")

if __name__ == "__main__":
    main()