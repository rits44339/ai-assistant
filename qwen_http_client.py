import requests
import json
from typing import List, Dict, Generator
import config

class QwenHTTPClient:
    def __init__(self):
        self.config = config.QWEN_CONFIG
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config['api_key']}"
        }
        self.base_url = self.config['base_url']
        self.model = self.config['model']
    
    def stream_response(self, messages: List[Dict], temperature: float = 0.7) -> Generator[str, None, None]:
        """Stream response using HTTP requests"""
        if not self.config['api_key'] or self.config['api_key'] == 'your_qwen_api_key_here':
            yield "⚠️ Please configure your Qwen API key in settings."
            return
        
        try:
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": self.config['max_tokens'],
                "stream": True
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                stream=True,
                timeout=30
            )
            
            if response.status_code != 200:
                error_msg = f"API Error {response.status_code}: {response.text[:200]}"
                yield f"❌ {error_msg}"
                return
            
            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith("data: "):
                        data = line[6:]  # Remove "data: " prefix
                        if data.strip() == "[DONE]":
                            break
                        
                        try:
                            data_json = json.loads(data)
                            if 'choices' in data_json and len(data_json['choices']) > 0:
                                delta = data_json['choices'][0].get('delta', {})
                                if 'content' in delta:
                                    yield delta['content']
                        except json.JSONDecodeError:
                            continue
            
        except requests.exceptions.ConnectionError:
            yield "❌ Connection failed. Please check your network."
        except requests.exceptions.Timeout:
            yield "❌ Request timed out. Please try again."
        except Exception as e:
            yield f"❌ Error: {str(e)[:150]}"
    
    def test_connection(self) -> bool:
        """Test API connection"""
        try:
            test_payload = {
                "model": self.model,
                "messages": [{"role": "user", "content": "test"}],
                "max_tokens": 5
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=test_payload,
                timeout=10
            )
            
            return response.status_code == 200
        except:
            return False