from typing import TYPE_CHECKING, Any, Optional

from crewai.tools import BaseTool, EnvVar
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr

if TYPE_CHECKING:
    from crw import CrwClient


try:
    from crw import CrwClient

    CRW_AVAILABLE = True
except ImportError:
    CrwClient = Any
    CRW_AVAILABLE = False


class CrwSearchToolSchema(BaseModel):
    query: str = Field(description="Search query")


class CrwSearchTool(BaseTool):
    """
    Tool for searching the web using fastCRW.

    fastCRW is a Firecrawl-compatible web scraper that ships as a single binary.
    Web search is a managed-cloud feature: with no ``api_url`` the SDK targets the
    managed cloud at https://fastcrw.com and reads the key from the ``CRW_API_KEY``
    environment variable. Pass ``api_url`` to point at a self-hosted server.

    Args:
        api_url (str): Optional. Base URL of a self-hosted fastCRW server.
            Defaults to the managed cloud (https://fastcrw.com/api).
        api_key (str): Optional. Your fastCRW API key. Defaults to the
            ``CRW_API_KEY`` environment variable.
        config (dict): Optional. It contains fastCRW API parameters.

    Default configuration options:
        limit (int): Maximum number of results to return. Default: 5
        sources (list[str]): Result sources. Default: ["web"]
    """

    model_config = ConfigDict(
        arbitrary_types_allowed=True, validate_assignment=True, frozen=False
    )
    name: str = "CRW web search tool"
    description: str = "Search the web using fastCRW and return the results"
    args_schema: type[BaseModel] = CrwSearchToolSchema
    api_url: str | None = None
    api_key: str | None = None
    config: dict[str, Any] | None = Field(
        default_factory=lambda: {
            "limit": 5,
            "sources": ["web"],
        }
    )
    _crw: Optional["CrwClient"] = PrivateAttr(None)
    package_dependencies: list[str] = ["crw"]
    env_vars: list[EnvVar] = [
        EnvVar(name="CRW_API_KEY", description="API key for fastCRW cloud services", required=False),
    ]

    def __init__(
        self,
        api_url: str | None = None,
        api_key: str | None = None,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.api_url = api_url
        self.api_key = api_key
        self._initialize_crw()

    def _initialize_crw(self) -> None:
        if CrwClient is Any:
            import click

            if click.confirm(
                "You are missing the 'crw' package. Would you like to install it?"
            ):
                import subprocess

                try:
                    subprocess.run(["uv", "add", "crw"], check=True)
                except subprocess.CalledProcessError:
                    raise ImportError("Failed to install crw package")
            else:
                raise ImportError(
                    "`crw` package not found, please run `uv add crw`"
                )

        self._crw = CrwClient(api_url=self.api_url, api_key=self.api_key)

    def _run(
        self,
        query: str,
    ) -> Any:
        if not self._crw:
            raise RuntimeError("CrwClient not properly initialized")

        config = self.config or {}
        limit = config.get("limit", 5)
        extra: dict[str, Any] = {k: v for k, v in config.items() if k != "limit"}

        return self._crw.search(
            query,
            limit=limit,
            **extra,
        )


try:
    from crw import CrwClient  # type: ignore

    # Only rebuild if the class hasn't been initialized yet
    if not hasattr(CrwSearchTool, "_model_rebuilt"):
        CrwSearchTool.model_rebuild()
        CrwSearchTool._model_rebuilt = True
except ImportError:
    """
    When this tool is not used, then exception can be ignored.
    """
