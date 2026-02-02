import asyncio
import traceback

from sqlalchemy.sql import text as sa_text

from apps.db.base import workflow_db


async def rm_alembic_version():
    async with workflow_db.sessionmaker() as session:
        try:
            await session.execute(sa_text('''TRUNCATE TABLE alembic_version'''))
            await session.commit()
        except:
            print(f"error: {traceback.format_exc()}")


if __name__ == "__main__":
    asyncio.run(rm_alembic_version())
