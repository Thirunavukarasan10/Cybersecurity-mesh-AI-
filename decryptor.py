import torch
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
import getpass
import os

# Global variable to store the derived key
_decryption_key = None

def get_decryption_key():
    global _decryption_key
    if _decryption_key is None:
        # Prompt for credentials once
        username = input("Enter username for decryption: ")
        password = getpass.getpass("Enter password for decryption: ")

        # Derive the decryption key
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'secure_salt',  # Ensure this matches the salt used during obfuscation
            iterations=100000,
        )
        _decryption_key = base64.urlsafe_b64encode(kdf.derive((username + password).encode()))
    return _decryption_key

def decrypt_code(encrypted_code, filepath=None):
    key = get_decryption_key()
    cipher = Fernet(key)
    decrypted_code = cipher.decrypt(encrypted_code).decode()

    # If a filepath is provided, restore the original code in the file
    if filepath:
        with open(filepath, "w") as file:
            file.write(decrypted_code)
        print(f"Decrypted and restored: {filepath}")

    return decrypted_code

def decrypt_all_files(directory):
    """
    Decrypt all obfuscated Python files in the specified directory.
    """
    for filename in os.listdir(directory):
        if filename.endswith(".py") and filename != "decryptor.py":  # Skip the decryptor itself
            filepath = os.path.join(directory, filename)
            
            # Read the obfuscated file
            with open(filepath, "r") as file:
                content = file.read()
            
            # Check if the file is obfuscated
            if "# OBFUSCATED" in content:
                # Extract the encrypted code
                encrypted_code_start = content.find("encrypted_code = ") + len("encrypted_code = ")
                encrypted_code_end = content.find("\n", encrypted_code_start)
                encrypted_code = eval(content[encrypted_code_start:encrypted_code_end])
                
                # Decrypt and restore the file
                decrypt_code(encrypted_code, filepath)

# Example usage of ModelSecurity class (unchanged)
class ModelSecurity:
    def __init__(self, model):
        self.model = model

    def secure_predict(self, images):
        if not self.validate(images):
            raise Exception("Potential attack detected! Blocking input.")
        return self.model(images)

    def validate(self, images):
        return torch.isfinite(images).all()

    def verify_model_integrity(self):
        for param in self.model.parameters():
            if not torch.isfinite(param).all():
                return False
        return True

if __name__ == "__main__":
    # Specify the directory containing the obfuscated files
    directory = "d:\\KPR Hack\\Mesh 2"
    decrypt_all_files(directory)
