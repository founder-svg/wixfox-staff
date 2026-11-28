"""
WixFox Multi-Model LLM Router
Rotates between 100% free-tier providers:
1. Google AI Studio (Gemini 1.5 Flash - 1M Context Free)
2. Groq (Llama 3.3 70B / Qwen - Ultra-Fast Free Tier)
3. GitHub Models / OpenRouter (Free coding tier)
4. OpenAI (Optional fallback)
"""
import os
from typing import Optional
from dotenv import load_dotenv
from langchain_core.language_models.chat_models import BaseChatModel

load_dotenv()

class LLMRouter:
    def __init__(self):
        self.gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        self.groq_key = os.getenv("GROQ_API_KEY")
        self.github_token = os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")
        self.openai_key = os.getenv("OPENAI_API_KEY")

    def get_llm(self, role: str = "general", temperature: float = 0.2) -> BaseChatModel:
        """
        Returns the most suitable LLM based on task role and available API keys.
        Roles:
        - 'fast': Groq (Llama 3.3 70B) for instant classification, scoring & tagging
        - 'long_context': Gemini Flash for long documents, SOWs, and daily digests
        - 'code': GitHub Models or Groq for code generation
        - 'general': Gemini Flash or Groq
        """
        # 1. Try Groq for fast tasks if key is present
        if role in ["fast", "scoring"] and self.groq_key:
            try:
                from langchain_groq import ChatGroq
                return ChatGroq(
                    model="llama-3.3-70b-versatile",
                    temperature=temperature,
                    groq_api_key=self.groq_key
                )
            except Exception:
                pass

        # 2. Try Google Gemini Flash (Primary Free Engine - 1M context)
        if self.gemini_key:
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                return ChatGoogleGenerativeAI(
                    model="gemini-1.5-flash",
                    temperature=temperature,
                    google_api_key=self.gemini_key
                )
            except Exception:
                pass

        # 3. Try Groq as general fallback
        if self.groq_key:
            try:
                from langchain_groq import ChatGroq
                return ChatGroq(
                    model="llama-3.3-70b-versatile",
                    temperature=temperature,
                    groq_api_key=self.groq_key
                )
            except Exception:
                pass

        # 4. Try GitHub Models (uses standard OpenAI-compatible client endpoint)
        if self.github_token and role == "code":
            try:
                from langchain_openai import ChatOpenAI
                return ChatOpenAI(
                    base_url="https://models.inference.ai.azure.com",
                    api_key=self.github_token,
                    model="gpt-4o-mini",
                    temperature=temperature
                )
            except Exception:
                pass

        # 5. Try OpenAI if configured
        if self.openai_key:
            try:
                from langchain_openai import ChatOpenAI
                return ChatOpenAI(
                    model="gpt-4o-mini",
                    temperature=temperature,
                    api_key=self.openai_key
                )
            except Exception:
                pass

        # 6. Fallback Mock LLM for local sandboxes or runs without keys
        from langchain_core.language_models.fake_chat_models import FakeListChatModel
        return FakeListChatModel(responses=[
            "WixFox Autonomous Employee generated high-quality output aligned with agency objectives."
        ])

llm_router = LLMRouter()
