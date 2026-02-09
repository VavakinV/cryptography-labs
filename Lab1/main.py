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
        return (n-1, set([n]))
    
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
    return (int(n), multipliers)


def find_primitive_roots(p: int, verbose = True):
    phi_p = euler(p)[0]
    if verbose: print(f"phi({p}): {phi_p}")

    n_roots, mults = euler(phi_p)
    if verbose: print(f"Количество первообразных корней: {n_roots}\nПростые множители {phi_p}: {mults}")

    if verbose: print("=== ПОИСК КОРНЕЙ ===")
    a = 1
    found_roots = 0
    roots = set()
    while found_roots < n_roots and a < p:
        a += 1
        if verbose: print(f"Проверка корня a = {a}")
        is_root = True
        for mult in mults:
            modulo = (a**int(phi_p/mult)) % p
            if verbose: print(f"{a}^{int(phi_p/mult)} = {modulo} mod {p}")
            if modulo == 1:
                is_root = False
                if verbose: print(f"{a} - НЕ КОРЕНЬ")
                break
        if is_root:
            found_roots += 1
            roots.add(a)
            if verbose: print(f"{a} - КОРЕНЬ")
    
    if verbose: print("=== ПОИСК ЗАВЕРШЁН ===")
    
    if found_roots != n_roots:
        raise Exception("Первообразные корни не существуют")
    
    if verbose: print(f"Найденные корни: {list(roots)}")
    return list(roots)

p = int(input("Введите модуль: "))
find_primitive_roots(p)

