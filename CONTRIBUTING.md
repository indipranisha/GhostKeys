# Contributing to GhostKeys

GhostKeys welcomes code, documentation, accessibility feedback, translations and platform testing. Read the [code of conduct](CODE_OF_CONDUCT.md) before participating. Report suspected vulnerabilities through the [private reporting process](SECURITY.md).

## Find work

- Browse the [public roadmap](ROADMAP.md), [good first issues](https://github.com/indipranisha/GhostKeys/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22) and [help wanted issues](https://github.com/indipranisha/GhostKeys/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22).
- Use `good first issue` for bounded work with a clear starting point and acceptance criteria. Use `help wanted` for scoped work where external testing or expertise would help.
- Comment on the issue with your intended role and platform. Open a feature request before starting a cross-platform or protocol change.

## Work on the correct branch

1. Fork the repository and branch from the affected platform and role, such as `receiver-macos`. Use the [installation matrix](GETTING_STARTED.md) to find the matching source and setup instructions.
2. Keep the change focused. Read the role branch’s `.github/workflows/verify.yml` for its CI commands and run the relevant checks. For changes to typing, pairing, or transport, include results from the relevant platform or state which behavior is still untested.
3. Update affected guides and open a pull request against the affected role branch. For changes shared by multiple roles, link the companion pull requests. Describe the change, how it was checked, and any known gaps.

Use sample text when testing. Keep pairing tokens, passwords, private keys, signing material, and real clipboard contents out of commits, issues and pull requests. Contributions to GhostKeys are under the [Apache License 2.0](LICENSE).
