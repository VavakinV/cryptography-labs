import math
import time

# 1. Реализация ЛРРС
class LFSR:
    def __init__(self, polynomial_taps, seed):
        """
        polynomial_taps: степени x, где коэффициенты многочлена равны 1.
        seed: начальное заполнение регистра.
        """
        self.taps = polynomial_taps
        self.degree = max(polynomial_taps) 
        self.state = seed & ((1 << self.degree) - 1)
        if self.state == 0:
            self.state = 1 # Нулевое состояние недопустимо для ЛРРС

    def next_bit(self):
        feedback = 0
        for tap in self.taps:
            # Сложение по модулю 2 элементов, соответствующих степеням многочлена
            feedback ^= (self.state >> (self.degree - tap)) & 1
        
        out_bit = self.state & 1
        # Сдвиг регистра и вставка нового бита обратной связи
        self.state = ((self.state >> 1) | (feedback << (self.degree - 1)))
        return out_bit

# 2. Нелинейный усложнитель (на базе LFSR)
class GeffeGenerator:
    def __init__(self, seed1, seed2, seed3):
        # 3 регистра с примитивными многочленами
        self.l1 = LFSR([10, 3], seed1)
        self.l2 = LFSR([8, 4, 3, 2], seed2)
        self.l3 = LFSR([12, 6, 4, 1], seed3)

    def next_bit(self):
        x1, x2, x3 = self.l1.next_bit(), self.l2.next_bit(), self.l3.next_bit()
        # Нелинейная функция: f = (x1 & x2) ^ ((1 ^ x1) & x3)
        return (x1 & x2) ^ ((1 ^ x1) & x3)

# 3. Вихрь Мерсенна
class MersenneTwister:
    def __init__(self, seed):
        self.mt = [0] * 624
        self.index = 624
        self.mt[0] = seed
        for i in range(1, 624):
            self.mt[i] = (1812433253 * (self.mt[i - 1] ^ (self.mt[i - 1] >> 30)) + i) & 0xffffffff

    def next_bit(self):
        # если доходим до конца массива то закручиваем
        if self.index >= 624: self._twist()
        y = self.mt[self.index]
        # закалка числа несколькими сдвигами и XORами
        y ^= (y >> 11); y ^= ((y << 7) & 0x9d2c5680)
        y ^= ((y << 15) & 0xefc60000); y ^= (y >> 18)
        self.index += 1
        return y & 1

    def _twist(self):
        # закручивание массива
        for i in range(624):
            y = (self.mt[i] & 0x80000000) + (self.mt[(i + 1) % 624] & 0x7fffffff)
            self.mt[i] = self.mt[(i + 397) % 624] ^ (y >> 1)
            if y % 2 != 0: self.mt[i] ^= 0x9908b0df
        self.index = 0

