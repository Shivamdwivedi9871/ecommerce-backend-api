from google import genai
from google.genai import types
from sqlalchemy.orm import Session
from app.core.config import settings
from app.products.models import Product
from app.cart.models import CartItems

ai_client = genai.Client(api_key=settings.GEMINI_API_KEY)

def run_agent(question:str, user_id:int, db:Session):
    def search_product(query:str)->str:
        '''Search store Products by name and return id, name, price, stock.'''
        items = db.query(Product).filter(Product.name.ilike(f'%{query}%')).all()
        return str([{'id': p.id, 'name': p.name, 'price': p.price, 'stock':p.stock} for p in items])

    def add_to_cart(product_id:int, quantity:int=1)->str:
        """Add a product for the logged in users to the shopping cart."""
        product=db.query(Product).filter(Product.id==product_id).first()
        if not product or quantity > Product.stock:
            return "Product Unavailable of not in stock"
        
        # Add or update
        new_items = CartItems(user_id=user_id, product_id=product_id, quantity=quantity)
        db.add(new_items)
        db.commit()

        return f"Added {quantity} X {product.name} to cart"
    
    response = ai_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=question,
        config=types.GenerateContentConfig(tools=[search_product, add_to_cart])
    )
    return response.text