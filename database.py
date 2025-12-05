import json
from datetime import datetime
from typing import List, Dict
import uuid
import os

class SimpleDatabase:
    def __init__(self):
        self.data_file = "chat_data.json"
        self.sessions_file = "sessions.json"
        self.load_data()
    
    def load_data(self):
        """Load data from JSON files"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.conversations = json.load(f)
            else:
                self.conversations = []
            
            if os.path.exists(self.sessions_file):
                with open(self.sessions_file, 'r', encoding='utf-8') as f:
                    self.sessions = json.load(f)
            else:
                self.sessions = []
            
            print("✅ Data loaded successfully")
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            self.conversations = []
            self.sessions = []
    
    def save_data(self):
        """Save data to JSON files"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.conversations, f, indent=2, ensure_ascii=False)
            
            with open(self.sessions_file, 'w', encoding='utf-8') as f:
                json.dump(self.sessions, f, indent=2, ensure_ascii=False)
            
            print("✅ Data saved successfully")
        except Exception as e:
            print(f"❌ Error saving data: {e}")
    
    def save_conversation(self, session_id: str, user_message: str, 
                         ai_response: str, metadata: Dict = None):
        """Save conversation"""
        try:
            conversation = {
                'id': str(uuid.uuid4()),
                'session_id': session_id,
                'user_message': user_message,
                'ai_response': ai_response,
                'timestamp': datetime.now().isoformat(),
                'metadata': metadata or {}
            }
            
            self.conversations.append(conversation)
            
            # Keep only last 1000 conversations to prevent file bloat
            if len(self.conversations) > 1000:
                self.conversations = self.conversations[-1000:]
            
            # Update session
            self._update_session(session_id)
            
            # Save data
            self.save_data()
            
            return conversation['id']
        except Exception as e:
            print(f"❌ Error saving conversation: {e}")
            return None
    
    def _update_session(self, session_id: str):
        """Create or update session"""
        session = next((s for s in self.sessions if s['session_id'] == session_id), None)
        
        if session:
            session['last_activity'] = datetime.now().isoformat()
        else:
            self.sessions.append({
                'session_id': session_id,
                'session_name': f"Chat {datetime.now().strftime('%H:%M')}",
                'created_at': datetime.now().isoformat(),
                'last_activity': datetime.now().isoformat()
            })
    
    def get_conversation_history(self, session_id: str, limit: int = 10):
        """Get conversation history for session"""
        try:
            session_conversations = [
                conv for conv in self.conversations 
                if conv['session_id'] == session_id
            ]
            
            # Sort by timestamp (newest first) and limit
            session_conversations.sort(key=lambda x: x['timestamp'], reverse=True)
            return session_conversations[:limit]
        except Exception as e:
            print(f"❌ Error getting history: {e}")
            return []
    
    def get_sessions(self):
        """Get all sessions"""
        try:
            # Sort by last activity (newest first)
            return sorted(
                self.sessions, 
                key=lambda x: x.get('last_activity', ''), 
                reverse=True
            )
        except Exception as e:
            print(f"❌ Error getting sessions: {e}")
            return []
    
    def delete_session(self, session_id: str):
        """Delete a session and its conversations"""
        try:
            # Remove session
            self.sessions = [s for s in self.sessions if s['session_id'] != session_id]
            
            # Remove conversations
            self.conversations = [c for c in self.conversations if c['session_id'] != session_id]
            
            self.save_data()
            return True
        except Exception as e:
            print(f"❌ Error deleting session: {e}")
            return False