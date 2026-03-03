from fetcher.attom_provider import ATTOMProvider

provider = ATTOMProvider()

data = provider.fetch_listings(
    zip_codes=["98103"],
    min_price=0,
    max_price=1_500_000,
)

print(f"Found {len(data)} listings")

if data:
    from pprint import pprint
    pprint(data[0])