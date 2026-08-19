import os
import httpx
from typing import Optional
from app.config import settings
from app.core.logging import logger
from app.core.exceptions import LLMProviderException


class LLMProvider:
    """Configurable LLM provider supporting Google Gemini, OpenAI, and Mock mode."""

    def __init__(self, provider: str = None, model_name: str = None, api_key: str = None):
        self.provider = (provider or settings.LLM_PROVIDER).lower()
        self.model_name = model_name or settings.LLM_MODEL_NAME
        self.api_key = api_key or settings.LLM_API_KEY
        self.temperature = getattr(settings, "LLM_TEMPERATURE", 0.1)
        self.max_tokens = getattr(settings, "LLM_MAX_TOKENS", 1024)

    def generate_answer(self, prompt: str, system_prompt: str = None) -> str:
        """Generate answer from configured LLM provider."""
        if not prompt or not prompt.strip():
            return "This question is irrelevant to the uploaded documents. I could not find sufficient information in the uploaded files to answer this question."

        if self.provider == "gemini":
            return self._call_gemini_api(prompt, system_prompt)
        elif self.provider == "openai":
            return self._call_openai_api(prompt, system_prompt)
        else:
            return self._call_mock_llm(prompt, system_prompt)

    def _call_mock_llm(self, prompt: str, system_prompt: str = None) -> str:
        """Mock LLM response generator for local testing and deterministic evaluation."""
        logger.info("LLMProvider in Mock mode: Synthesizing grounded answer from prompt context.")
        
        # Extract context block from prompt
        context_str = ""
        if "Context Documents:" in prompt:
            context_str = prompt.split("Context Documents:")[1].split("Question:")[0]
        elif "Context:" in prompt:
            context_str = prompt.split("Context:")[1].split("Question:")[0]

        if not context_str.strip() or "No relevant context" in context_str:
            return "This question is irrelevant to the uploaded documents. I could not find sufficient information in the uploaded files to answer this question."

        # Extract non-metadata lines
        lines = [line.strip() for line in context_str.split("\n") if line.strip() and not line.startswith("[Source")]
        relevant_text = " ".join(lines)

        if len(relevant_text.strip()) < 10:
            return "This question is irrelevant to the uploaded documents. I could not find sufficient information in the uploaded files to answer this question."

        return f"Based on the provided documents: {relevant_text.strip()}"

    def _call_gemini_api(self, prompt: str, system_prompt: str = None) -> str:
        """Call Google Gemini REST API using httpx."""
        if not self.api_key:
            logger.warning("Gemini API key is not configured. Falling back to Mock LLM provider.")
            return self._call_mock_llm(prompt, system_prompt)

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={self.api_key}"
        
        contents = []
        if system_prompt:
            contents.append({"role": "user", "parts": [{"text": system_prompt}]})
            contents.append({"role": "model", "parts": [{"text": "Understood. I will strictly follow these instructions."}]})
        
        contents.append({"role": "user", "parts": [{"text": prompt}]})

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": self.temperature,
                "maxOutputTokens": self.max_tokens
            }
        }

        try:
            with httpx.Client(timeout=30.0) as client:
                res = client.post(url, json=payload)
                if res.status_code != 200:
                    logger.error(f"Gemini API HTTP Error {res.status_code}: {res.text}")
                    raise LLMProviderException(f"Gemini API call failed with status code {res.status_code}")
                
                data = res.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return text.strip()
        except Exception as e:
            logger.error(f"Gemini API execution error: {e}")
            return self._call_mock_llm(prompt, system_prompt)

    def _call_openai_api(self, prompt: str, system_prompt: str = None) -> str:
        """Call OpenAI REST API using httpx."""
        if not self.api_key:
            logger.warning("OpenAI API key is not configured. Falling back to Mock LLM provider.")
            return self._call_mock_llm(prompt, system_prompt)

        url = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model_name or "gpt-3.5-turbo",
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }

        try:
            with httpx.Client(timeout=30.0) as client:
                res = client.post(url, json=payload, headers=headers)
                if res.status_code != 200:
                    logger.error(f"OpenAI API HTTP Error {res.status_code}: {res.text}")
                    raise LLMProviderException(f"OpenAI API call failed with status code {res.status_code}")
                
                data = res.json()
                text = data["choices"][0]["message"]["content"]
                return text.strip()
        except Exception as e:
            logger.error(f"OpenAI API execution error: {e}")
            return self._call_mock_llm(prompt, system_prompt)
