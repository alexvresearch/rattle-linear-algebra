"""Check ./run examples/complex.rt output on stdin against NumPy complex128."""
import sys

import numpy as np


def check(stream):
    a = np.array([[1+2j, -3j, 4-1j], [2-1j, -5+3j, 2j]], dtype=np.complex128)
    b = np.array([[2j, 3-4j], [1+1j, -1j], [2-1j, 1+2j]], dtype=np.complex128)
    expected = {"adjoint": a.conj().T, "product": a @ b, "gram": a.conj().T @ a}
    for name, reference in expected.items():
        rows, cols = reference.shape
        if stream.readline().split() != [name, str(rows), str(cols)]:
            raise ValueError(f"Unexpected dimensions or missing {name}")
        cells = []
        for _ in range(reference.size):
            real, imag = map(float, stream.readline().split())
            cells.append(complex(real, imag))
        actual = np.array(cells, dtype=np.complex128).reshape(reference.shape)
        # All dot products in this fixture are small Gaussian integers.
        np.testing.assert_array_equal(actual, reference)
        print(name, "Frobenius residual", np.linalg.norm(actual - reference))
    if stream.read().strip():
        raise ValueError("Unexpected trailing data")


if __name__ == "__main__":
    check(sys.stdin)
