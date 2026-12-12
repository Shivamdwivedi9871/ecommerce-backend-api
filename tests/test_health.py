from fastapi.testclient import TestClient
from app.main import app
import uuid

client = TestClient(app)

def test_health_check():
    for _ in range(5):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {'status': 'ok'}
    
    response = client.get("/health")
    assert response.status_code == 429

def test_auth_flow():
    user = f'user_{uuid.uuid4().hex[:6]}@example.com'
    password = 'Test123!'

    response = client.post("/api/v1/auth/signup", json={'email': user, 'password': password})
    assert response.status_code==201

    response = client.post("/api/v1/auth/login", json={'email':user, 'password':password})
    assert response.status_code==200
    access_token = response.json()['access_token']

    auth = {'Authorization': f'Bearer {access_token}'}

    response = client.get('/api/v1/auth/me', headers=auth)
    assert response.status_code==200

    return user, access_token

def test_no_auth():
    response = client.get('/api/v1/auth/me')
    assert response.status_code==401

def test_forgot_password():
    user,_ = test_auth_flow()
    response = client.post('/api/v1/auth/forgot-password', json={'email': user})
    assert response.status_code==200
    reset_token = response.json()['reset_token']
    return reset_token

def test_rest_password():
    reset_token = test_forgot_password()
    response = client.post('/api/v1/auth/reset-password', json={'token': reset_token, 'new_password':'test123!@'})
    assert response.status_code==201