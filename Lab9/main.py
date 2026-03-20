def aes_encrypt_128(bin_text: str, bin_key: str) -> str:
    # Хардкод S-Box (16x16) для экономии места вместо математической генерации
    S = bytes.fromhex("637c777bf26b6fc53001672bfed7ab76ca82c97dfa5947f0add4a2af9ca472c0b7fd9326363ff7cc34a5e5f171d8311504c723c31896059a071280e2eb27b27509832c1a1b6e5aa0523bd6b329e32f8453d100ed20fcb15b6acbbe394a4c58cfd0efaafb434d338545f9027f503c9fa851a3408f929d38f5bcb6da2110fff3d2cd0c13ec5f974417c4a77e3d645d197360814fdc222a908846eeb814de5e0bdbe0323a0a4906245cc2d3ac629195e479e7c8376d8dd54ea96c56f4ea657aae08ba78252e1ca6b4c6e8dd741f4bbd8b8a703eb5664803f60e613557b986c11d9ee1f8981169d98e949b1e87e9ce5528df8ca1890dbfe6426841992d0fb054bb16")

    b = lambda x: bytearray(int(x[i:i+8], 2) for i in range(0, 128, 8))
    s, K = b(bin_text), b(bin_key)

    # Функция умножения на 2 в конечном поле GF(2^8) с образующим полиномом x^8+x^4+x^3+x+1
    x2 = lambda x: (x << 1) ^ 283 if x & 128 else x << 1

    # Расширение ключа (KeyExpansion)
    R = 1
    for i in range(16, 176, 4):
        t = K[i-4:i]
        if i % 16 == 0:
            t = [S[t[1]], S[t[2]], S[t[3]], S[t[0]]] # сдвиг влево на 1 и прогон через S-box
            t[0] ^= R
            R = x2(R)
        K += bytearray(a ^ b for a, b in zip(K[i-16:i-12], t))
    
    # Первые 16 байт ключа накладываются на открытый текст
    s = bytearray(a ^ b for a, b in zip(s, K[:16])) 

    # 10 раундов шифрования
    for r in range(1, 11):
        # SubBytes & ShiftRows
        s = bytearray(S[x] for x in s)
        s = bytearray([s[0], s[5], s[10], s[15], s[4], s[9], s[14], s[3], s[8], s[13], s[2], s[7], s[12], s[1], s[6], s[11]])

        # MixColumns (пропускается в финальном раунде)
        if r < 10:
            for i in range(0, 16, 4):
                c = s[i:i+4]
                s[i]   = x2(c[0]) ^ x2(c[1]) ^ c[1] ^ c[2] ^ c[3]
                s[i+1] = c[0] ^ x2(c[1]) ^ x2(c[2]) ^ c[2] ^ c[3]
                s[i+2] = c[0] ^ c[1] ^ x2(c[2]) ^ x2(c[3]) ^ c[3]
                s[i+3] = x2(c[0]) ^ c[0] ^ c[1] ^ c[2] ^ x2(c[3])

        # AddRoundKey
        s = bytearray(a ^ b for a, b in zip(s, K[r*16:(r+1)*16]))
        print(f"Шифртекст после раунда {r}: {''.join(f'{x:08b}' for x in s)}")

    # Возврат результата в виде 128-битной строки '0' и '1'
    return ''.join(f'{x:08b}' for x in s)


plaintext = "0" * 128 
key = "0" * 128 

ciphertext = aes_encrypt_128(plaintext, key)
print(f"Шифртекст: {ciphertext}")
print(f"Шифртекст в 16-ой системе: {hex(int(ciphertext, 2))[2:]}")