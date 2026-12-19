# GOLD168 C reference module 1.0
The canonical raw-block reference, with OpenSSL SHAKE256 for key expansion. Build with CMake and OpenSSL development headers: `cmake -S . -B /external/build && cmake --build /external/build`. The API consumes exactly 32 key bytes and 21 block bytes and supports G12/G20/G24. Raw block operations are not the G168FILE container; use the file SDK for files. The reference is not constant-time or side-channel qualified. See the unchanged header and specification for semantics.

The [published SDK archive](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-SDK.zip) includes the qualified native C static/shared packages for Windows x64, Linux x64 and macOS ARM64. Compatible external OpenSSL libraries are required.

## Installed CMake SDK

Build and install to a new prefix (the default library is static; pass `-DBUILD_SHARED_LIBS=ON` for a shared build):

```sh
cmake -S . -B /external/build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/external/gold168
cmake --build /external/build --config Release
ctest --test-dir /external/build -C Release --output-on-failure
cmake --install /external/build --config Release
cmake -S consumer-example -B /external/consumer -DCMAKE_PREFIX_PATH=/external/gold168
cmake --build /external/consumer --config Release
ctest --test-dir /external/consumer -C Release --output-on-failure
```

In another CMake project, use `find_package(GOLD168 1.0.0 EXACT CONFIG REQUIRED)` and `target_link_libraries(your_target PRIVATE GOLD168::gold168)`. OpenSSL development libraries must be available. Static and shared installation and relocated consumer builds passed on Linux x86-64, Windows x64 and macOS ARM64, including 1,800 C reference comparisons per platform. See the [native SDK completion record](../../docs/qualification/full-release-sdk-completion.json). No licence grant is implied by the install workflow.

## Licence

Apache-2.0. See [LICENSE](LICENSE). Third-party dependencies retain their own terms.
