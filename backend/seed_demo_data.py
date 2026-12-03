import uuid
from datetime import datetime, timedelta
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.db.session import SessionLocal, engine
from app.models import (
    Tenant, User, Alert, Case,
    AlertSeverity, AlertStatus,
    CaseStatus, CasePriority
)
from app.db.base import Base


pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def seed_data():
    db: Session = SessionLocal()
    try:
        # Clear existing data (for re-runs)
        db.query(Case).delete()
        db.query(Alert).delete()
        db.query(User).delete()
        db.query(Tenant).delete()
        db.commit()

        # ---- Tenant 1: Acme Corp ----
        acme = Tenant(
            id=uuid.uuid4(),
            name='Acme Corporation',
            slug='acme-corp'
        )
        db.add(acme)

        # Users for Acme
        acme_admin = User(
            id=uuid.uuid4(),
            tenant_id=acme.id,
            email='admin@acme.com',
            hashed_password=hash_password('demo123'),
            full_name='Alice Admin',
            role='admin',
            is_active=True
        )
        acme_analyst = User(
            id=uuid.uuid4(),
            tenant_id=acme.id,
            email='analyst@acme.com',
            hashed_password=hash_password('demo123'),
            full_name='Bob Analyst',
            role='analyst',
            is_active=True
        )
        acme_viewer = User(
            id=uuid.uuid4(),
            tenant_id=acme.id,
            email='viewer@acme.com',
            hashed_password=hash_password('demo123'),
            full_name='Carol Viewer',
            role='viewer',
            is_active=True
        )
        db.add_all([acme_admin, acme_analyst, acme_viewer])

        # Alerts for Acme
        acme_alerts = [
            Alert(
                id=uuid.uuid4(),
                tenant_id=acme.id,
                title='Suspicious PowerShell Execution',
                description='Multiple encoded PowerShell commands detected on host WKS-042',
                severity=AlertSeverity.high,
                status=AlertStatus.open,
                source='crowdstrike',
                source_event_id='cs-2024-001234',
                raw_data='{\"host\": \"WKS-042\", \"user\": \"jdoe\", \"command\": \"powershell -enc ...\"}',
                created_at=datetime.utcnow() - timedelta(hours=2)
            ),
            Alert(
                id=uuid.uuid4(),
                tenant_id=acme.id,
                title='Failed SSH Brute Force',
                description='50+ failed SSH attempts from 45.77.123.45 in 5 minutes',
                severity=AlertSeverity.medium,
                status=AlertStatus.investigating,
                source='sentinelone',
                source_event_id='s1-2024-005678',
                raw_data='{\"source_ip\": \"45.77.123.45\", \"attempts\": 52, \"target\": \"server-01\"}',
                created_at=datetime.utcnow() - timedelta(hours=5)
            ),
            Alert(
                id=uuid.uuid4(),
                tenant_id=acme.id,
                title='Malware Detection: Trojan.Generic',
                description='Windows Defender detected and quarantined Trojan.Generic on WKS-015',
                severity=AlertSeverity.critical,
                status=AlertStatus.resolved,
                source='defender',
                source_event_id='wd-2024-009999',
                raw_data='{\"host\": \"WKS-015\", \"file\": \"C:\\\\Temp\\\\malware.exe\", \"action\": \"quarantined\"}',
                created_at=datetime.utcnow() - timedelta(days=1)
            ),
        ]
        db.add_all(acme_alerts)

        # Cases for Acme
        acme_cases = [
            Case(
                id=uuid.uuid4(),
                tenant_id=acme.id,
                alert_id=acme_alerts[0].id,
                assignee_id=acme_analyst.id,
                title='Investigate PowerShell Execution on WKS-042',
                description='Analyze encoded PowerShell command for potential lateral movement',
                status=CaseStatus.in_progress,
                priority=CasePriority.high,
                created_at=datetime.utcnow() - timedelta(hours=1)
            ),
            Case(
                id=uuid.uuid4(),
                tenant_id=acme.id,
                alert_id=acme_alerts[1].id,
                assignee_id=acme_analyst.id,
                title='SSH Brute Force from 45.77.123.45',
                description='Block source IP and review authentication logs',
                status=CaseStatus.open,
                priority=CasePriority.medium,
                created_at=datetime.utcnow() - timedelta(hours=4)
            ),
            Case(
                id=uuid.uuid4(),
                tenant_id=acme.id,
                alert_id=acme_alerts[2].id,
                assignee_id=acme_admin.id,
                title='Trojan.Generic on WKS-015 - Resolved',
                description='Malware quarantined. Verify no persistence mechanisms.',
                status=CaseStatus.resolved,
                priority=CasePriority.critical,
                created_at=datetime.utcnow() - timedelta(days=1),
                resolved_at=datetime.utcnow() - timedelta(hours=12)
            ),
        ]
        db.add_all(acme_cases)

        # ---- Tenant 2: Globex Inc ----
        globex = Tenant(
            id=uuid.uuid4(),
            name='Globex Inc',
            slug='globex-inc'
        )
        db.add(globex)

        # Users for Globex
        globex_admin = User(
            id=uuid.uuid4(),
            tenant_id=globex.id,
            email='admin@globex.com',
            hashed_password=hash_password('demo123'),
            full_name='Dave Admin',
            role='admin',
            is_active=True
        )
        globex_analyst = User(
            id=uuid.uuid4(),
            tenant_id=globex.id,
            email='analyst@globex.com',
            hashed_password=hash_password('demo123'),
            full_name='Eve Analyst',
            role='analyst',
            is_active=True
        )
        db.add_all([globex_admin, globex_analyst])

        # Alerts for Globex
        globex_alerts = [
            Alert(
                id=uuid.uuid4(),
                tenant_id=globex.id,
                title='Data Exfiltration Attempt',
                description='Large outbound transfer to unknown IP 198.51.100.23',
                severity=AlertSeverity.critical,
                status=AlertStatus.open,
                source='darktrace',
                source_event_id='dt-2024-001111',
                raw_data='{\"dest_ip\": \"198.51.100.23\", \"bytes\": 2147483648, \"protocol\": \"HTTPS\"}',
                created_at=datetime.utcnow() - timedelta(minutes=30)
            ),
            Alert(
                id=uuid.uuid4(),
                tenant_id=globex.id,
                title='Phishing Email Campaign',
                description='Multiple users received credential harvesting email',
                severity=AlertSeverity.medium,
                status=AlertStatus.investigating,
                source='proofpoint',
                source_event_id='pp-2024-002222',
                raw_data='{\"campaign_id\": \"phish-2024-q4\", \"recipients\": 45, \"clicked\": 3}',
                created_at=datetime.utcnow() - timedelta(hours=3)
            ),
        ]
        db.add_all(globex_alerts)

        # Cases for Globex
        globex_cases = [
            Case(
                id=uuid.uuid4(),
                tenant_id=globex.id,
                alert_id=globex_alerts[0].id,
                assignee_id=globex_analyst.id,
                title='Investigate Data Exfiltration to 198.51.100.23',
                description='Identify compromised host and data stolen',
                status=CaseStatus.in_progress,
                priority=CasePriority.critical,
                created_at=datetime.utcnow() - timedelta(minutes=15)
            ),
            Case(
                id=uuid.uuid4(),
                tenant_id=globex.id,
                alert_id=globex_alerts[1].id,
                assignee_id=globex_admin.id,
                title='Phishing Campaign Response',
                description='Reset passwords for clicked users, block sender domain',
                status=CaseStatus.open,
                priority=CasePriority.high,
                created_at=datetime.utcnow() - timedelta(hours=2)
            ),
        ]
        db.add_all(globex_cases)

        db.commit()
        print('Seed data created successfully!')
        print(f'Acme Corp: {len(acme_alerts)} alerts, {len(acme_cases)} cases, 3 users')
        print(f'Globex Inc: {len(globex_alerts)} alerts, {len(globex_cases)} cases, 2 users')

    except Exception as e:
        db.rollback()
        print(f'Error: {e}')
        raise
    finally:
        db.close()


if __name__ == '__main__':
    seed_data()
