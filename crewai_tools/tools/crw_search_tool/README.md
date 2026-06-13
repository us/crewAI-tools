# CrwSearchTool

## Description

[fastCRW](https://fastcrw.com) is a Firecrawl-compatible web scraper that ships as a single binary. Run it self-hosted (free, AGPL open core) or via the managed cloud to search the web and convert results into clean markdown or structured data.

## Installation

- Get an API key from [fastcrw.com](https://fastcrw.com) and set it in environment variables (`CRW_API_KEY`).
- Install the [crw SDK](https://pypi.org/project/crw/) along with `crewai[tools]` package:

```
pip install crw 'crewai[tools]'
```

## Example

Utilize the CrwSearchTool as follows to allow your agent to search the web:

```python
from crewai_tools import CrwSearchTool

tool = CrwSearchTool(config={"limit": 5})
tool.run(query="fastcrw web scraping")
```

## Arguments

- `api_url`: Optional. Base URL of a self-hosted fastCRW server. Defaults to the managed cloud (`https://fastcrw.com/api`).
- `api_key`: Optional. Specifies fastCRW API key. Defaults is the `CRW_API_KEY` environment variable.
- `config`: Optional. It contains fastCRW API parameters.


This is the default configuration

```python
{
    "limit": 5,
    "sources": ["web"],
}
```
