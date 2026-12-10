from pipeline.mcp_client import search_places

def test_search_places():
    results = search_places(
        destination="Paris",
        category="tourist attractions"
    )

    assert len(results) == 5
    assert "title" in results[0]
    assert "url" in results[0]

    print("\nSearch through pipeline client successful!")

    for place in results:
        print(f"\n{place['title']}")
        print(f"Description: {place['description']}")
        print(place["url"])
