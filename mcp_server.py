from mcp.server.mcpserver import MCPServer
from app.core.database import SessionLocal
from app.products.models import Product

mcp = MCPServer('EcommerceStore')

@mcp.tool()
def search_store_products(query:str)->list:
    """Search Products in Postgres Store."""

    db = SessionLocal()
    try:
        items = db.query(Product).filter(Product.name.ilike(f"%{query}%")).all()

        return [{'id': p.id, 'name': p.name, 'price': p.price, 'stock':p.stock} for p in items]
    finally:
        db.close()

if __name__ == "__main__":
    mcp.run()