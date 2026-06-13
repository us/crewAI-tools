import os
from unittest.mock import MagicMock, patch

import pytest

from crewai_tools import CrwScrapeWebsiteTool, CrwSearchTool

SCRAPE_PATCH = (
    "crewai_tools.tools.crw_scrape_website_tool.crw_scrape_website_tool.CrwClient"
)
SEARCH_PATCH = "crewai_tools.tools.crw_search_tool.crw_search_tool.CrwClient"


@pytest.fixture(autouse=True)
def mock_crw_api_key():
    with patch.dict(os.environ, {"CRW_API_KEY": "test_key_from_env"}):
        yield


def test_crw_scrape_tool_initialization():
    with patch(SCRAPE_PATCH) as mock_client:
        tool = CrwScrapeWebsiteTool(api_key="test_api_key")

        assert tool.api_key == "test_api_key"
        assert tool.api_url is None
        mock_client.assert_called_once_with(api_url=None, api_key="test_api_key")


def test_crw_scrape_tool_initialization_with_self_host_url():
    with patch(SCRAPE_PATCH) as mock_client:
        tool = CrwScrapeWebsiteTool(api_url="http://localhost:3000")

        assert tool.api_url == "http://localhost:3000"
        mock_client.assert_called_once_with(
            api_url="http://localhost:3000", api_key=None
        )


def test_crw_scrape_tool_run():
    with patch(SCRAPE_PATCH) as mock_client:
        instance = MagicMock()
        instance.scrape.return_value = {"markdown": "# Hello"}
        mock_client.return_value = instance

        tool = CrwScrapeWebsiteTool(api_key="test_api_key")
        result = tool.run(url="https://fastcrw.com")

        assert result == {"markdown": "# Hello"}
        instance.scrape.assert_called_once()
        args, kwargs = instance.scrape.call_args
        assert args[0] == "https://fastcrw.com"
        assert kwargs["formats"] == ["markdown"]
        assert kwargs["only_main_content"] is True


def test_crw_search_tool_initialization():
    with patch(SEARCH_PATCH) as mock_client:
        tool = CrwSearchTool(api_key="test_api_key")

        assert tool.api_key == "test_api_key"
        assert tool.api_url is None
        mock_client.assert_called_once_with(api_url=None, api_key="test_api_key")


def test_crw_search_tool_run():
    with patch(SEARCH_PATCH) as mock_client:
        instance = MagicMock()
        instance.search.return_value = [
            {"title": "t", "url": "https://example.com", "description": "d"}
        ]
        mock_client.return_value = instance

        tool = CrwSearchTool(api_key="test_api_key")
        result = tool.run(query="fastcrw")

        assert result == [
            {"title": "t", "url": "https://example.com", "description": "d"}
        ]
        instance.search.assert_called_once()
        args, kwargs = instance.search.call_args
        assert args[0] == "fastcrw"
        assert kwargs["limit"] == 5
