from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health():
    res = client.get('/health')
    assert res.status_code == 200
    assert res.json()['status'] == 'ok'


def test_conversation_turn():
    payload = {
        'session_id': 's1',
        'user_id': 'u1',
        'user_message': 'please remind me for 6am alarm',
        'locale': 'en-IN',
        'channel': 'mobile',
        'role_mode': 'auto',
    }
    res = client.post('/v1/conversation/turn', json=payload)
    assert res.status_code == 200
    body = res.json()
    assert body['tone'] in {'casual', 'supportive', 'professional', 'safety'}
    assert isinstance(body['actions'], list)


def test_memory_and_briefing():
    upsert = {
        'user_id': 'u2',
        'key': 'family_name',
        'value': 'Sharma',
        'consent_token': 'yes',
        'ttl': 3600,
    }
    res = client.post('/v1/memory/upsert', json=upsert)
    assert res.status_code == 200

    briefing = client.get('/v1/briefing/daily', params={'user_id': 'u2'})
    assert briefing.status_code == 200
    assert briefing.json()['memory']['family_name'] == 'Sharma'


def test_sos_escalation():
    payload = {
        'user_id': 'u3',
        'reason': 'panic',
        'location': 'Delhi',
        'preferred_contact_channel': 'phone',
    }
    res = client.post('/v1/sos/escalate', json=payload)
    assert res.status_code == 200
    assert res.json()['status'] == 'ok'
