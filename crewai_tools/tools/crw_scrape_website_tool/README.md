# CrwScrapeWebsiteTool

## Description

[fastCRW](https://fastcrw.com) is a Firecrawl-compatible web scraper that ships as a single binary. Run it self-hosted (free, AGPL open core) or via the managed cloud to convert any website into clean markdown or structured data.

## Installation

- Get an API key from [fastcrw.com](https://fastcrw.com) and set it in environment variables (`CRW_API_KEY`), or run the engine locally with `CRW_LOCAL=1`.
- Install the [crw SDK](https://pypi.org/project/crw/) along with `crewai[tools]` package:

```
pip install crw 'crewai[tools]'
```

## Example

Utilize the CrwScrapeWebsiteTool as follows to allow your agent to load websites:

```python
from crewai_tools import CrwScrapeWebsiteTool

tool = CrwScrapeWebsiteTool(config={"formats": ['html']})
tool.run(url="fastcrw.com")
```

## Arguments

- `api_url`: Optional. Base URL of a self-hosted fastCRW server. Defaults to the managed cloud (`https://fastcrw.com/api`).
- `api_key`: Optional. Specifies fastCRW API key. Defaults is the `CRW_API_KEY` environment variable.
- `config`: Optional. It contains fastCRW API parameters.


This is the default configuration

```python
{
    "formats": ["markdown"],
    "onlyMainContent": True,
    "includeTags": [],
    "excludeTags": [],
    "headers": {},
    "waitFor": 0,
}
```
