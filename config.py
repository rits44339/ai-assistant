import os
from dotenv import load_dotenv

load_dotenv()

# Qwen API Configuration
QWEN_CONFIG = {
    'api_key': os.getenv('QWEN_API_KEY', ''),
    'base_url': os.getenv('QWEN_API_BASE', 'https://dashscope.aliyuncs.com/compatible-mode/v1'),
    'model': os.getenv('QWEN_MODEL', 'qwen-turbo'),
    'max_tokens': int(os.getenv('MAX_TOKENS', '2000'))
}

# App Configuration
APP_CONFIG = {
    'chat_history_limit': 50,
    'similarity_threshold': 0.7,
    'max_context_length': 4000,
    'persist_directory': './chroma_db'
}