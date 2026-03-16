ALPHABET = {"а":(228, 271), "б":(228, 480), "в":(229, 151), "г":(229, 600), "д":(234, 164), "е":(234, 587), "ж":(235, 19), "з":(235, 732), "и":(236, 39), "й":(236, 712), "к":(237, 297), "л":(237, 454), "м":(238, 175), "н":(238, 576), "о":(240, 309), "п":(240, 442), "р":(243, 87), "с":(243, 664), "т":(247, 266), "у":(247, 485), "ф":(249, 183), "х":(249, 568), "ц":(250, 14), "ч":(250, 737), "ш":(251, 245), "щ":(251, 506), "ъ":(253, 211), "ы":(253, 540), "ь":(256, 121), "э":(256, 630), "ю":(257, 293), "я":(257, 458)}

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
    if is_prime(m):
        new_k = k%(m-1)
        k = new_k

    result = 1
    a %= m
    while k > 0:
        if k % 2 == 1:
            result = mod_mul(result, a, m)
        a = mod_mul(a, a, m)
        k //= 2

    return result


def mod_pow(a, k, m):
    a %= m

    if k >= 0:
        return mod_pow_positive(a, k, m)

    phi = euler(m)

    k = (-k) % phi
    return mod_pow_positive(a, phi - k, m)


def inverted(x, mod):
    return mod_pow(x, -1, mod)

def add_ellyptic_points(x1, y1, x2, y2, mod):
    lmbda = mod_mul((y2-y1)%mod, inverted((x2 - x1)%mod, mod), mod)

    x3 = (mod_mul(lmbda, lmbda, mod) - x1 - x2) % mod

    y3 = (mod_mul(lmbda, (x1-x3)%mod, mod) - y1) % mod

    return x3, y3


def double_ellyptic_point(x, y, a, mod):
    lmbda = mod_mul((3*x*x + a)%mod, inverted((2*y), mod), mod)

    x3 = (mod_mul(lmbda, lmbda, mod) - x - x) % mod

    y3 = (mod_mul(lmbda, (x-x3)%mod, mod) - y) % mod

    return x3, y3

def k_ellyptic_point(k, x, y, a, mod):
    result = double_ellyptic_point(x, y, a, mod)

    for _ in range(k-2):
        result = add_ellyptic_points(*result, x, y, mod)

    return result

def swap_key_value(dict:dict):
    result = {}
    for key in dict.keys():
        result[dict[key]] = key
    
    return result
    
def cipher(word, ks, Pb, g, a, mod):
    letters = []

    for letter in word:
        letters.append(ALPHABET[letter])

    if len(letters) != len(ks):
        print("Количество букв и k не равно")
        return

    result = []

    for i in range(len(letters)):
        Pm = letters[i]
        k = ks[i]
        x = k_ellyptic_point(k, *g, a, mod)
        y = add_ellyptic_points(*Pm, *k_ellyptic_point(k, *Pb, a, mod), mod)
        result.append((x, y))
    
    return result

def decipher(cipher_letters, n, a, mod):
    result = []

    for i in range(len(cipher_letters)):
        letter = cipher_letters[i]
        PmkPb = letter[1]
        kG = letter[0]
        nkG = k_ellyptic_point(n, *kG, a, mod)
        result.append(add_ellyptic_points(*PmkPb, nkG[0], -nkG[1], mod))

    reversed_alphabet = swap_key_value(ALPHABET)
    word = []
    for r in result:
        if not(r in reversed_alphabet.keys()):
            return result
        word.append(reversed_alphabet[r])
    return "".join(word)

ciphered = cipher("симметрия", [11, 17, 18, 19, 16, 6, 12, 8, 2], (179, 275), (0, 1), -1, 751)

print(f"=========================\nЗАДАНИЕ 1:\n=========================\n{ciphered}\n=========================")
print(f"ПРОВЕРКА: {decipher(ciphered, 11, -1, 751)}\n=========================")

deciphered = decipher([((618, 206), (426, 662)), ((72, 254), (67, 667)), ((286, 136), (739, 574)), ((16, 416), (143, 602)), ((618, 206), (313, 203)), ((618, 206), (114, 607)), ((618, 206), (438, 711)), ((188, 93), (573, 168))], 34, -1, 751)

print(f"ЗАДАНИЕ 2:\n=========================\n{deciphered}")
