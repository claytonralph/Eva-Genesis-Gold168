# GOLD168 Go SDK 1.0
A local Go adapter for the installed GOLD168 Python SDK/CLI. No network service and no separate Go cryptographic implementation. Module path `gold168.local/sdk` is a local development path, not a published registry module. Use a local replace directive or vendor the directory. Set `Client{Executable: "gold168"}` or `Client{Executable: "python3", Prefix: []string{"-m", "gold168"}}`. `Encrypt(source, destination, passwordBytes, 20)` and `Decrypt(source, destination, passwordBytes)` return metadata or an error. Password bytes are sent only through stdin, not arguments. Calls wait for completion; no forced process termination API is provided. Integration test: `GOLD168_PYTHON=/path/to/python go test -v ./...` after installing the Python wheel.

## Licence

Apache-2.0. See [LICENSE](LICENSE). Third-party dependencies retain their own terms.
