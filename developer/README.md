# Developer kit

The complete [developer kit](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-Developer-Kit.zip) and [SDK distribution](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-SDK.zip) are available from the [v1.0.0 public prototype prerelease](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/tag/v1.0.0). This repository directory remains source-only.

- Python: [PyPI v1.0.0](https://pypi.org/project/gold168/1.0.0/): `python -m pip install gold168==1.0.0`. For source development use `python -m pip install ./sdk/python` from repository root; `python -m gold168 --help`. Build wheel/source distribution with `python -m build --outdir /path/to/new/output sdk/python` (install the `build` package first).
- Go: [pkg.go.dev v1.0.0](https://pkg.go.dev/github.com/claytonralph/Eva-Genesis-Gold168/sdk/go@v1.0.0): `go get github.com/claytonralph/Eva-Genesis-Gold168/sdk/go@v1.0.0`. Install the Python SDK first; set `GOLD168_PYTHON` to that interpreter and run `go test -v ./...` from `sdk/go`. The module is a local adapter, not an independent cipher implementation.
- C: `cmake -S sdk/c -B /path/to/build -DCMAKE_BUILD_TYPE=Release`, then `cmake --build /path/to/build` and `ctest --test-dir /path/to/build --output-on-failure`. OpenSSL development headers required. See `sdk/c/README.md` for static/shared and consumer builds.

`gold168_kats.json` contains generated known-answer vectors. The Python SDK's `reference-data.zip` is a required frozen data resource, not a precompiled release. Generated binaries and distribution archives are not included.
