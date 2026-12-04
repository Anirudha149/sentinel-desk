from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.session import engine, Base
from app.api import auth, alerts, cases, users


app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.on_event('startup')
def create_tables():
    Base.metadata.create_all(bind=engine)


app.include_router(auth.router)
app.include_router(alerts.router)
app.include_router(cases.router)
app.include_router(users.router)


@app.get('/health')
def health_check():
    return {'status': 'ok', 'service': 'sentineldesk-api'}


@app.get('/')
def root():
    return {'message': 'Welcome to SentinelDesk API', 'docs': '/docs'}
