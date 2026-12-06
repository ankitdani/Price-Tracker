from firecrawl import Firecrawl
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from datetime import datetime, timezone

load_dotenv()

app = Firecrawl()

class Product(BaseModel):
    url: str = Field(description="The URL of the product")
    name: str = Field(description="Name of the product")
    price: float = Field(description="Current price of the product")
    currency: str = Field(description="Currency code (USD, INR, etc)")
    image_url: str | None = Field(description="URL of the product image")

def scrape_product(url: str):
    extracted_data = app.scrape(
        url, formats=[{"type":"json", "schema": Product.model_json_schema()}]
    )
    product = Product.model_validate(extracted_data.json)
    data = product.model_dump()
    data["url"] = url    
    data["timestamp"] = datetime.now(timezone.utc)
    return data

if __name__ == "__main__":
    product = "https://www.amazon.com/gp/product/B002U21ZZK/"
    print(scrape_product(product))