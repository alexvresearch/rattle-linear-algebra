"""Check two-term dot products with integers in units of 2**-149."""
import sys


def units(word):
    sign = -1 if word >> 31 else 1
    exponent = (word >> 23) & 255
    fraction = word & 0x7fffff
    if exponent == 255:
        raise ValueError("expected finite operand")
    if exponent == 0:
        return sign * fraction
    return sign * ((1 << 23) | fraction) << (exponent - 1)


def rounded(value, extra):
    """Encode value * 2**(-149-extra), nearest even, with gradual underflow."""
    sign = 0x80000000 if value < 0 else 0
    magnitude = abs(value)
    shift = max(extra, magnitude.bit_length() - 24)
    quantum = 1 << shift
    mantissa, remainder = divmod(magnitude, quantum)
    if 2 * remainder > quantum or (2 * remainder == quantum and mantissa & 1):
        mantissa += 1
    # Including the implicit bit also carries a rounded-up mantissa into the next binade.
    bits = ((shift - extra) << 23) + mantissa
    return sign | min(bits, 0x7f800000)


def dot(x, y, a, b):
    first = rounded(units(x) * units(y), 149)
    second = rounded(units(a) * units(b), 149)
    if first & 0x7fffffff == 0x7f800000:
        units(second)  # The fixtures never combine two infinities.
        return first
    if second & 0x7fffffff == 0x7f800000:
        return second
    return rounded(units(first) + units(second), 0)


if __name__ == "__main__":
    count = 0
    finished = False
    for line in sys.stdin:
        if line.startswith("dot "):
            x, y, a, b, actual = map(int, line.split()[1:])
            expected = dot(x, y, a, b)
            if actual != expected:
                raise SystemExit(f"case {count}: got {actual:08x}, expected {expected:08x}")
            count += 1
        elif line.strip() == "single checks passed":
            finished = True
    if not finished or count != 9:
        raise SystemExit("incomplete single-precision test output")
    print(f"{count} binary32 products match the integer oracle")
