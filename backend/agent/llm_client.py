"""
GLM LLM Client — wraps Zhipu AI GLM 4.7 API with function-calling support.
Provides a unified async `chat()` interface for the AgentController.
"""
import json
import logging
import os
from typing import Optional, Any

import requests


class GLMLLMClient:
    """
    Async LLM client backed by Zhipu AI GLM API (GLM 4.7).
    """

    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        self.api_key = api_key or os.getenv("ZHIPUAI_API_KEY") or os.getenv("GLM_API_KEY", "")
        if not self.api_key:
            raise ValueError(
                "ZHIPUAI_API_KEY or GLM_API_KEY not set. Add it to backend/.env as ZHIPUAI_API_KEY=your_key"
            )
        self.model_name = model_name or os.getenv("GLM_MODEL", "glm-4")

    async def chat(
        self,
        system: str,
        messages: list[dict],
        tools: list[dict],
    ) -> Optional[dict]:
        import asyncio
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._chat_sync, system, messages, tools)

    def _chat_sync(self, system: str, messages: list[dict], tools: list[dict]) -> Optional[dict]:
        try:
            # Convert tools to GLM format
            glm_tools = []
            if tools:
                for t in tools:
                    glm_tools.append({
                        "type": "function",
                        "function": {
                            "name": t["name"],
                            "description": t["description"],
                            "parameters": t["parameters"]
                        }
                    })

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": self.model_name,
                "messages": self._convert_messages(system, messages),
            }
            if glm_tools:
                payload["tools"] = glm_tools
                payload["tool_choice"] = "auto"

            url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            
            if response.status_code != 200:
                logger.error(f"GLM API HTTP error {response.status_code}: {response.text}")
                return {"text": f"[LLM HTTP ERROR {response.status_code}: {response.text}]"}

            return self._parse_response(response.json())

        except Exception as e:
            logger.error("GLM API error: %s", e, exc_info=True)
            return {"text": f"[LLM ERROR: {e}]"}

    def _convert_messages(self, system: str, messages: list[dict]) -> list[dict]:
        converted = [{"role": "system", "content": system}]
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            if role == "tool":
                converted.append({
                    "role": "user",
                    "content": f"Observation from tool '{msg.get('tool_name')}': {content}"
                })
            elif role == "assistant":
                if "tool_call" in msg:
                    tc = msg["tool_call"]
                    converted.append({
                        "role": "assistant",
                        "content": f"[Calling {tc['name']}] {msg.get('content', '') or tc.get('thought', '')}"
                    })
                else:
                    converted.append({
                        "role": "assistant",
                        "content": content
                    })
            else:
                converted.append({
                    "role": role,
                    "content": content
                })
        return converted

    def _parse_response(self, response_dict: dict) -> dict:
        try:
            choices = response_dict.get("choices", [])
            if not choices:
                return {"text": f"Error: empty choices in response. Raw: {response_dict}"}

            message = choices[0].get("message", {})
            content = message.get("content") or ""
            tool_calls = message.get("tool_calls", [])

            if tool_calls:
                tc = tool_calls[0]
                fn = tc.get("function", {})
                name = fn.get("name", "")
                args_str = fn.get("arguments", "{}")
                try:
                    args = json.loads(args_str) if isinstance(args_str, str) else args_str
                except Exception:
                    args = {}

                thought = content if content else f"Calling {name}"
                return {
                    "tool_call": {
                        "name": name,
                        "args": args,
                        "thought": thought[:300],
                    },
                    "text": thought,
                }

            return {"text": content}
        except Exception as e:
            logger.error("Response parse error: %s", e)
            return {"text": f"Error parsing response: {e}. Raw: {response_dict}"}


def get_llm_client() -> Any:
    """
    Factory function to get the GLM LLM client.
    """
    return GLMLLMClient()

