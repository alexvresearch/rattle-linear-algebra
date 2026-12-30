"""Read the output of ./run examples/complex_lu.rt and check it against NumPy."""
import sys
import numpy as np

CASES = [
    ([[3+2j, -1-2j, -1], [-1-2j, 4+1j, -2+1j], [-1, -2+1j, 4]], [0, 1, 2]),
    ([[0, 2, 1], [1, 2, -1j], [4j, 1, 3+2j]], [2, 1, 0]),
]
CURRENTS = [[1+2j, -3j, 2-1j], [-1j, 2, 3+4j]]


def read(stream, count):
    z = np.empty(count, np.complex128)
    for i in range(count):
        real, imag = map(float, stream.readline().split())
        z[i] = complex(real, imag)
    if not np.isfinite(z).all():
        raise ValueError("Nonfinite response")
    return z


def check(stream):
    for rows, expected in CASES:
        a = np.array(rows, dtype=np.complex128)
        order = list(map(int, stream.readline().split()))
        if order != expected:
            raise ValueError("Unexpected pivot order")
        f = read(stream, 9).reshape(3, 3)
        lower, upper = np.tril(f, -1) + np.eye(3), np.triu(f)
        residual = np.linalg.norm(a[order] - lower @ upper) / np.linalg.norm(a)
        if not residual < 1e-13:
            raise ValueError("Factor residual too large")
        print("order", order, "relative factor residual", residual)
        for rhs in CURRENTS:
            b = np.array(rhs, dtype=np.complex128)
            x = read(stream, 3)
            answer = np.linalg.solve(a, b)
            np.testing.assert_allclose(x, answer, rtol=1e-13, atol=1e-14)
            residual = np.linalg.norm(a @ x - b) / (np.linalg.norm(a)*np.linalg.norm(x) + np.linalg.norm(b))
            if not residual < 1e-13:
                raise ValueError("Solve residual too large")
            print("scaled solve residual", residual, "max difference", np.max(np.abs(x - answer)))
    if stream.read().strip():
        raise ValueError("Unexpected trailing output")


if __name__ == "__main__":
    check(sys.stdin)
