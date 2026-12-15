"""Pure-Python RFC 8032 Ed25519 digital signatures (zero external dependencies).

Provides byte-for-byte RFC 8032 Ed25519 signing, verification, and small-order
weak-point rejection matching `open-worlds/multiverse/ed25519.py` so Glion
simulation worlds can interoperate natively with the `open-worlds` multiverse
without any external cryptography libraries.
"""
from __future__ import annotations

import hashlib
from typing import Optional, Tuple

# Curve25519 / Edwards25519 parameters (RFC 8032 Section 5.1)
_P = (1 << 255) - 19
_L = (1 << 252) + 27742317777372353535851937790883648493
_D = (-121665 * pow(121666, _P - 2, _P)) % _P
_I = pow(2, (_P - 1) // 4, _P)

_BY = (4 * pow(5, _P - 2, _P)) % _P


def _recover_x(y: int, sign: int) -> Optional[int]:
    if y >= _P:
        return None
    y2 = (y * y) % _P
    u = (y2 - 1) % _P
    v = (_D * y2 + 1) % _P
    v3 = (v * v * v) % _P
    v7 = (v3 * v3 * v) % _P
    x = (u * v3 * pow(u * v7 % _P, (_P - 5) // 8, _P)) % _P
    vx2 = (v * x * x) % _P
    if vx2 == u:
        pass
    elif vx2 == (-u) % _P:
        x = (x * _I) % _P
    else:
        return None
    if x == 0 and sign == 1:
        return None
    if (x & 1) != sign:
        x = _P - x
    return x


_BX = _recover_x(_BY, 0)
assert _BX is not None

# Extended twisted Edwards coordinates: (X, Y, Z, T) where x = X/Z, y = Y/Z, xy = T/Z
Point = Tuple[int, int, int, int]
_NEUTRAL: Point = (0, 1, 1, 0)
_BASE: Point = (_BX, _BY, 1, (_BX * _BY) % _P)


def _point_add(p1: Point, p2: Point) -> Point:
    x1, y1, z1, t1 = p1
    x2, y2, z2, t2 = p2
    a = ((y1 - x1) * (y2 - x2)) % _P
    b = ((y1 + x1) * (y2 + x2)) % _P
    c = (t1 * 2 * _D * t2) % _P
    d = (z1 * 2 * z2) % _P
    e = (b - a) % _P
    f = (d - c) % _P
    g = (d + c) % _P
    h = (b + a) % _P
    return ((e * f) % _P, (g * h) % _P, (f * g) % _P, (e * h) % _P)


def _point_double(p: Point) -> Point:
    x1, y1, z1, _ = p
    a = (x1 * x1) % _P
    b = (y1 * y1) % _P
    c = (2 * z1 * z1) % _P
    h = (a + b) % _P
    e = (h - ((x1 + y1) * (x1 + y1)) % _P) % _P
    g = (a - b) % _P
    f = (c + g) % _P
    return ((e * f) % _P, (g * h) % _P, (f * g) % _P, (e * h) % _P)


def _scalar_mult(s: int, pt: Point) -> Point:
    res = _NEUTRAL
    cur = pt
    k = s
    while k > 0:
        if k & 1:
            res = _point_add(res, cur)
        cur = _point_double(cur)
        k >>= 1
    return res


def _point_encode(pt: Point) -> bytes:
    x, y, z, _ = pt
    zi = pow(z, _P - 2, _P)
    ax = (x * zi) % _P
    ay = (y * zi) % _P
    enc = ay | ((ax & 1) << 255)
    return enc.to_bytes(32, "little")


def _point_decode(raw: bytes) -> Optional[Point]:
    if type(raw) is not bytes or len(raw) != 32:
        return None
    val = int.from_bytes(raw, "little")
    sign = (val >> 255) & 1
    y = val & ((1 << 255) - 1)
    x = _recover_x(y, sign)
    if x is None:
        return None
    return (x, y, 1, (x * y) % _P)


def _is_neutral(pt: Point) -> bool:
    x, y, z, _ = pt
    return (x % _P) == 0 and ((y - z) % _P) == 0


def _clamp_scalar(h_prefix: bytes) -> int:
    ba = bytearray(h_prefix)
    ba[0] &= 248
    ba[31] &= 127
    ba[31] |= 64
    return int.from_bytes(ba, "little")


def public_key_problem(pub: bytes) -> str:
    """Return '' if `pub` is a valid prime-order-bearing Ed25519 public key, else reason.

    Rejects invalid encodings and all 8 small-order (torsion) points where 8*A == O.
    """
    if type(pub) is not bytes or len(pub) != 32:
        return "public key must be 32 bytes"
    pt = _point_decode(pub)
    if pt is None:
        return "public key does not decode to a point on Ed25519"
    # Reject the 8 small-order weak points (cofactor 8 torsion subgroup)
    pt8 = _point_double(_point_double(_point_double(pt)))
    if _is_neutral(pt8):
        return "public key is a weak small-order torsion point"
    return ""


def public_key(secret: bytes) -> bytes:
    """Derive 32-byte RFC 8032 Ed25519 public key from a 32-byte seed."""
    if type(secret) is not bytes or len(secret) != 32:
        raise ValueError("Ed25519 secret seed must be 32 bytes")
    h = hashlib.sha512(secret).digest()
    a = _clamp_scalar(h[:32])
    return _point_encode(_scalar_mult(a, _BASE))


def sign(secret: bytes, message: bytes) -> bytes:
    """Produce a 64-byte deterministic RFC 8032 Ed25519 signature."""
    if type(secret) is not bytes or len(secret) != 32:
        raise ValueError("Ed25519 secret seed must be 32 bytes")
    h = hashlib.sha512(secret).digest()
    a = _clamp_scalar(h[:32])
    prefix = h[32:]
    pub = _point_encode(_scalar_mult(a, _BASE))

    r = int.from_bytes(hashlib.sha512(prefix + message).digest(), "little") % _L
    r_enc = _point_encode(_scalar_mult(r, _BASE))

    k = int.from_bytes(hashlib.sha512(r_enc + pub + message).digest(), "little") % _L
    s = (r + k * a) % _L
    return r_enc + s.to_bytes(32, "little")


def verify(pub: bytes, message: bytes, signature: bytes) -> bool:
    """Verify a 64-byte RFC 8032 Ed25519 signature with strict small-order & canonical S checks."""
    if type(signature) is not bytes or len(signature) != 64:
        return False
    if public_key_problem(pub):
        return False
    a_pt = _point_decode(pub)
    r_pt = _point_decode(signature[:32])
    if a_pt is None or r_pt is None:
        return False
    s = int.from_bytes(signature[32:], "little")
    if s >= _L:
        return False
    k = int.from_bytes(hashlib.sha512(signature[:32] + pub + message).digest(), "little") % _L
    lhs = _scalar_mult(s, _BASE)
    rhs = _point_add(r_pt, _scalar_mult(k, a_pt))
    return _point_encode(lhs) == _point_encode(rhs)
