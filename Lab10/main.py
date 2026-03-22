import random

# Расширенный алгоритм Евклида
def egcd(a, b):
    if a == 0: return b, 0, 1
    g, y, x = egcd(b % a, a)
    return g, x - (b // a) * y, y

# Генерация простых чисел p = 3 mod 4
def get_prime(bits=128):
    while True:
        p = random.getrandbits(bits)
        # Тест Ферма по 3 основаниям (вероятностный)
        if p % 4 == 3 and pow(2, p - 1, p) == 1 and pow(3, p - 1, p) == 1 and pow(5, p - 1, p): 
            return p

def generate_keys():
    p, q = get_prime(), get_prime()
    n = p * q
    with open("Lab10/private_key.txt", "w") as f:
        f.write(f"{p}\n{q}")
    return n, p, q

def encrypt(m_text, n):
    m_int = int.from_bytes((m_text + "||pad").encode(), 'big')
    return pow(m_int, 2, n)

def decrypt(c, p, q):
    n = p * q
    mp = pow(c, (p + 1) // 4, p)
    mq = pow(c, (q + 1) // 4, q)
    _, yp, yq = egcd(p, q)
    
    # Поиск 4 корней с помощью китайской теоремы об остатках
    r1 = (yp * p * mq + yq * q * mp) % n
    r2 = n - r1
    r3 = (yp * p * mq - yq * q * mp) % n
    r4 = n - r3
    
    # Поиск текста с меткой '||pad'
    for r in (r1, r2, r3, r4):
        try:
            text = r.to_bytes((r.bit_length() + 7) // 8, 'big').decode()
            if text.endswith("||pad"):
                return text[:-5]
        except:
            continue
    return "Не удалось найти исходное сообщение."

if __name__ == "__main__":
    print("Генерация ключей...")
    n, p, q = generate_keys()
    
    print(f"Открытый ключ (n): {n}")
    print("Закрытый ключ (p, q) записан в файл.\n")
    
    message = input("Введите сообщение для шифрования: ")
    
    ciphertext = encrypt(message, n)
    print(f"\nЗашифрованное сообщение: {ciphertext}")

    decrypted_message = decrypt(ciphertext, p, q)
    print(f"Расшифрованное сообщение: {decrypted_message}")