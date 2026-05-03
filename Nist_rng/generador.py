import os
import math
import struct
import numpy as np
from scipy import special

#  CHACHA20

MASK32 = 0xFFFFFFFF  # máscara para aritmética de 32 bits sin signo


def rotl32(v: int, n: int) -> int:
    """Rotación circular a la izquierda de 32 bits."""
    return ((v << n) | (v >> (32 - n))) & MASK32


def quarter_round(state: list, a: int, b: int, c: int, d: int):
    """
    Operación quarter round sobre cuatro palabras del estado.
    Mezcla no lineal que garantiza difusión y confusión.
    """
    state[a] = (state[a] + state[b]) & MASK32
    state[d] ^= state[a]
    state[d] = rotl32(state[d], 16)

    state[c] = (state[c] + state[d]) & MASK32
    state[b] ^= state[c]
    state[b] = rotl32(state[b], 12)

    state[a] = (state[a] + state[b]) & MASK32
    state[d] ^= state[a]
    state[d] = rotl32(state[d], 8)

    state[c] = (state[c] + state[d]) & MASK32
    state[b] ^= state[c]
    state[b] = rotl32(state[b], 7)


def chacha20_block(key: bytes, counter: int, nonce: bytes) -> bytes:
    """
    Genera un bloque de 64 bytes (512 bits) de keystream.

    Args:
        key:     32 bytes de clave secreta
        counter: número de bloque (0, 1, 2, ...)
        nonce:   12 bytes de valor único por sesión

    Returns:
        64 bytes de pseudoaleatoriedad
    """
    # Constantes mágicas: ASCII de "expand 32-byte k"
    CONSTANTS = [0x61707865, 0x3320646e, 0x79622d32, 0x6b206574]

    # Desempaquetar clave (8 palabras de 32 bits, little-endian)
    key_words = list(struct.unpack('<8I', key))

    # Desempaquetar nonce (3 palabras de 32 bits, little-endian)
    nonce_words = list(struct.unpack('<3I', nonce))

    # Estado inicial de 16 palabras:
    # [constantes (4)] [clave (8)] [contador (1)] [nonce (3)]
    state = (
        CONSTANTS +
        key_words +
        [counter & MASK32] +
        nonce_words
    )

    working = state[:]  # copia de trabajo

    # 20 rondas = 10 dobles rondas
    for _ in range(10):
        # Ronda de columnas
        quarter_round(working, 0, 4,  8, 12)
        quarter_round(working, 1, 5,  9, 13)
        quarter_round(working, 2, 6, 10, 14)
        quarter_round(working, 3, 7, 11, 15)
        # Ronda de diagonales
        quarter_round(working, 0, 5, 10, 15)
        quarter_round(working, 1, 6, 11, 12)
        quarter_round(working, 2, 7,  8, 13)
        quarter_round(working, 3, 4,  9, 14)

    # Suma final con el estado original (evita inversión del cipher)
    output = [(working[i] + state[i]) & MASK32 for i in range(16)]

    return struct.pack('<16I', *output)


class ChaCha20RNG:
    """
    Generador de números pseudoaleatorios basado en ChaCha20.
    Genera bloques de 64 bytes incrementando el contador en cada bloque.
    """

    def __init__(self, key: bytes = None, nonce: bytes = None):
        """
        Args:
            key:   32 bytes de clave (si None, se obtiene de os.urandom)
            nonce: 12 bytes de nonce (si None, se obtiene de os.urandom)
        """
        self.key     = key   if key   else os.urandom(32)
        self.nonce   = nonce if nonce else os.urandom(12)
        self.counter = 0
        self._buffer = b''   # bytes pendientes del último bloque

        print(f"  Clave  (hex): {self.key.hex()}")
        print(f"  Nonce  (hex): {self.nonce.hex()}")

    def _next_block(self) -> bytes:
        """Genera el siguiente bloque de 64 bytes y avanza el contador."""
        block = chacha20_block(self.key, self.counter, self.nonce)
        self.counter += 1
        return block

    def get_bytes(self, n: int) -> bytes:
        """Devuelve n bytes de keystream."""
        result = b''
        while len(result) < n:
            if not self._buffer:
                self._buffer = self._next_block()
            take = min(n - len(result), len(self._buffer))
            result     += self._buffer[:take]
            self._buffer = self._buffer[take:]
        return result

    def get_bits(self, n: int) -> np.ndarray:
        """Devuelve n bits como array numpy de 0s y 1s."""
        n_bytes = (n + 7) // 8
        raw = self.get_bytes(n_bytes)
        bits = np.unpackbits(np.frombuffer(raw, dtype=np.uint8))
        return bits[:n]
