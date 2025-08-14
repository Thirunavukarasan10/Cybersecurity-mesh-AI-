import os
import sys
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet
import base64

# Function to derive a key from username and password
def derive_key(username, password, salt=b'secure_salt'):
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive((username + password).encode()))
    return key

# Get username and password from command-line arguments
if len(sys.argv) != 3:
    print("Usage: python obfuscate.py <username> <password>")
    sys.exit(1)

username = sys.argv[1]
password = sys.argv[2]

# Derive encryption key
key = derive_key(username, password)
print(f"Derived key during obfuscation: {key}")
cipher = Fernet(key)

# Directory containing the Python files
directory = "d:\\KPR Hack\\Mesh 2"

# Obfuscate all .py files in the directory
for filename in os.listdir(directory):
    if filename.endswith(".py") and filename not in ["obfuscate.py", "decryptor.py"]:  # Skip utility scripts
        filepath = os.path.join(directory, filename)
        
        # Check if the file is already obfuscated
        with open(filepath, "r") as file:
            if "# OBFUSCATED" in file.read():
                print(f"Skipping already obfuscated file: {filename}")
                continue
        
        # Read the original content
        with open(filepath, "r") as file:
            original_code = file.read()
        
        # Encrypt the content
        encrypted_code = cipher.encrypt(original_code.encode())
        
        # Replace the file content with the obfuscated version
        with open(filepath, "w") as file:
            file.write(f"""
# OBFUSCATED
from decryptor import decrypt_code

# Encrypted code
encrypted_code = {encrypted_code}

# Decrypt and execute the code
exec(decrypt_code(encrypted_code))
""")
        print(f"Obfuscated: {filename}")