"""Check the binary32 output words with exact rational arithmetic."""
from fractions import Fraction
import sys

from oracle import units

SIGN = 1 << 31
SCALE = 1 << 149


def encode(magnitude, negative):
    """Round a nonnegative rational in units of 2**-149 to nearest even."""
    shift = max(0, int(magnitude).bit_length() - 24)
    mantissa = round(magnitude / (1 << shift))
    bits = (shift << 23) + mantissa
    if bits >= 0x7f800000:
        raise ValueError("nonfinite arithmetic in a successful solve")
    return bits | (SIGN if negative else 0)


def solve(upper, matrix, target):
    n = len(target)
    result = [0] * n
    for row in (reversed(range(n)) if upper else range(n)):
        total = target[row]
        for col in (range(row + 1, n) if upper else range(row)):
            x, y = matrix[row][col], result[col]
            product = encode(Fraction(abs(units(x) * units(y)), SCALE), (x ^ y) & SIGN)
            diff = units(total) - units(product)
            negative_zero = total == SIGN and product == 0
            total = encode(Fraction(abs(diff)), diff < 0 or negative_zero)
        pivot = matrix[row][row]
        q = Fraction(abs(units(total)) * SCALE, abs(units(pivot)))
        result[row] = encode(q, (total ^ pivot) & SIGN)
    return result


def verify(lines):
    cases = 0
    for line in lines:
        if line.strip() == "triangular checks passed":
            if cases != 11:
                raise ValueError(f"expected 11 solves, got {cases}")
            return
        if not line.startswith(("lower ", "upper ")):
            continue
        direction, size = line.split()
        n = int(size)
        matrix, target, actual = [], [], []
        for _ in range(n):
            row = []
            for _ in range(n):
                tag, value = next(lines).split()
                if tag != "a":
                    raise ValueError("expected coefficient")
                row.append(int(value))
            matrix.append(row)
            tag, rhs, value = next(lines).split()
            if tag != "bx":
                raise ValueError("expected target and solution")
            target.append(int(rhs))
            actual.append(int(value))
        expected = solve(direction == "upper", matrix, target)
        if expected != actual:
            raise ValueError(f"case {cases}: expected {expected}, got {actual}")
        cases += 1
    raise ValueError("missing completion marker")


if __name__ == "__main__":
    verify(sys.stdin)
    print("11 triangular solves match the rational oracle")
