# Security Policy

This policy covers the SheetFlow Local and SheetPrompt Local software, release archives and documentation published in this repository.

## Supported versions

| Version | Security fixes |
|---|---|
| 0.1.0 (current public release) | Best effort |

Only binaries obtained from the [GitHub Releases page](https://github.com/yaoyao1102/sheetflow-local/releases) or the official itch.io listings are in scope. Check `SHA256SUMS.txt` before running a downloaded archive. Current builds are not code-signed; Windows may show an "Unknown publisher" warning.

## Reporting a vulnerability

**Please do not open a public GitHub issue for security problems.**

Use the support/message channel on the relevant itch.io project page:

- SheetFlow Local — https://flyversyao.itch.io/sheetflow-local
- SheetPrompt Local — https://flyversyao.itch.io/sheetprompt-local

Include the product and version, affected component (GUI, CLI, packaging or documentation), impact, and minimal reproduction steps. Use synthetic data only. Never send real customer/order files, passwords, API keys, private signing keys or an unredacted license file. If the issue is in a third-party service (for example the model endpoint you configured or the itch.io platform), report it to that provider as well.

This is a solo commercial project; reports are reviewed on a best-effort basis. There is no bug bounty or guaranteed response time.

## Security-relevant design notes

- **SheetFlow Local:** core file processing runs locally; the application does not include telemetry or automatic crash/file upload. Outputs are written to new paths and do not overwrite original inputs.
- **SheetPrompt Local:** prompts and row data are sent only to the endpoint the user configures, using the endpoint/API key the user supplies. The application itself has no telemetry. Use a local endpoint for sensitive data or review your cloud provider's terms; outputs can be inaccurate and require review.
- **Licenses:** Pro licenses are signed offline (ECDSA P-256) and verified in the application without contacting a license server. SheetFlow and SheetPrompt licenses are independent. Keep your license file private; never publish a delivered license or any private signing key.
- **Manual delivery:** During Early Access, Pro licenses are issued manually per order. Legitimate sellers will not ask for your card number, PayPal password or login verification codes. Payment details should be entered only on the official itch.io checkout page.
- **Secrets in this repository:** no signing private keys, API keys, tokens or customer data should ever be committed. The repository's local pre-commit hook and release checks exist to reduce accidental commits; please still avoid attaching secrets to issues or messages.
