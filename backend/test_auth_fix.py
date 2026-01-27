"""
Test script to debug the authentication issue
"""
import sys
import os
import asyncio
from sqlmodel import select
from app.models import User
from app.database import get_session, init_db
from app.routers.auth import hash_password, verify_password
from passlib.context import CryptContext

# Add the current directory to the path
sys.path.insert(0, os.path.abspath('.'))

async def test_auth_functions():
    print("Testing authentication functions...")
    
    # Test password hashing
    test_password = "TestPass123"
    print(f"Original password: {test_password}")
    
    try:
        hashed = hash_password(test_password)
        print(f"Hashed password: {hashed}")
        
        # Test verification
        is_valid = verify_password(test_password, hashed)
        print(f"Verification result: {is_valid}")
        
        if is_valid:
            print(":) Password hashing and verification working correctly!")
        else:
            print(":( Password verification failed!")

    except Exception as e:
        print(f":( Error in password functions: {e}")
        import traceback
        traceback.print_exc()

    # Test database connection
    print("\nTesting database connection...")
    try:
        await init_db()
        print(":) Database initialized successfully")

        # Test creating a session and querying
        async for session in get_session():
            result = await session.execute(select(User).limit(1))
            users = result.scalars().all()
            print(f":) Found {len(users)} existing users in database")
            break

    except Exception as e:
        print(f":( Database error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_auth_functions())