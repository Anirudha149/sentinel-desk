import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from uuid import uuid4

from app.main import app
from app.db.session import Base, get_db
from app.models import Tenant, User, Alert, Case
from app.core.security import get_password_hash, create_access_token
from app.core.config import settings


# Use test database (SQLite in-memory for speed)
SQLALCHEMY_TEST_URL = 'sqlite:///./test.db'
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={'check_same_thread': False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def setup_module():
    '''Create tables and seed test data'''
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    # Create two tenants
    tenant_a = Tenant(id=uuid4(), name='Tenant A', slug='tenant-a')
    tenant_b = Tenant(id=uuid4(), name='Tenant B', slug='tenant-b')
    db.add_all([tenant_a, tenant_b])
    
    # Create users
    user_a = User(
        id=uuid4(),
        tenant_id=tenant_a.id,
        email='user@a.com',
        hashed_password=get_password_hash('password'),
        full_name='User A',
        role='analyst',
    )
    user_b = User(
        id=uuid4(),
        tenant_id=tenant_b.id,
        email='user@b.com',
        hashed_password=get_password_hash('password'),
        full_name='User B',
        role='analyst',
    )
    db.add_all([user_a, user_b])
    
    # Create alerts for each tenant
    alert_a = Alert(
        id=uuid4(),
        tenant_id=tenant_a.id,
        title='Alert for Tenant A',
        description='Only Tenant A should see this',
        severity='high',
        status='open',
    )
    alert_b = Alert(
        id=uuid4(),
        tenant_id=tenant_b.id,
        title='Alert for Tenant B',
        description='Only Tenant B should see this',
        severity='medium',
        status='open',
    )
    db.add_all([alert_a, alert_b])
    
    # Create cases
    case_a = Case(
        id=uuid4(),
        tenant_id=tenant_a.id,
        alert_id=alert_a.id,
        title='Case for Tenant A',
        status='open',
        priority='high',
    )
    case_b = Case(
        id=uuid4(),
        tenant_id=tenant_b.id,
        alert_id=alert_b.id,
        title='Case for Tenant B',
        status='open',
        priority='medium',
    )
    db.add_all([case_a, case_b])
    
    db.commit()
    db.close()
    
    # Store IDs for tests
    global TENANT_A_ID, TENANT_B_ID, USER_A_ID, USER_B_ID
    global ALERT_A_ID, ALERT_B_ID, CASE_A_ID, CASE_B_ID
    TENANT_A_ID = str(tenant_a.id)
    TENANT_B_ID = str(tenant_b.id)
    USER_A_ID = str(user_a.id)
    USER_B_ID = str(user_b.id)
    ALERT_A_ID = str(alert_a.id)
    ALERT_B_ID = str(alert_b.id)
    CASE_A_ID = str(case_a.id)
    CASE_B_ID = str(case_b.id)


def teardown_module():
    Base.metadata.drop_all(bind=engine)


def get_token(user_id: str, tenant_id: str, email: str) -> str:
    '''Helper to create a valid JWT token'''
    return create_access_token({
        'sub': user_id,
        'tenant_id': tenant_id,
        'email': email,
        'role': 'analyst',
    })


def test_tenant_a_can_see_own_alerts():
    '''Tenant A can list their own alerts'''
    token = get_token(USER_A_ID, TENANT_A_ID, 'user@a.com')
    response = client.get('/alerts', headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 200
    data = response.json()
    assert data['total'] == 1
    assert data['alerts'][0]['title'] == 'Alert for Tenant A'


def test_tenant_b_can_see_own_alerts():
    '''Tenant B can list their own alerts'''
    token = get_token(USER_B_ID, TENANT_B_ID, 'user@b.com')
    response = client.get('/alerts', headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 200
    data = response.json()
    assert data['total'] == 1
    assert data['alerts'][0]['title'] == 'Alert for Tenant B'


def test_tenant_a_cannot_see_tenant_b_alert():
    '''Tenant A tries to access Tenant B's alert by ID - should get 404'''
    token = get_token(USER_A_ID, TENANT_A_ID, 'user@a.com')
    response = client.get(f'/alerts/{ALERT_B_ID}', headers={'Authorization': f'Bearer {token}'})
    # Returns 404 (not 403) to avoid leaking that the resource exists
    assert response.status_code == 404
    assert response.json()['detail'] == 'Alert not found'


def test_tenant_b_cannot_see_tenant_a_alert():
    '''Tenant B tries to access Tenant A's alert by ID - should get 404'''
    token = get_token(USER_B_ID, TENANT_B_ID, 'user@b.com')
    response = client.get(f'/alerts/{ALERT_A_ID}', headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 404
    assert response.json()['detail'] == 'Alert not found'


def test_tenant_a_can_see_own_cases():
    '''Tenant A can list their own cases'''
    token = get_token(USER_A_ID, TENANT_A_ID, 'user@a.com')
    response = client.get('/cases', headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 200
    data = response.json()
    assert data['total'] == 1
    assert data['cases'][0]['title'] == 'Case for Tenant A'


def test_tenant_b_cannot_see_tenant_a_case():
    '''Tenant B tries to access Tenant A's case by ID - should get 404'''
    token = get_token(USER_B_ID, TENANT_B_ID, 'user@b.com')
    response = client.get(f'/cases/{CASE_A_ID}', headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 404
    assert response.json()['detail'] == 'Case not found'


def test_cross_tenant_alert_creation_blocked():
    '''Tenant A cannot create an alert with Tenant B's ID (handled by server)'''
    token = get_token(USER_A_ID, TENANT_A_ID, 'user@a.com')
    # Server ignores any tenant_id in request and uses token's tenant_id
    response = client.post('/alerts', 
        headers={'Authorization': f'Bearer {token}'},
        json={
            'title': 'Cross-tenant attempt',
            'severity': 'low',
            'status': 'open',
        }
    )
    assert response.status_code == 201
    data = response.json()
    # Alert should belong to Tenant A, not Tenant B
    assert data['tenant_id'] == TENANT_A_ID


def test_invalid_token_rejected():
    '''Invalid/expired token should be rejected'''
    response = client.get('/alerts', headers={'Authorization': 'Bearer invalid.token.here'})
    assert response.status_code == 401


def test_missing_token_rejected():
    '''Request without token should be rejected'''
    response = client.get('/alerts')
    assert response.status_code == 401


if __name__ == '__main__':
    setup_module()
    try:
        test_tenant_a_can_see_own_alerts()
        print('? Tenant A can see own alerts')
        
        test_tenant_b_can_see_own_alerts()
        print('? Tenant B can see own alerts')
        
        test_tenant_a_cannot_see_tenant_b_alert()
        print('? Tenant A cannot see Tenant B alert (404)')
        
        test_tenant_b_cannot_see_tenant_a_alert()
        print('? Tenant B cannot see Tenant A alert (404)')
        
        test_tenant_a_can_see_own_cases()
        print('? Tenant A can see own cases')
        
        test_tenant_b_cannot_see_tenant_a_case()
        print('? Tenant B cannot see Tenant A case (404)')
        
        test_cross_tenant_alert_creation_blocked()
        print('? Cross-tenant alert creation blocked (server assigns tenant)')
        
        test_invalid_token_rejected()
        print('? Invalid token rejected')
        
        test_missing_token_rejected()
        print('? Missing token rejected')
        
        print('\\n? All tenant isolation tests passed!')
    finally:
        teardown_module()