# 4. Тесты NIST
def nist_test_4(seq):
    # Тест на длинные последовательности единиц
    # Разделяет на блоки по 8 бит 
    # и считает отклонение частот последовательностей единиц длиной 1, 2, 3, 4
    # от идеальных рассчитанных значений
    n = len(seq)
    if n < 128: return 0.0
    M, pi = 8, [0.2148, 0.3672, 0.2305, 0.1875]
    v = [0]*4
    for i in range(n // M):
        block = "".join(map(str, seq[i*M:(i+1)*M]))
        max_run = max(len(s) for s in block.split('0'))
        if max_run <= 1: v[0] += 1
        elif max_run == 2: v[1] += 1
        elif max_run == 3: v[2] += 1
        else: v[3] += 1
    chi2 = sum(((v[i] - (n/M) * pi[i])**2) / ((n/M) * pi[i]) for i in range(4))
    return math.exp(-chi2 / 2)

def nist_test_8(seq):
    # Тест на совпадение перекрывающихся шаблонов
    # Выбирается шаблон и подсчитывается количество его повторений в коде
    # Затем частота появлений шаблонов сравнивается с частотой 
    # в идеальной случайной последовательности
    n = len(seq)
    pattern = [1,1,1,1,1,1,1,1,1]
    m = len(pattern)
    matches = sum(1 for i in range(n - m + 1) if seq[i:i+m] == pattern)
    expected = (n - m + 1) / (2**m)
    z = (matches - expected) / math.sqrt(expected or 1)
    return math.erfc(abs(z) / math.sqrt(2))

def nist_test_9(seq):
    # Универсальный статистический тест Маурера (на возможность сжатия)
    # Измеряется расстояние между одинаковыми блоками бит
    # Суммируются логарифмы этих расстояний
    # Если расстояния короткие, то блоки повторяются часто и предсказуемо
    # Для проверки сравнивается с эталонным значением энтропии для n-битных блоков
    n = len(seq)
    
    # Таблица параметров: L, Q, ожидаемое значение (E), дисперсия (V)
    if n >= 10000:
        L, Q = 6, 640
        expected_e, expected_v = 5.217, 2.954
    elif n >= 1000:
        L, Q = 4, 64
        expected_e, expected_v = 3.301, 2.358
    elif n >= 100:
        L, Q = 2, 10
        expected_e, expected_v = 1.537, 1.338
    else:
        return 0.0
    
    table = {}
    for i in range(Q):
        block = int("".join(map(str, seq[i*L : (i+1)*L])), 2)
        table[block] = i + 1

    sum_log = 0.0
    K = (n // L) - Q
    
    if K <= 0: return 0.0

    for i in range(Q, Q + K):
        block = int("".join(map(str, seq[i*L : (i+1)*L])), 2)
        if block in table:
            distance = (i + 1) - table[block]
            sum_log += math.log2(distance)
        else:
            sum_log += math.log2(i + 1)
        
        table[block] = i + 1

    fn = sum_log / K
    sigma = math.sqrt(expected_v / K)

    z = (fn - expected_e) / (math.sqrt(2) * sigma)
    p_value = math.erfc(abs(z))
    
    return p_value

def print_sample_sequences(generators, length=30, seed=42):
    print(f"\nПримеры первых {length} бит для каждого метода (seed={seed}):")
    print("-" * 60)
    for name, g_func in generators.items():
        gen = g_func(seed)
        sample = "".join(str(gen.next_bit()) for _ in range(length))
        print(f"{name:<10} | {sample}")
    print("-" * 60 + "\n")

def main():
    generators = {
        "LFSR-10": lambda s: LFSR([10, 3], s),
        "LFSR-8":  lambda s: LFSR([8, 4, 3, 2], s),
        "LFSR-12": lambda s: LFSR([12, 6, 4, 1], s),
        "Geffe":   lambda s: GeffeGenerator(s, s+1, s+2),
        "Mersenne":lambda s: MersenneTwister(s)
    }

    print_sample_sequences(generators)

    lengths = [100, 1000, 10000]
    seeds = [7, 13, 21, 42, 77]

    header = (f"{'Gen':<10} | {'Len':<5} | "
              f"{'T4(P)':<7} | {'T4 Time':<8} | "
              f"{'T8(P)':<7} | {'T8 Time':<8} | "
              f"{'T9(P)':<7} | {'T9 Time':<8}")
    print(header)
    print("-" * len(header))

    for name, g_func in generators.items():
        for length in lengths:
            p4_sum, p8_sum, p9_sum = 0, 0, 0
            t4_total, t8_total, t9_total = 0, 0, 0
            
            for s in seeds:
                gen = g_func(s)
                psp = [gen.next_bit() for _ in range(length)]
                
                # Замер времени для Теста 4
                start = time.perf_counter()
                p4_sum += nist_test_4(psp)
                t4_total += (time.perf_counter() - start)
                
                # Замер времени для Теста 8
                start = time.perf_counter()
                p8_sum += nist_test_8(psp)
                t8_total += (time.perf_counter() - start)
                
                # Замер времени для Теста 9
                start = time.perf_counter()
                res9 = nist_test_9(psp)
                p9_sum += res9
                t9_total += (time.perf_counter() - start)

            # Вычисляем средние значения (деление на количество seed = 5)
            num_seeds = len(seeds)
            print(f"{name:<10} | {length:<5} | "
                  f"{p4_sum/num_seeds:<7.4f} | {t4_total/num_seeds:<8.6f} | "
                  f"{p8_sum/num_seeds:<7.4f} | {t8_total/num_seeds:<8.6f} | "
                  f"{p9_sum/num_seeds:<7.4f} | {t9_total/num_seeds:<8.6f}")

if __name__ == "__main__":
    main()