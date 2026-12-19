# GOLD168 Go SDK 1.0
A local Go adapter for the installed GOLD168 Python SDK/CLI. No network service and no separate Go cryptographic implementation. Module path `github.com/claytonralph/Eva-Genesis-Gold168/sdk/go` identifies the repository submodule. [The qualified Go adapter source package](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/gold168-go-v1.0.0-source.zip) is available from the GitHub prerelease. A versioned public module requires a verified `sdk/go/v1.0.0` repository tag; until publication use a local replace directive or vendor this directory. Set `Client{Executable: "gold168"}` or `Client{Executable: "python3", Prefix: []string{"-m", "gold168"}}`. `Encrypt(source, destination, passwordBytes, 20)` and `Decrypt(source, destination, passwordBytes)` return metadata or an error. Password bytes are sent only through stdin, not arguments. Calls wait for completion; no forced process termination API is provided. Integration test: `GOLD168_PYTHON=/path/to/python go test -v ./...` after installing the Python wheel.

## Licence

Apache-2.0. See [LICENSE](LICENSE). Third-party dependencies retain their own terms.
