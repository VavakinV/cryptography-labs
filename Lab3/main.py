import sys

def parse_binstr(s):
    s = s.strip()
    if not s:
        raise ValueError("Пустая строка.")
    if any(c not in "01" for c in s):
        raise ValueError("Строка должна содержать только символы '0' и '1'.")
    # перевод: s[0] -> старшая степень (len-1), s[-1] -> степень 0
    n = 0
    L = len(s)
    for i, ch in enumerate(s):
        if ch == '1':
            deg = L - 1 - i
            n |= (1 << deg)
    return n

def int_to_binstr(n, width=None):
    if n == 0:
        return "0" if not width else "0" * width
    bits = []
    while n:
        bits.append('1' if (n & 1) else '0')
        n >>= 1
    s = ''.join(reversed(bits))
    if width:
        if len(s) > width:
            return s
        return s.rjust(width, '0')
    return s

def poly_deg(p):
    if p == 0:
        return -1
    d = p.bit_length() - 1
    return d

def poly_add(a, b):
    return a ^ b

def poly_mul(a, b):
    res = 0
    while b:
        if b & 1:
            res ^= a
        a <<= 1
        b >>= 1
    return res

def poly_divmod(a, b):
    if b == 0:
        raise ZeroDivisionError("Деление на нулевой полином.")
    da = poly_deg(a)
    db = poly_deg(b)
    if da < db:
        return (0, a)
    q = 0
    r = a
    while poly_deg(r) >= db:
        shift = poly_deg(r) - db
        q ^= (1 << shift)
        r ^= (b << shift)
    return (q, r)

def poly_gcd(a, b):
    if a == 0:
        return b
    if b == 0:
        return a
    while b:
        _, r = poly_divmod(a, b)
        a, b = b, r
    return a

def gf_mul(a, b, mod_poly):
    prod = poly_mul(a, b)
    _, rem = poly_divmod(prod, mod_poly)
    return rem

def gf_pow(a, exponent, mod_poly):
    if exponent < 0:
        raise ValueError("Отрицательные степени не поддерживаются в этой реализации.")
    result = 1
    base = a
    e = exponent
    while e:
        if e & 1:
            result = gf_mul(result, base, mod_poly)
        base = gf_mul(base, base, mod_poly)
        e >>= 1
    return result

def validate_field_element_str(s, m):
    s = s.strip()
    if not s:
        raise ValueError("Пустая строка.")
    if any(c not in '01' for c in s):
        raise ValueError("Строка должна содержать только '0' и '1'.")
    if len(s) > m:
        raise ValueError(f"Длина элемента ({len(s)}) превышает размер поля m={m}.")
    # Дополняем слева нулями до m
    s_padded = s.rjust(m, '0')
    return parse_binstr(s_padded)

def input_poly(prompt):
    s = input(prompt).strip()
    try:
        n = parse_binstr(s)
        return n, s
    except ValueError as e:
        print("Ошибка ввода:", e)
        return None, None

def input_field_elem(prompt, m):
    s = input(prompt).strip()
    try:
        n = validate_field_element_str(s, m)
        return n, s.rjust(m, '0')
    except ValueError as e:
        print("Ошибка ввода:", e)
        return None, None

def print_poly_as_binary(n):
    return int_to_binstr(n)

def print_field_elem(n, m):
    return int_to_binstr(n, width=m)

def multiplication_table(mod_poly, m):
    size = 1 << m
    if size > 256:
        ans = input(f"Таблица имеет размер {size}x{size} (>256). Продолжить вывод? (y/n): ").strip().lower()
        if ans != 'y':
            print("Отмена вывода таблицы.")
            return
    elems = [int_to_binstr(i, width=m) for i in range(size)]
    print(" " * (m+1), end="")
    for h in elems:
        print(f"{h} ", end="")
    print()
    for i in range(size):
        row_label = elems[i]
        print(f"{row_label} ", end="")
        for j in range(size):
            p = gf_mul(i, j, mod_poly)
            print(f"{int_to_binstr(p, width=m)} ", end="")
        print()

