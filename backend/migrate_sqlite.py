"""SQLite database migration script to add auth fields to User model."""

import asyncio
from sqlalchemy import text
from app.database import engine


async def migrate():
    """Run database migration for SQLite."""
    print("Starting SQLite database migration...")
    print("-" * 50)

    async with engine.begin() as conn:
        # 1. Check if password_hash column exists and add if not
        result = await conn.execute(
            text("""
                PRAGMA table_info(user)
            """)
        )
        
        columns = [row[1] for row in result.fetchall()]  # Column names are in index 1
        
        if 'password_hash' not in columns:
            print("1. Adding password_hash column to user table...")
            await conn.execute(
                text('ALTER TABLE "user" ADD COLUMN password_hash TEXT')
            )
            print("   [OK] Added password_hash column")
        else:
            print("1. [OK] password_hash column already exists")

        # 2. Check if name column exists and add if not
        if 'name' not in columns:
            print("2. Adding name column to user table...")
            await conn.execute(
                text('ALTER TABLE "user" ADD COLUMN name TEXT')
            )
            print("   [OK] Added name column")
        else:
            print("2. [OK] name column already exists")

        # 3. Initialize the database with the required tables if they don't exist
        # Check if conversations table exists
        result = await conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='conversation';"))
        if not result.fetchone():
            print("3. Creating conversation table...")
            await conn.execute(text("""
                CREATE TABLE conversation (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    title TEXT DEFAULT 'New Chat',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            print("   [OK] Created conversation table")
        else:
            print("3. [OK] conversation table already exists")

        # Check if messages table exists
        result = await conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='message';"))
        if not result.fetchone():
            print("4. Creating message table...")
            await conn.execute(text("""
                CREATE TABLE message (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    tool_calls TEXT,
                    tool_results TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (conversation_id) REFERENCES conversation(id)
                )
            """))
            print("   [OK] Created message table")
        else:
            print("4. [OK] message table already exists")

    print("-" * 50)
    print("=== SQLite Migration completed successfully! ===")
    print("\nYour database is now ready for authentication and chat!")
    print("You can now start the backend server.")


if __name__ == "__main__":
    asyncio.run(migrate())