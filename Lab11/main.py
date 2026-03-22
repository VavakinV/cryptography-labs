from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Побайтовый XOR двух строк
def xor_bytes(b1: bytes, b2: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(b1, b2))

# Блочное шифрование одного 16-байтового блока
def encrypt_block_aes(key: bytes, plaintext: bytes) -> bytes:
    cipher = Cipher(algorithms.AES(key), modes.ECB(), backend=default_backend())
    encryptor = cipher.encryptor()
    return encryptor.update(plaintext) + encryptor.finalize()

# Хэш-функция по схеме Дэвиса-Мейера на основе AES-128
def davies_meyer_hash(message: bytes) -> bytes:
    block_size = 16  # Для AES-128 размер блока и размер ключа совпадают (16 байт)
    
    # Дополнение сообщения, чтобы длина сообщения была кратна размеру блока
    pad_len = block_size - (len(message) % block_size)
    padded_message = message + bytes([pad_len] * pad_len)
    
    # Инициализационный вектор H0
    h = b'\x00' * block_size 
    
    # Основной цикл хэширования
    for i in range(0, len(padded_message), block_size):
        # Очередной блок сообщения выступает в роли ключа
        m_i = padded_message[i : i + block_size]
        
        # Текущий хэш шифруется с использованием текущего блока как ключа
        encrypted_h = encrypt_block_aes(key=m_i, plaintext=h)
        
        # Схема Дэвиса-Мейера (XOR результата шифрования с предыдущим состоянием хэша)
        h = xor_bytes(encrypted_h, h)
        
    return h

if __name__ == "__main__":
    text1 = "Hello, World!".encode('utf-8')
    text2 = "Hello, World?".encode('utf-8')
    
    hash1 = davies_meyer_hash(text1)
    hash2 = davies_meyer_hash(text2)
    
    print(f"Хэш для '{text1.decode()}': {hash1.hex()}")
    print(f"Хэш для '{text2.decode()}': {hash2.hex()}")