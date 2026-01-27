from app.routers.auth import hash_password, verify_password

def test_auth():
    print('Testing authentication functions...')
    
    # Test password hashing and verification
    test_password = 'TestPass123'
    print(f'Testing with password: {test_password}')
    
    # Hash the password
    hashed = hash_password(test_password)
    print(f'Hashed password length: {len(hashed)}')
    print(f'Hashed password preview: {hashed[:50]}...')
    
    # Verify the password
    is_valid = verify_password(test_password, hashed)
    print(f'Verification result: {is_valid}')
    
    # Test with wrong password
    is_invalid = verify_password('WrongPass456', hashed)
    print(f'Wrong password verification: {is_invalid}')
    
    if is_valid and not is_invalid:
        print(':) Authentication functions working correctly!')
    else:
        print(':( Authentication functions have issues!')

if __name__ == "__main__":
    test_auth()