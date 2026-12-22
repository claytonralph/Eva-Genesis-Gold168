**Development compatibility:** the Go adapter delegates format handling to the installed Python SDK. Python 1.0.0 writes/reads v1; the 1.1.0 candidate writes v2 and reads v1/v2. The public Go tag below remains unchanged.

# GOLD168 Go SDK 1.0
A local Go adapter for the installed GOLD168 Python SDK/CLI. No network service and no separate Go cryptographic implementation. Module path `github.com/claytonralph/Eva-Genesis-Gold168/sdk/go` identifies the repository submodule. [The qualified Go adapter source package](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/gold168-go-v1.0.0-source.zip) is available from the GitHub prerelease. The public v1.0.0 module is available through the Go proxy, with [package documentation on pkg.go.dev](https://pkg.go.dev/github.com/claytonralph/Eva-Genesis-Gold168/sdk/go@v1.0.0). The immutable submodule tag `sdk/go/v1.0.0` references the qualified release commit.

```bash
python -m pip install gold168==1.0.0
go get github.com/claytonralph/Eva-Genesis-Gold168/sdk/go@v1.0.0
```

A clean consumer build and public checksum verification passed. [Publication runner](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50496449767) · [Verification receipt](../../docs/qualification/go-module-publication-v1.0.0.json).

 Set `Client{Executable: "gold168"}` or `Client{Executable: "python3", Prefix: []string{"-m", "gold168"}}`. `Encrypt(source, destination, passwordBytes, 20)` and `Decrypt(source, destination, passwordBytes)` return metadata or an error. Password bytes are sent only through stdin, not arguments. Calls wait for completion; no forced process termination API is provided. Integration test: `GOLD168_PYTHON=/path/to/python go test -v ./...` after installing the Python wheel.

## Licence

Apache-2.0. See [LICENSE](LICENSE). Third-party dependencies retain their own terms.
