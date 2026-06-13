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


class CrwScrapeWebsiteToolSchema(BaseModel):
    url: str = Field(description="Website URL")


class CrwScrapeWebsiteTool(BaseTool):
    """
    Tool for scraping webpages using fastCRW.

    fastCRW is a Firecrawl-compatible web scraper that ships as a single binary.
    Run it self-hosted (free, AGPL open core) or via the managed cloud at
    https://fastcrw.com. With no ``api_url`` the SDK targets the managed cloud and
    reads the key from the ``CRW_API_KEY`` environment variable; set ``CRW_LOCAL=1``
    to run the local engine, or pass ``api_url`` to point at a self-hosted server.

    Args:
        api_url (str): Optional. Base URL of a self-hosted fastCRW server.
            Defaults to the managed cloud (https://fastcrw.com/api).
        api_key (str): Optional. Your fastCRW API key. Defaults to the
            ``CRW_API_KEY`` environment variable.
        config (dict): Optional. It contains fastCRW API parameters.

    Default configuration options:
        formats (list[str]): Content formats to return. Default: ["markdown"]
        onlyMainContent (bool): Only return main content. Default: True
        includeTags (list[str]): Tags to include. Default: []
        excludeTags (list[str]): Tags to exclude. Default: []
        headers (dict): Headers to include. Default: {}
        waitFor (int): Time to wait for page to load in ms. Default: 0
    """

    model_config = ConfigDict(
        arbitrary_types_allowed=True, validate_assignment=True, frozen=False
    )
    name: str = "CRW web scrape tool"
    description: str = "Scrape webpages using fastCRW and return the contents"
    args_schema: type[BaseModel] = CrwScrapeWebsiteToolSchema
    api_url: str | None = None
    api_key: str | None = None
    config: dict[str, Any] = Field(
        default_factory=lambda: {
            "formats": ["markdown"],
            "onlyMainContent": True,
            "includeTags": [],
            "excludeTags": [],
            "headers": {},
            "waitFor": 0,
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
        if CrwClient is Any:
            import click

            if click.confirm(
                "You are missing the 'crw' package. Would you like to install it?"
            ):
                import subprocess

                subprocess.run(["uv", "add", "crw"], check=True)
            else:
                raise ImportError(
                    "`crw` package not found, please run `uv add crw`"
                )

        self._crw = CrwClient(api_url=self.api_url, api_key=self.api_key)

    def _run(self, url: str):
        if not self._crw:
            raise RuntimeError("CrwClient not properly initialized")

        formats = self.config.get("formats")
        only_main_content = self.config.get("onlyMainContent", True)
        extra: dict[str, Any] = {
            k: v
            for k, v in self.config.items()
            if k not in ("formats", "onlyMainContent")
        }

        return self._crw.scrape(
            url,
            formats=formats,
            only_main_content=only_main_content,
            **extra,
        )


try:
    from crw import CrwClient

    # Must rebuild model after class is defined
    if not hasattr(CrwScrapeWebsiteTool, "_model_rebuilt"):
        CrwScrapeWebsiteTool.model_rebuild()
        CrwScrapeWebsiteTool._model_rebuilt = True
except ImportError:
    """
    When this tool is not used, then exception can be ignored.
    """
