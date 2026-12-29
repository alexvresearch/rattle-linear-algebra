# Fit and compare signals from other libraries

These optional examples use the views on Linear Algebra `main` after
0.2.1. The library itself needs neither dependency. To run an example,
put the corresponding checkout beside `rattle-linear-algebra` and run
the command from the Linear Algebra root. Set `RATTLE_IMPORTS` to another
parent directory if your checkouts live elsewhere.

| Example | Source checkout | Command |
| --- | --- | --- |
| [Fit a cooling curve](dataframe.rt) | [rattle-dataframe at dac63bd](https://github.com/alexvresearch/rattle-dataframe/tree/dac63bd8cebb47b4ff9940985bab77b8979882b2) | `./examples/imports/run dataframe` |
| [Compare sensor channels](tensor.rt) | [rattle-tensor at 6b15068](https://github.com/alexvresearch/rattle-tensor/tree/6b150680867df67065b2f1af3ff7e02d9eb94697) | `./examples/imports/run tensor` |

The DataFrame example skips the ID and rejects the entire input if
either measurement is missing. Packing the intercept, minutes and
temperature together keeps the rows aligned. The fit borrows the first
two columns and the last column separately. The slope is −0.50 degrees C
per minute.

The Tensor example takes columns 0 and 2, omitting quality flags. It
requires two axes and reads by logical coordinates, so the physical
stride never becomes a matrix dimension. The sum of cross-products is 3.
The runner builds Tensor against this Linear Algebra checkout in place of
its packaged algebra crates.

Both conversions copy once into an owned row-major matrix. Keep that
matrix alive while using its views. The dense copies in the examples
only check the results. The runner compiles these assertions as runtime
checks, outside the library proof targets.
