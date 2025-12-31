from cryptography.fernet import Fernet

 
key=b'3pq_WmS9hBvLRF5qTXfBp_7ej4WVVuMnd1xPB_ztO1A=' 
 

 
cipher = Fernet(key)

def encrypt(content: str) -> str:
    return cipher.encrypt(content.encode()).decode()


def decrypt(content: str) -> str:
    return cipher.decrypt(content.encode()).decode()


 

# from cryptography.fernet import Fernet

# SECRET_KEY = Fernet.generate_key()
# cipher_suite = Fernet(SECRET_KEY)

# def encrypt(data: str) -> str:
#     return cipher_suite.encrypt(data.encode()).decode()

# def decrypt(data: str) -> str:
#     return cipher_suite.decrypt(data.encode()).decode()




#from cryptography.fernet import Fernet

# Load encryption key
# def load_key():
#     with open("secret.key", "rb") as key_file:
#         return key_file.read()

# key = load_key()
# cipher = Fernet(key)

# def encrypt(content: str) -> str:
#     return cipher.encrypt(content.encode()).decode()

# def decrypt(content: str) -> str:
#     return cipher.decrypt(content.encode()).decode()


# from cryptography.fernet import Fernet

# def encrypt(message: str, key: bytes) -> str:
#     f = Fernet(key)
#     return f.encrypt(message.encode()).decode()

# def decrypt(encrypted_message: str, key: bytes) -> str:
#     f = Fernet(key)
#     return f.decrypt(encrypted_message.encode()).decode()





