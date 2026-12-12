from fastapi.testclient import TestClient
from app.main import app
import uuid
client = TestClient(app)

def helper():
    admin_user = f'admin_{uuid.uuid4()}@example.com'
    test_user = f'test_{uuid.uuid4()}@example.com'
    password= 'test123!'

    admin_signup = client.post('/api/v1/auth/signup', json={'email': admin_user, 'password':password, 'role':'admin'})
    assert admin_signup.status_code == 201
    
    admin_login = client.post('/api/v1/auth/login', json={'email':admin_user, 'password':password})
    assert admin_login.status_code==200
    
    admin_token = admin_login.json()['access_token']

    user_signup = client.post('/api/v1/auth/signup', json={'email':test_user, 'password':password, 'role':'user'})
    assert user_signup.status_code==201

    user_login = client.post('/api/v1/auth/login', json={'email':test_user, 'password':password})
    assert user_login.status_code==200

    user_token = user_login.json()['access_token']

    return admin_token, user_token

def test_cart_add_and_checkout_flow():
    admin_token, user_token = helper()
    
    product_data = [
        {
        'name': 'Mobile',
        'description': 'Mobile',
        'price': 200000.0,
        'stock':5,
        'category': 'Electronics'
    },
    {
        'name': 'Headphone',
        'description': 'Headphones',
        'price': 12000.0,
        'stock':1,
        'category': 'Electronics'
    },
    ]

    get_product_id = []

    for product in product_data:
        product_create = client.post(
            '/api/v1/admin/products/create-product', 
            json=product, 
            headers={'Authorization': f'Bearer {admin_token}'}
            )
        assert product_create.status_code==201
        get_product_id.append(product_create.json()['id'])

    for product_id in get_product_id:
        cart_add = client.post('/api/v1/cart/add', json={'product_id': product_id, 'quantity': 1}, headers={'Authorization': f'Bearer {user_token}'})
        assert cart_add.status_code==201

    checkout_cart = client.post('/api/v1/checkout', headers={'Authorization': f'Bearer {user_token}'})
    assert checkout_cart.status_code == 201

    get_cart = client.get('/api/v1/cart', headers={'Authorization': f'Bearer {user_token}'})
    assert get_cart.status_code == 200
    assert get_cart.json() == []

    get_order = client.get('/api/v1/orders', headers={'Authorization': f'Bearer {user_token}'})
    assert get_order.status_code == 200
    assert len(get_order.json()) >= 1
