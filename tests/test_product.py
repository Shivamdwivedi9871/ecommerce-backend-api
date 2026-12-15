from fastapi.testclient import TestClient
from app.main import app
import uuid

client = TestClient(app)

def helper():
    admin = f'admin_{uuid.uuid4()}@example.com'

    user = f'user_{uuid.uuid4()}@exampl.com'
    password = 'test123!'

    response = client.post('/api/v1/auth/signup', json={'email': admin, 'password':password, 'role': 'admin'})
    assert response.status_code == 201

    admin_login = client.post('/api/v1/auth/login', json={'email': admin, 'password': password})
    assert admin_login.status_code==200
    admin_token = admin_login.json()['access_token']

    response_user = client.post('/api/v1/auth/signup', json={'email': user, 'password': password, 'role': 'user'})
    assert response_user.status_code==201

    user_login = client.post('/api/v1/auth/login', json={'email': user, 'password': password})
    assert user_login.status_code==200

    user_token = user_login.json()['access_token']

    return admin_token, user_token

def test_admin_only_and_pagination():
    admin_token, user_token = helper()

    payload = {
        'name': 'Apple',
        'description': 'Fruits',
        'price': 1.0,
        'stock':2,
        'category':'fruit'
    }

    admin_payload= [
        {
        'name': 'Apple',
        'description': 'Fruits',
        'price': 1.0,
        'stock':2,
        'category':'fruit'
    },
    {
        'name': 'Mobile',
        'description': 'Mobile Phone',
        'price': 15000.0,
        'stock':12,
        'category':'Electronics'
    },
    {
        'name': 'Headphone',
        'description': 'Headphone',
        'price': 2100.0,
        'stock':20,
        'category':'Electronics'
    }
    ]

    user_post = client.post('/api/v1/admin/products/create-product', headers={'Authorization':f'Bearer {user_token}'},  json=payload)
    assert user_post.status_code == 403

    for item in admin_payload:
        admin_post = client.post('/api/v1/admin/products/create-product', headers={'Authorization': f'Bearer {admin_token}'}, json=item)
        assert admin_post.status_code==201

    get_data = client.get('/api/v1/products/?page=1&page_size=2')
    assert get_data.status_code == 200
    assert len(get_data.json()['items']) == 2

    product_get = client.get('/api/v1/products/?search=mobile')
    assert product_get.status_code==200
    len(product_get.json()['items']) >= 1
