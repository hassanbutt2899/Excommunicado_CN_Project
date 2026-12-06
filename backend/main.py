import asyncio, logging, os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from backend.database.database import SessionLocal
from backend.services.market import update_prices
from backend.routes import crypto,wallet,transactions,inventory,freeze,health,auth,users,whoami

async def market_loop():
    while True:
        await asyncio.sleep(3.5)
        try:
            def tick():
                with SessionLocal() as db: update_prices(db)
            await asyncio.to_thread(tick)
        except Exception: logging.exception('Market update failed')

@asynccontextmanager
async def lifespan(app):
    task=asyncio.create_task(market_loop()) if os.getenv('SIMULATE_MARKET','true').lower()=='true' else None
    try: yield
    finally:
        if task:
            task.cancel()
            await asyncio.gather(task,return_exceptions=True)

app=FastAPI(title='Excommunicado Exchange Simulator',lifespan=lifespan)
for module in (crypto,wallet,transactions,inventory,freeze,health,auth,users,whoami): app.include_router(module.router)

from backend.services.permissions import AuthMiddleware
from backend.exceptions import register_exception_handlers
app.add_middleware(AuthMiddleware)
register_exception_handlers(app)
