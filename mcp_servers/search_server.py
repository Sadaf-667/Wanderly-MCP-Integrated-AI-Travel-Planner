
from mcp.server.fastmcp import FastMCP
import httpx
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs

mcp = FastMCP("Wanderly Search Server")


@mcp.tool()
def search_places(
    destination: str,
    category: str = "tourist attractions"
) -> list:
    query = f"{category} in {destination}"
    url = "https://lite.duckduckgo.com/lite/"

    try:
        headers = {"User-Agent": "Mozilla/5.0"}

        response = httpx.get(
            url,
            params={"q": query},
            headers=headers,
            timeout=20,
            follow_redirects=True
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        results = []

        for title_element in soup.select("a.result-link"):
            result_url = title_element.get("href", "")

            if result_url.startswith("//"):
                result_url = "https:" + result_url

            parsed_url = urlparse(result_url)

            if "duckduckgo.com" in parsed_url.netloc:
                original_url = parse_qs(
                    parsed_url.query
                ).get("uddg", [])

                if original_url:
                    result_url = original_url[0]

            # DuckDuckGo puts the description in the
            # table row immediately after the title row.
            row = title_element.find_parent("tr")
            next_row = row.find_next_sibling("tr") if row else None

            description_element = (
                next_row.select_one(".result-snippet")
                if next_row else None
            )

            results.append({
                "title": title_element.get_text(
                    " ", strip=True
                ),
                "description": (
                    description_element.get_text(
                        " ", strip=True
                    )
                    if description_element else ""
                ),
                "url": result_url
            })

            if len(results) == 5:
                break

        if not results:
            raise RuntimeError(
                "DuckDuckGo returned no search results."
            )

        return results

    except Exception as e:
        raise RuntimeError(
            f"Search failed: {str(e)}"
        )


if __name__ == "__main__":
    mcp.run(transport="stdio")
