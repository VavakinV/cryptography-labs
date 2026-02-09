def is_prime(n: int):
    if n < 2:
        return False
    if n % 2 == 0:
        return False
    
    for d in range(2, min(int(n**0.5)+1, n)):
        if n%d == 0:
            return False
    
    return True

def euler(n: int):
    if is_prime(n):
        return n-1
    
    x = n
    multipliers = set()
    while not(is_prime(x)) and (x != 1):
        for d in range(2, min(int(x**0.5)+1, x)):
            if x%d == 0:
                multipliers.add(d)
                x //= d
                break
    if x != 1:
        multipliers.add(x)

    
    numerators = [k - 1 for k in multipliers]
    denominators = [k for k in multipliers]

    for num in numerators:
        n *= num
    for den in denominators:
        n /= den
    return int(n)


def mod_add(a, b, m):
    return (a % m + b % m) % m


def mod_mul(a, b, m):
    a %= m
    b %= m
    res = 0
    while b > 0:
        if b % 2 == 1:
            res = mod_add(res, a, m)
        a = mod_add(a, a, m)
        b //= 2
    return res


def mod_pow_positive(a, k, m):
    print(f"Положительная степень {k}:")
    if is_prime(m):
        new_k = k%(m-1)
        if k != new_k:
            print("Простой модуль, применяем малую теорему Ферма")
            print(f"Степень {k} эквивалентна по модулю степени {new_k}")
        k = new_k

    result = 1
    a %= m

    while k > 0:
        a_prev = a
        k_prev = k
        prev_result = result
        if k % 2 == 1:
            result = mod_mul(result, a, m)
        a = mod_mul(a, a, m)
        k //= 2
        print(f"{prev_result} * {a_prev} ^ {k_prev} (mod {m}) ≡ {result}{" * " + str(a) + "^" + str(k) if k != 0 else ""} (mod {m})")

    return result


def mod_pow(a, k, m):
    a %= m

    if k >= 0:
        return mod_pow_positive(a, k, m)

    print(f"Отрицательная степень {k}, применяем теорему Эйлера")
    phi = euler(m)
    print(f"phi({m}) = {phi}")
    print(f"{a}^({k}) эквивалентно по модулю {a}^({phi - (-k%phi)})")

    k = (-k) % phi
    return mod_pow_positive(a, phi - k, m)

a = int(input("Введите a (число): "))
k = int(input("Введите k (степень): "))
m = int(input("Введите m (модуль): "))

print(f"Ответ: {mod_pow(a, k, m)}")