import math

def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

def euler_phi(n):
    res = n
    p = 2
    while p * p <= n:
        if n % p == 0:
            while n % p == 0:
                n //= p
            res -= res // p
        p += 1
    if n > 1:
        res -= res // n
    return res

# Проверка, представимо ли число в виде a^b
def is_perfect_power(n):
    for b in range(2, int(math.log2(n)) + 2):
        a = round(n ** (1.0 / b))
        if a ** b == n:
            return True
    return False

# Умножение многочленов по модулю (x^r - 1, n)
def poly_mul(p1, p2, r, n):
    res = [0] * r
    for i in range(r):
        if p1[i] == 0:
            continue
        for j in range(r):
            if p2[j] == 0:
                continue
            idx = (i + j) % r
            res[idx] = (res[idx] + p1[i] * p2[j]) % n
    return res

# Возведение в степень по модулю (x^r - 1, n)
def poly_pow(poly, power, r, n):
    res = [0] * r
    res[0] = 1
    base = poly[:]
    while power > 0:
        if power % 2 == 1:
            res = poly_mul(res, base, r, n)
        base = poly_mul(base, base, r, n)
        power //= 2
    return res

def aks_is_prime(n):
    if n <= 1: return False
    
    # Шаг 1. Если n = a^b для a > 1 и b > 1, вернуть "составное"
    if is_perfect_power(n):
        return False
        
    # Шаг 2. Найдем наименьшее r, такое что o_r(n) > (log2(n))^2
    r = 2
    log2_n_sq = math.log2(n) ** 2
    while True:
        if gcd(n, r) == 1:
            k = 1
            res = n % r
            while res != 1:
                res = (res * n) % r
                k += 1
            if k > log2_n_sq:
                break
        r += 1
        
    # Шаг 3. Если 1 < НОД(a, n) < n для некоторого a <= r, вернуть "составное"
    for a in range(2, r + 1):
        if 1 < gcd(a, n) < n:
            return False
            
    # Шаг 4. Если n <= r, вернуть "простое"
    if n <= r:
        return True
        
    # Шаг 5. Проверка полиномиального сравнения (x + a)^n = x^n + a (mod x^r - 1, n)
    limit = int(math.sqrt(euler_phi(r)) * math.log2(n))
    for a in range(1, limit + 1):
        poly = [0] * r
        poly[1] = 1
        poly[0] = a % n
        
        left_side = poly_pow(poly, n, r, n)

        right_side = [0] * r
        right_side[n % r] = 1
        right_side[0] = (right_side[0] + a) % n

        for i in range(r):
            if left_side[i] != right_side[i]:
                return False
                
    # Шаг 6. Иначе вернуть "простое"
    return True

def standard_is_prime(n):
    if n <= 1: return False
    if n <= 3: return True
    if n % 2 == 0 or n % 3 == 0: return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True

def main():
    limit = 10000
    filename = "primes.txt"

    with open(filename, "w", encoding="utf-8") as file:
        file.write("Число | Совпадение (AKS == Standard)\n")
        file.write("-" * 40 + "\n")
        
        for n in range(2, limit + 1):
            is_prime_aks = aks_is_prime(n)
            
            if is_prime_aks:
                is_prime_std = standard_is_prime(n)
                match_result = "true" if is_prime_aks == is_prime_std else "false"

                file.write(f"{n} {match_result}\n")

            if n % 100 == 0:
                print(f"Обработано чисел: {n} из {limit}")

if __name__ == "__main__":
    main()