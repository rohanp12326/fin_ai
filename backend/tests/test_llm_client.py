import os
import pytest
from unittest.mock import patch, MagicMock
from agent.llm_client import get_llm_client, GLMLLMClient

def test_get_llm_client_glm():

    with patch.dict(os.environ, {"ZHIPUAI_API_KEY": "test_key"}, clear=True):
        client = get_llm_client()
        assert isinstance(client, GLMLLMClient)
        assert client.api_key == "test_key"
        assert client.model_name == "glm-4"

    with patch.dict(os.environ, {"GLM_API_KEY": "test_key_glm", "GLM_MODEL": "glm-4-flash"}, clear=True):
        client = get_llm_client()
        assert isinstance(client, GLMLLMClient)
        assert client.api_key == "test_key_glm"
        assert client.model_name == "glm-4-flash"

def test_glm_convert_messages():
    with patch.dict(os.environ, {"ZHIPUAI_API_KEY": "test_key"}, clear=True):
        client = GLMLLMClient()
        system = "system instruction"
        messages = [
            {"role": "user", "content": "hello"},
            {"role": "assistant", "content": "hi"},
            {"role": "tool", "tool_name": "list_dir", "content": "['file1.txt']"}
        ]
        converted = client._convert_messages(system, messages)
        assert converted[0] == {"role": "system", "content": "system instruction"}
        assert converted[1] == {"role": "user", "content": "hello"}
        assert converted[2] == {"role": "assistant", "content": "hi"}
        assert converted[3] == {"role": "user", "content": "Observation from tool 'list_dir': ['file1.txt']"}

@pytest.mark.anyio
async def test_glm_chat_success():
    with patch.dict(os.environ, {"ZHIPUAI_API_KEY": "test_key"}, clear=True):
        client = GLMLLMClient()
        
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [
                {
                    "message": {
                        "content": "I am thinking",
                        "tool_calls": [
                            {
                                "function": {
                                    "name": "list_dir",
                                    "arguments": '{"path": "."}'
                                }
                            }
                        ]
                    }
                }
            ]
        }
        
        with patch("requests.post", return_value=mock_response) as mock_post:
            result = await client.chat(
                system="sys",
                messages=[{"role": "user", "content": "hi"}],
                tools=[{"name": "list_dir", "description": "list dir", "parameters": {}}]
            )
            assert result["tool_call"]["name"] == "list_dir"
            assert result["tool_call"]["args"] == {"path": "."}
            assert result["tool_call"]["thought"] == "I am thinking"
            
            # Verify request
            mock_post.assert_called_once()
            args, kwargs = mock_post.call_args
            assert kwargs["headers"]["Authorization"] == "Bearer test_key"
            payload = kwargs["json"]
            assert payload["model"] == "glm-4"
            assert payload["messages"][0]["role"] == "system"
            assert len(payload["tools"]) == 1
            assert payload["tools"][0]["function"]["name"] == "list_dir"
