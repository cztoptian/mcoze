from apps.core.config import DB_ENGINE_URL, POOL_SIZE, MAX_OVERFLOW
from apps.db.connectmanager import DBConnectionManager

workflow_db = DBConnectionManager(DB_ENGINE_URL, is_async=True, create_engine_args={
    "max_overflow": MAX_OVERFLOW,
    "pool_size": POOL_SIZE,
})
