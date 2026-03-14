"""
LLM客户端
统一的LLM接口，支持OpenAI和Claude
"""
import asyncio
from venv import logger
import aiohttp
import json
import json
from typing import List, Dict, Optional, Literal
from enum import Enum


class LLMProvider(Enum):
    """LLM提供商"""
    OPENAI = "openai"
    CLAUDE = "claude"


class LLMMessage:
    """LLM消息"""
    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "role": self.role,
            "content": self.content
        }


class LLMClient:
    """LLM客户端"""

    def __init__(
        self,
        provider: str = "openai",
        api_key: str = None,
        api_base: str = None,
        model: str = None,
        timeout: int = 30,
        max_retries: int = 3
    ):
        self.provider = LLMProvider(provider.lower())
        self.api_key = api_key
        self.api_base = api_base
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self):
        """异步上下文管理器入口"""
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器退出"""
        await self.close()

    async def close(self) -> None:
        """关闭客户端"""
        if self.session:
            await self.session.close()
            self.session = None

    async def chat(
        self,
        messages: List,
        temperature: float = 0.7,
        max_tokens: int = 500,
        **kwargs
    ) -> str:
        """发送聊天请求"""
        print(f"[LLM Client] Starting chat request to {self.provider.value}")
        # 确保session存在
        if not self.session:
            self.session = aiohttp.ClientSession()
            print("[LLM Client] Created new session")

        # 构建请求
        request_data = self._build_request(messages, temperature, max_tokens, **kwargs)
        url = self._get_api_url()
        headers = self._get_headers()
        print(f"[LLM Client] API URL: {url}")
        print(f"[LLM Client] Request data: {json.dumps(request_data, ensure_ascii=False, indent=2)[:500]}...")

        # 带重试的请求
        for attempt in range(self.max_retries):
            print(f"[LLM Client] Attempt {attempt + 1}/{self.max_retries}")
            try:
                async with self.session.post(
                    url,
                    json=request_data,
                    headers=headers,
                    timeout=self.timeout
                ) as response:
                    print(f"[LLM Client] Response: {response}")
                    if response.status == 200:
                        data = await response.json()
                        print("[LLM Client] Response received successfully")
                        return self._parse_response(data)
                    else:
                        error_text = await response.text()
                        print(f"[LLM Client] API request failed: {response} - {error_text}")
                        raise Exception(f"API request failed: {response.status} - {error_text}")

            except asyncio.TimeoutError:
                print(f"[LLM Client] Timeout error on attempt {attempt + 1}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(1)
                    continue
                raise Exception(f"LLM request timed out after {self.timeout} seconds")
            except Exception as e:
                print(f"[LLM Client] Error on attempt {attempt + 1}: {str(e)}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(2 ** attempt)  # 指数退避
                    continue
                raise

    def _build_request(
        self,
        messages: List[LLMMessage],
        temperature: float,
        max_tokens: int,
        **kwargs
    ) -> Dict:
        """构建请求数据"""
        # 转换消息格式
        formatted_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        if self.provider == LLMProvider.OPENAI:
            return {
                "model": self.model or "gpt-4",
                "messages": formatted_messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                **kwargs
            }
        elif self.provider == LLMProvider.CLAUDE:
            return {
                "model": self.model or "claude-3-5-sonnet-20241022",
                "max_tokens": max_tokens,
                "messages": formatted_messages,
                "temperature": temperature,
                **kwargs
            }
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    def _get_api_url(self) -> str:
        """获取API URL"""
        if self.provider == LLMProvider.OPENAI:
            print(f"Using OpenAI API Base: {self.api_base}")
            base = self.api_base or "https://api.openai.com"
            return f"{base}/v4/chat/completions"
        elif self.provider == LLMProvider.CLAUDE:
            base = self.api_base or "https://api.anthropic.com"
            return f"{base}/v1/messages"
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        headers = {
            "Content-Type": "application/json"
        }

        if self.provider == LLMProvider.OPENAI:
            print(f"OpenAI API Base: {self.api_key}")  
            headers["Authorization"] = f"Bearer {self.api_key}"
        elif self.provider == LLMProvider.CLAUDE:
            headers["x-api-key"] = self.api_key
            headers["anthropic-version"] = "2023-06-01"
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

        return headers

    def _parse_response(self, data: Dict) -> str:
        """解析响应"""
        if self.provider == LLMProvider.OPENAI:
            if "choices" in data and len(data["choices"]) > 0:
                return data["choices"][0]["message"]["content"]
        elif self.provider == LLMProvider.CLAUDE:
            if "content" in data and len(data["content"]) > 0:
                return data["content"][0]["text"]

        raise ValueError(f"Unexpected response format from {self.provider}")

    async def chat_stream(
        self,
        messages: List,
        temperature: float = 0.7,
        max_tokens: int = 500,
        **kwargs
    ):
        """流式聊天（未实现）"""
        raise NotImplementedError("Streaming not implemented yet")


# 简化的LLMMessage（使用字典）
def create_llm_message(role: str, content: str) -> Dict:
    """创建LLM消息"""
    return {
        "role": role,
        "content": content
    }