from app.ai.base import (
    AIProvider,
    AIProviderConfigurationError,
)


class AIProviderRegistry:
    """Registers and retrieves AI provider implementations."""

    def __init__(self):
        self._providers: dict[str, AIProvider] = {}

    def register(self, provider: AIProvider) -> None:
        """Register an AI provider using its provider name."""

        name = provider.provider_name.strip().lower()

        if not name:
            raise AIProviderConfigurationError(
                "Provider name cannot be empty."
            )

        if name in self._providers:
            raise AIProviderConfigurationError(
                f"Provider '{name}' is already registered."
            )

        self._providers[name] = provider

    def get(self, provider_name: str) -> AIProvider:
        """Retrieve a registered provider by name."""

        name = provider_name.strip().lower()

        provider = self._providers.get(name)

        if provider is None:
            raise AIProviderConfigurationError(
                f"AI provider '{name}' is not registered."
            )

        return provider

    def available_providers(self) -> list[str]:
        """Return the names of all registered providers."""

        return list(self._providers.keys())
