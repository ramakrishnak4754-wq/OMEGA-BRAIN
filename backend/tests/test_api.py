from fastapi.testclient import TestClient
from app.main import app

def test_core_api():
    with TestClient(app) as client:
        assert client.get('/api/health').status_code == 200
        activities = client.get('/api/activities').json()
        assert activities['total'] == 5
        assert client.get('/api/activities/search', params={'q':'pendulum'}).json()['total'] == 1
        assert client.get('/api/activities/simple-electric-bulb-circuit').status_code == 200
        assert len(client.get('/api/sources').json()) == 12
        assert client.get('/api/simulations/electric-circuit').status_code == 200
