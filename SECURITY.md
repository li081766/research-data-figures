# Security and data handling

This package runs locally and does not transmit tables to a remote service. It does not require API keys.

Do not open a public issue containing private sequences, patient data, credentials, access tokens or unpublished identifiers. For a security issue that could expose local files or execute untrusted code, contact **li081766@gmail.com** with a minimal reproduction and allow reasonable time for investigation before public disclosure.

The release scanner checks for common private paths and token patterns, but it cannot guarantee that every sensitive value is detected. Review `git diff --cached` before pushing.