def show_menu():
    print("\nВыберите операцию:")
    print("1) Сложение (векторное XOR) двух полиномов/элементов")
    print("2) Умножение в поле GF(2^m) (умножаем и редуцируем по образующему)")
    print("3) Деление полиномов (a / b) в GF(2)[x] — выводятся частное и остаток")
    print("4) НОД двух полиномов (в GF(2)[x])")
    print("5) Возведение в степень (элемент поля ^ степень)")
    print("6) Таблица умножения для поля GF(2^m)")
    print("0) Выход")

def main():
    print("=== Интерактивный калькулятор в поле Галуа GF(2^m) ===")
    while True:
        gen_str = input("Введите образующий многочлен в бинарном виде (напр. '11001' для x^4+x^3+1): ").strip()
        try:
            gen = parse_binstr(gen_str)
        except ValueError as e:
            print("Ошибка:", e)
            continue
        if gen == 0:
            print("Образующий полином не может быть нулём.")
            continue
        if gen_str[0] != '1':
            print("Образующий многочлен должен быть приведённым (старший коэффициент = 1).")
            continue
        m = len(gen_str) - 1
        if m <= 0:
            print("Степень образующего должна быть >= 1.")
            continue
        print(f"Образующий принят: {gen_str} (степень {m}). Поле GF(2^{m}). Элементы — бинарные строки длины {m}.")
        break

    while True:
        show_menu()
        choice = input("Ваш выбор: ").strip()
        if choice == '0':
            print("Выход.")
            break
        elif choice == '1':
            print("Сложение (XOR). Введите два полинома/элемента (будут разобраны как произвольные бинарные строки).")
            a, sa = input_poly("Первый полином (bin): ")
            if a is None: continue
            b, sb = input_poly("Второй полином (bin): ")
            if b is None: continue
            res = poly_add(a, b)
            print(f"Результат (в бинарном представлении): {int_to_binstr(res)}")
        elif choice == '2':
            print(f"Умножение в поле GF(2^{m}). Введите два элемента длины ≤ {m} (будут дополнены слева нулями).")
            a, sa = input_field_elem("Первый элемент (bin): ", m)
            if a is None: continue
            b, sb = input_field_elem("Второй элемент (bin): ", m)
            if b is None: continue
            prod = gf_mul(a, b, gen)
            print(f"{sa} * {sb} = {print_field_elem(prod, m)} (в GF(2^{m}), редукция по {gen_str})")
        elif choice == '3':
            print("Деление полиномов a / b в GF(2)[x]. Ввод полиномов в бинарной форме (любой длины).")
            a, sa = input_poly("Дивиденд a (bin): ")
            if a is None: continue
            b, sb = input_poly("Делитель b (bin): ")
            if b is None: continue
            if b == 0:
                print("Ошибка: деление на нулевой полином.")
                continue
            if poly_deg(a) < poly_deg(b):
                print("Ошибка: степень первого полинома меньше степени второго; деление не выполняется (по условию).")
                continue
            q, r = poly_divmod(a, b)
            print(f"Частное q = {int_to_binstr(q)}")
            print(f"Остаток r = {int_to_binstr(r)}")
        elif choice == '4':
            print("Нахождение НОД (в GF(2)[x]). Введите два полинома (бинарные строки).")
            a, sa = input_poly("Первый полином (bin): ")
            if a is None: continue
            b, sb = input_poly("Второй полином (bin): ")
            if b is None: continue
            g = poly_gcd(a, b)
            print(f"НОД = {int_to_binstr(g)}")
        elif choice == '5':
            print(f"Возведение в степень в поле GF(2^{m}). Введите элемент (≤{m} бит) и неотрицательную целую степень.")
            a, sa = input_field_elem("Элемент (bin): ", m)
            if a is None: continue
            exp_s = input("Степень (целое неотрицательное): ").strip()
            if not exp_s.isdigit():
                print("Ошибка: степень должна быть неотрицательным целым числом.")
                continue
            exp = int(exp_s)
            res = gf_pow(a, exp, gen)
            print(f"{sa}^{exp} = {print_field_elem(res, m)} в GF(2^{m})")
        elif choice == '6':
            print(f"Вывод таблицы умножения для GF(2^{m}) (элементы: 0..{(1<<m)-1} в бинарном формате длины {m}).")
            multiplication_table(gen, m)
        else:
            print("Неверный выбор. Попробуйте снова.")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\nПрервано пользователем. Выход.")
        sys.exit(0)