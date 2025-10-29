from cryptography.fernet import Fernet


key = Fernet.generate_key()
fernet = Fernet(key)

def encrypt_password(password:str) -> str:
    return fernet.encrypt(password.encode()).decode()

def decrypt_password(encrypted_password: str) ->str:
    return fernet.decrypt(encrypt_password.encode()).decode()