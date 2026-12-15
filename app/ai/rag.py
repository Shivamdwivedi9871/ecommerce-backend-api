from google import genai
import chromadb
from sqlalchemy.orm import Session
from app.core.config import settings
from app.products.models import Product

ai_client = genai.Client(api_key=settings.GEMINI_API_KEY)
chroma_client = chromadb.PersistentClient(path='./chroma_db')
collection = chroma_client.get_or_create_collection("products")

def sync_products(db:Session):
    products = db.query(Product).all()

    if not products:
        return 0
    for p in products:
        collection.upsert(
            ids = [str(p.id)],
            documents = [f"{p.name} | {p.category} | price: {p.price} | stock: {p.stock} | {p.description}"]
        )
    return len(products)

def ask_question(question:str):
    results = collection.query(query_texts=[question], n_results=3)
    context = '\n'.join(results['documents'][0])
    prompt = f"Answer only from this store data: \n{context}\n\nQuestion:{question}"
    response = ai_client.models.generate_content(model="gemini-3.5-flash-lite",contents=prompt)
    return response.text

