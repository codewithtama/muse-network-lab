# Security Policy

- Never commit API keys or device passwords.
- `MODEL_API_KEY` is read only from the process environment.
- Generated specs are treated as untrusted input and validated before building.
- Report vulnerabilities privately to the repository owner; do not open public issues containing secrets or exploit details.
- Review generated IOS/ASA configuration before using it outside a lab.
