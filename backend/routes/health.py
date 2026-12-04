import os,socket
from fastapi import APIRouter
from sqlalchemy import text
from backend.database.database import SessionLocal
router=APIRouter(tags=['Health'])
@router.get('/api/v1/health')
def health():
    try:
        with SessionLocal() as db: db.execute(text('SELECT 1'))
        reachable=True
    except Exception: reachable=False
    return dict(hostname=socket.gethostname(),ip=os.getenv('SERVER_IP','127.0.0.1'),database=reachable)
