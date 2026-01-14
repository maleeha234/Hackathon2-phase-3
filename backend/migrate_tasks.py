import asyncio
from sqlalchemy import text
from app.database import engine

async def migrate():
    print("Starting Task model expansion migration...")
    print("-" * 50)

    async with engine.begin() as conn:
        # Check and add 'priority'
        result = await conn.execute(
            text("SELECT column_name FROM information_schema.columns WHERE table_name = 'task' AND column_name = 'priority'")
        )
        if not result.fetchone():
            print("Adding 'priority' column...")
            await conn.execute(text('ALTER TABLE "task" ADD COLUMN priority VARCHAR(20) DEFAULT \'medium\''))

        # Check and add 'category'
        result = await conn.execute(
            text("SELECT column_name FROM information_schema.columns WHERE table_name = 'task' AND column_name = 'category'")
        )
        if not result.fetchone():
            print("Adding 'category' column...")
            await conn.execute(text('ALTER TABLE "task" ADD COLUMN category VARCHAR(50) DEFAULT \'others\''))

        # Check and add 'due_date'
        result = await conn.execute(
            text("SELECT column_name FROM information_schema.columns WHERE table_name = 'task' AND column_name = 'due_date'")
        )
        if not result.fetchone():
            print("Adding 'due_date' column...")
            await conn.execute(text('ALTER TABLE "task" ADD COLUMN due_date TIMESTAMP'))

    print("-" * 50)
    print("Migration finished!")

if __name__ == "__main__":
    asyncio.run(migrate())
