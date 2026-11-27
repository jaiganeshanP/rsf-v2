"""Provider-independent AI / LLM integration layer."""

from app.ai.provider import (
    GeneratedSkillProposal,
    LLMProvider,
    OpenAICompatibleLLMProvider,
    RoleGenerationInput,
    RoleGenerationOutput,
    StubLLMProvider,
    get_llm_provider,
    list_template_roles,
    resolve_ai_config,
)

__all__ = [
    "GeneratedSkillProposal",
    "LLMProvider",
    "OpenAICompatibleLLMProvider",
    "RoleGenerationInput",
    "RoleGenerationOutput",
    "StubLLMProvider",
    "get_llm_provider",
    "list_template_roles",
    "resolve_ai_config",
]
