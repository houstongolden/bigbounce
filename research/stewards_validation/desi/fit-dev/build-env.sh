# Source from fit-dev.
export TMPDIR="$PWD/build-tmp" MAMBA_ROOT_PREFIX="$PWD/mamba-root" XDG_CACHE_HOME="$PWD/cache" PIP_CACHE_DIR="$PWD/cache/pip"
export PATH="$PWD/mpi-prefix/bin:$PATH" CC="$PWD/mpi-prefix/bin/mpicc" MPICC="$PWD/mpi-prefix/bin/mpicc" OMPI_CC=/usr/bin/clang
export DYLD_FALLBACK_LIBRARY_PATH="$PWD/mpi-prefix/lib:/usr/lib" MPI4PY_LIBMPI="$PWD/mpi-prefix/lib/libmpi.dylib"
