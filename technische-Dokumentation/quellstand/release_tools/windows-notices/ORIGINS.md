# Windows dependency notices

The Windows build uses the CPython 3.14.10 toolchain. The CPython license
included by the packaging script also contains separate terms for Microsoft
Distributable Code in the upstream Windows binaries.

- Tcl, Tk and XZ Utils notices come from the dependency versions listed in
  [CPython's Windows build script](https://github.com/python/cpython/blob/v3.14.10/PCbuild/get_externals.bat).
- OpenSSL uses the [3.5.9 license](https://github.com/openssl/openssl/blob/openssl-3.5.9/LICENSE.txt).
- The compression and Tcl/Tk support notices are from
  [zlib 1.3.2](https://github.com/madler/zlib/blob/v1.3.2/LICENSE),
  [zlib-ng 2.2.4](https://github.com/zlib-ng/zlib-ng/blob/2.2.4/LICENSE.md),
  [Zstandard 1.5.7](https://github.com/facebook/zstd/blob/v1.5.7/LICENSE)
  and [LibTomMath](https://github.com/libtom/libtommath/blob/v1.3.0/LICENSE).

Review these notices whenever the CPython build or its dependencies change.
