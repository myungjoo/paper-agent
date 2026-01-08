import google.generativeai as genai
from openai import OpenAI
from ..config import get_settings
import logging

logger = logging.getLogger(__name__)

settings = get_settings()

def get_llm_response(prompt: str, model: str = None) -> str:
    """
    Generates a response from the configured LLM provider.
    """
    provider = settings.LLM_PROVIDER.lower()
    
    if provider == "gemini":
        return _call_gemini(prompt, model)
    elif provider == "openai":
        return _call_openai(prompt, model)
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")

def _call_gemini(prompt: str, model: str = None) -> str:
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        logger.warning("Gemini API Key is not set.")
        return "Error: Gemini API Key missing."
        
    if not model:
        model = "gemini-1.5-flash"
        
    genai.configure(api_key=api_key)
    model_instance = genai.GenerativeModel(model)
    
    try:
        response = model_instance.generate_content(prompt)
        return response.text
    except Exception as e:
        logger.error(f"Gemini API Error: {e}")
        return f"Error calling Gemini: {e}"

def _call_openai(prompt: str, model: str = None) -> str:
    api_key = settings.OPENAI_API_KEY
    if not api_key:
        logger.warning("OpenAI API Key is not set.")
        return "Error: OpenAI API Key missing."

    if not model:
        model = "gpt-4o-mini"
        
    client = OpenAI(api_key=api_key)
    
    try:
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=model,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"OpenAI API Error: {e}")
        return f"Error calling OpenAI: {e}"
