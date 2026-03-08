"""LLM服务模块 (LangGraph兼容版本)"""

from langchain_openai import ChatOpenAI
from langchain_core.language_models import BaseChatModel
from ..config import get_settings

# 全局LLM实例
_llm_instance = None


def get_llm() -> BaseChatModel:
    """
    获取LLM实例(单例模式) - LangGraph兼容版本
    
    Returns:
        LangChain兼容的LLM实例
    """
    global _llm_instance
    
    if _llm_instance is None:
        settings = get_settings()
        
        # 优先使用阿里云DashScope配置
        if settings.llm_base_url and "dashscope" in settings.llm_base_url:
            # 使用阿里云DashScope兼容模式
            _llm_instance = ChatOpenAI(
                model=settings.llm_model or settings.openai_model,
                api_key=settings.llm_api_key or settings.openai_api_key or "dashscope",
                base_url=settings.llm_base_url or settings.openai_base_url,
                temperature=0.7
            )
            print(f"✅ LangGraph兼容LLM服务初始化成功")
            print(f"   提供商: 阿里云DashScope")
            print(f"   模型: {settings.llm_model or settings.openai_model}")
        else:
            # 使用标准OpenAI API
            _llm_instance = ChatOpenAI(
                model=settings.openai_model,
                api_key=settings.openai_api_key,
                base_url=settings.openai_base_url,
                temperature=0.7
            )
            print(f"✅ LangGraph兼容LLM服务初始化成功")
            print(f"   提供商: OpenAI")
            print(f"   模型: {settings.openai_model}")
    
    return _llm_instance


def reset_llm():
    """重置LLM实例(用于测试或重新配置)"""
    global _llm_instance
    _llm_instance = None

