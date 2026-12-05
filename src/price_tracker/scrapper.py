from firecrawl import FirecrawlApp
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

app = FirecrawlApp()

class Product(BaseModel):
    url: str = Field(description="The URL of the product")
    name: str = Field(description="Name of the product")
    price: str = Field(description="Current price of the product")
    currency: str = Field(description="Currency code (USD, INR, etc)")
    image_url: str = Field(description="URL of the product image")