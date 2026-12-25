# The library's crates in build order, each with the ones that it uses.
crates='matrices
factors matrices
squares matrices
rotations matrices
spectra matrices,rotations
pivots matrices
singular matrices,rotations,spectra'

names=$(echo "$crates" | cut -d' ' -f1)
sources=$(for name in $names; do echo "$name/src"; done)
all=$(echo $names | tr ' ' ,)

# Print the compiler's argument for each crate, and for the public one.
links() {
    echo "$crates" | while read -r name uses; do
        echo "$name=$PWD/$name/src/lib.rt,core,os,std${uses:+,$uses}"
    done
    echo "linear_algebra=$PWD/src/lib.rt,core,os,std,$all"
}
