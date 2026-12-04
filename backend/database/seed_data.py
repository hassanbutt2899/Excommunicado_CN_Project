"""Create tables and execute the SQL sample data script once."""
import os,subprocess
from pathlib import Path
from cryptography.fernet import Fernet
from sqlalchemy.engine import make_url
from backend.database.database import Base,engine,DATABASE_URL
from backend.database import models

def main():
    key=os.environ['FERNET_KEY']; ciphertext=Fernet(key.encode()).encrypt(b'0300-0000000').decode()
    Base.metadata.create_all(engine)
    url=make_url(DATABASE_URL).set(drivername='postgresql')
    env=dict(os.environ,PGPASSWORD=url.password or '',DEMO_PHONE_ENCRYPTED=ciphertext)
    subprocess.run(['psql','-h',url.host or '127.0.0.1','-p',str(url.port or 5432),'-U',url.username or '', '-d',url.database or '', '-f',str(Path(__file__).with_name('data_entry.sql'))],env=env,check=True)
if __name__=='__main__': main()
