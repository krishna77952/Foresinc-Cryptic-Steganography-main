from Crypto.Cipher import AES
import base64
import os
import hashlib

KEY_FILE = 'aes_key.bin'

def get_key():
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, 'rb') as f:
            return f.read()
    else:
        from Crypto.Random import get_random_bytes
        key = get_random_bytes(16)
        with open(KEY_FILE, 'wb') as f:
            f.write(key)
        return key

KEY = get_key()

def pad(data):
    return data + b"\0" * (AES.block_size - len(data) % AES.block_size)

def encrypt_message(raw_msg, keyword):
    keyword_hash = hashlib.sha256(keyword.encode()).hexdigest()
    combined_msg = f"{keyword_hash}:{raw_msg}"
    raw = pad(combined_msg.encode())
    cipher = AES.new(KEY, AES.MODE_ECB)
    encrypted = cipher.encrypt(raw)
    return base64.b64encode(encrypted).decode()

def decrypt_message(enc_msg, keyword):
    enc = base64.b64decode(enc_msg)
    cipher = AES.new(KEY, AES.MODE_ECB)
    decrypted = cipher.decrypt(enc).rstrip(b"\0")
    decrypted_str = decrypted.decode()
    try:
        stored_hash, message = decrypted_str.split(":", 1)
    except ValueError:
        return "Invalid data format"
    keyword_hash = hashlib.sha256(keyword.encode()).hexdigest()
    if stored_hash == keyword_hash:
        return message
    else:
        return "Invalid keyword"
