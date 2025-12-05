import openai
from typing import List, Dict, Generator
import config

class QwenAPI:
    def __init__(self):
        self.config = config.QWEN_CONFIG
        self.initialized = False
        self.initialize()
    
    def initialize(self):
        """Initialize OpenAI client for Qwen (compatible version)"""
        try:
            # For OpenAI 0.28.1 (compatible version)
            openai.api_key = self.config['api_key']
            openai.api_base = self.config['base_url']
            
            print("✅ Qwen API client initialized")
            self.initialized = True
        except Exception as e:
            print(f"❌ Error initializing Qwen API: {e}")
            self.initialized = False
    
    def generate_response(self, messages: List[Dict], 
                         temperature: float = 0.7,
                         stream: bool = False):
        """Generate response from Qwen"""
        if not self.initialized:
            raise Exception("Qwen client not initialized")
        
        try:
            response = openai.ChatCompletion.create(
                model=self.config['model'],
                messages=messages,
                temperature=temperature,
                max_tokens=self.config['max_tokens'],
                stream=stream
            )
            return response
        except Exception as e:
            error_msg = str(e)
            # Handle common errors
            if "api_key" in error_msg.lower():
                raise Exception("Invalid or missing API key")
            elif "connection" in error_msg.lower():
                raise Exception("Connection failed. Check your network.")
            else:
                raise Exception(f"API error: {error_msg[:100]}")
    
    def format_messages(self, history: List[Dict], 
                       system_prompt: str, 
                       user_query: str,
                       context: List[str] = None) -> List[Dict]:
        """Format messages for the API"""
        messages = []
        
        # Add system prompt
        messages.append({"role": "system", "content": system_prompt})
        
        # Add context if available
        if context:
            context_text = "Context from previous conversations:\n" + "\n".join(context[:2])
            messages.append({"role": "system", "content": context_text})
        
        # Add recent history (last 2 conversations)
        for conv in history[-2:]:
            if 'user_message' in conv and 'ai_response' in conv:
                messages.append({"role": "user", "content": conv['user_message'][:300]})
                messages.append({"role": "assistant", "content": conv['ai_response'][:300]})
        
        # Add current query
        messages.append({"role": "user", "content": user_query})
        
        return messages
    
    def stream_response(self, messages: List[Dict], 
                       temperature: float = 0.7) -> Generator[str, None, None]:
        """Stream response from Qwen"""
        if not self.initialized:
            yield "⚠️ Qwen API is not configured. Please add your API key in settings."
            return
        
        try:
            response = self.generate_response(messages, temperature, stream=True)
            
            for chunk in response:
                if hasattr(chunk.choices[0].delta, 'content'):
                    content = chunk.choices[0].delta.content
                    if content:
                        yield content
        except Exception as e:
            error_msg = str(e)
            if "api_key" in error_msg.lower():
                yield "❌ Invalid API key. Please check your settings."
            elif "connection" in error_msg.lower():
                yield "❌ Connection failed. Please check your network."
            else:
                yield f"❌ Error: {error_msg[:150]}"
    
    def test_connection(self) -> bool:
        """Test API connection with a simple request"""
        if not self.initialized:
            return False
        
        try:
            # Simple test request
            test_messages = [
                {"role": "system", "content": "You are a test assistant."},
                {"role": "user", "content": "Hello, are you working?"}
            ]
            
            response = self.generate_response(test_messages, temperature=0.1, stream=False)
            return response.choices[0].message.content is not None
        except Exception as e:
            print(f"❌ Connection test failed: {e}")
            return False