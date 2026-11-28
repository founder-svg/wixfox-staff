import os
from dotenv import load_dotenv
from langchain_core.language_models.chat_models import BaseChatModel

load_dotenv()

def get_free_llm(role: str = "fast", temperature: float = 0.3):
    """
    Routes between free-tier LLM providers:
    - 'fast': Groq Llama-3.3-70B (great for lead scoring & extraction)
    - 'writer': Google Gemini Flash (1M context, great for long copy & daily reports)
    Includes automatic fallback if one free-tier quota hits rate limits.
    """
    gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    groq_key = os.getenv("GROQ_API_KEY")

    # If keys are present, configure with fallbacks
    if gemini_key and groq_key:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            from langchain_groq import ChatGroq

            gemini = ChatGoogleGenerativeAI(
                model=os.getenv("GEMINI_MODEL", "gemini-1.5-flash"),
                google_api_key=gemini_key,
                temperature=temperature,
            )
            groq = ChatGroq(
                model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                api_key=groq_key,
                temperature=temperature,
            )

            if role in ["fast", "scoring"]:
                return groq.with_fallbacks([gemini])
            return gemini.with_fallbacks([groq])
        except Exception:
            pass

    # Single-key configurations
    if gemini_key:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(
                model=os.getenv("GEMINI_MODEL", "gemini-1.5-flash"),
                google_api_key=gemini_key,
                temperature=temperature,
            )
        except Exception:
            pass

    if groq_key:
        try:
            from langchain_groq import ChatGroq
            return ChatGroq(
                model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                api_key=groq_key,
                temperature=temperature,
            )
        except Exception:
            pass

    # Optional OpenAI or GitHub Models fallback
    openai_key = os.getenv("OPENAI_API_KEY") or os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")
    if openai_key:
        try:
            from langchain_openai import ChatOpenAI
            base_url = "https://models.inference.ai.azure.com" if (not os.getenv("OPENAI_API_KEY") and (os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN"))) else None
            return ChatOpenAI(
                model="gpt-4o-mini",
                temperature=temperature,
                api_key=openai_key,
                base_url=base_url
            )
        except Exception:
            pass

    # Fallback Mock LLM for local sandboxes or runs without keys
    from langchain_core.language_models.fake_chat_models import FakeListChatModel
    return FakeListChatModel(responses=[
        "WixFox Autonomous Employee generated high-quality output aligned with agency objectives."
    ])

class LLMRouter:
    def get_llm(self, role: str = "general", temperature: float = 0.2) -> BaseChatModel:
        return get_free_llm(role=role, temperature=temperature)

llm_router = LLMRouter()
