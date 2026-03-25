"""
Multi-provider LLM client supporting Ollama (local), OpenAI, and Anthropic.
Handles prompt formatting, streaming, retry logic, and smart model routing.
"""

import json
import time
from typing import Optional
from logs.logger import get_logger
from config.settings import settings

logger = get_logger("LLMClient")


class LLMClient:
    """Unified LLM interface supporting multiple providers."""
    
    def __init__(self, provider: Optional[str] = None, model: Optional[str] = None):
        self.provider = provider or settings.llm.PROVIDER
        self.model = model
        self._set_model()
        logger.info(f"LLM Client initialized: provider={self.provider}, model={self.model}")
    
    def _set_model(self):
        """Set model based on provider if not explicitly provided."""
        if self.model:
            return
        if self.provider == "ollama":
            self.model = settings.llm.OLLAMA_MODEL
        elif self.provider == "openai":
            self.model = settings.llm.OPENAI_MODEL
        elif self.provider == "anthropic":
            self.model = settings.llm.ANTHROPIC_MODEL
    
    def generate(
        self,
        prompt: str,
        system_prompt: str = "",
        temperature: float = 0.7,
        max_retries: int = 3,
    ) -> str:
        """Generate a response from the LLM."""
        for attempt in range(max_retries):
            try:
                if self.provider == "ollama":
                    return self._generate_ollama(prompt, system_prompt, temperature)
                elif self.provider == "openai":
                    return self._generate_openai(prompt, system_prompt, temperature)
                elif self.provider == "anthropic":
                    return self._generate_anthropic(prompt, system_prompt, temperature)
                else:
                    raise ValueError(f"Unknown LLM provider: {self.provider}")
            except Exception as e:
                logger.warning(f"LLM attempt {attempt + 1}/{max_retries} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                else:
                    logger.error(f"All {max_retries} LLM attempts failed")
                    raise
    
    def _generate_ollama(self, prompt: str, system_prompt: str, temperature: float) -> str:
        """Generate using local Ollama instance."""
        import ollama
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = ollama.chat(
            model=self.model,
            messages=messages,
            options={"temperature": temperature}
        )
        
        return response["message"]["content"]
    
    def _generate_openai(self, prompt: str, system_prompt: str, temperature: float) -> str:
        """Generate using OpenAI API."""
        from openai import OpenAI
        
        client = OpenAI(api_key=settings.llm.OPENAI_API_KEY)
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
        )
        
        return response.choices[0].message.content
    
    def _generate_anthropic(self, prompt: str, system_prompt: str, temperature: float) -> str:
        """Generate using Anthropic API."""
        import httpx
        
        headers = {
            "x-api-key": settings.llm.ANTHROPIC_API_KEY,
            "content-type": "application/json",
            "anthropic-version": "2023-06-01",
        }
        
        body = {
            "model": self.model,
            "max_tokens": 4096,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system_prompt:
            body["system"] = system_prompt
        
        response = httpx.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=body,
            timeout=120,
        )
        response.raise_for_status()
        data = response.json()
        
        return data["content"][0]["text"]
    
    def generate_json(
        self,
        prompt: str,
        system_prompt: str = "",
        temperature: float = 0.5,
    ) -> dict:
        """Generate and parse a JSON response from the LLM."""
        json_system = (
            (system_prompt + "\n\n" if system_prompt else "")
            + "IMPORTANT: Respond ONLY with valid JSON. No markdown, no explanation, just the JSON object."
        )
        
        raw = self.generate(prompt, json_system, temperature)
        
        # Clean common LLM JSON issues
        cleaned = raw.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()
        
        # Handle deepseek-r1 <think>...</think> tags
        if "<think>" in cleaned:
            think_end = cleaned.rfind("</think>")
            if think_end != -1:
                cleaned = cleaned[think_end + 8:].strip()
        
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM JSON response: {e}\nRaw: {raw[:500]}")
            return {"error": "Failed to parse response", "raw": raw[:500]}
