from numpy.testing import assert_
from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app
import uuid

client = TestClient(app)

def test_rag_sync_and_task():
    admin_email = f'admin_{uuid.uuid4().hex[:6]}@example.com'
    password = 'test123'

    admin_signup = client.post('/api/v1/auth/signup', json={'email': admin_email, 'password':password, 'role':'admin'})
    assert admin_signup.status_code == 201

    response = client.post('/api/v1/auth/login', json={'email':admin_email, 'password':password})
    assert response.status_code == 200
    admin_token = response.json()['access_token']

    product = {
        'name' : "Gaming Laptop",
        'description' : "Gaming Laptop for game",
        'price' : 75000.0,
        'stock' : 3,
        'category' :'Electronics'
    }

    create_product = client.post('/api/v1/admin/products/create-product', headers={'Authorization': f'Bearer {admin_token}'},json=product)
    assert create_product.status_code == 201

    sync = client.post('api/v1/ai/sync', headers={'Authorization': f'Bearer {admin_token}'})
    assert sync.status_code == 200

    with patch('app.ai.routes.ask_question', return_value='Gaming laptop available'):

        res = client.post("api/v1/ai/ask", json={'question': 'Any laptop?'})
        assert res.status_code==200
        assert res.json()['answer'] == 'Gaming laptop available'

def test_agent_requires_auth_and_works():
    user_email = f"user_{uuid.uuid4().hex[:6]}@example.com"
    password = 'test123'

    user_signup = client.post('api/v1/auth/signup', json={'email': user_email, 'password':password})
    assert user_signup.status_code == 201

    user_login = client.post('/api/v1/auth/login', json={'email': user_email, 'password':password})
    assert user_login.status_code == 200
    user_token = user_login.json()['access_token']

    response = client.post('/api/v1/ai/agent', json={'question': 'Any laptop'})
    assert response.status_code in (400, 401, 403)

    with patch('app.ai.routes.run_agent', return_value="Added to cart"):
        res = client.post("api/v1/ai/agent", json={'question': 'Add Laptop'}, headers={'Authorization':f'Bearer {user_token}'})

        assert res.status_code == 200
        assert res.json()['answer'] == 'Added to cart'







