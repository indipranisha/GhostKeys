# Public development roadmap

These are proposed priorities. Linked issues describe specific work contributors can pick up.

| Priority | Work | What completion looks like |
|---|---|---|
| Near term | Installation walkthroughs and accessibility checks ([#16](https://github.com/indipranisha/GhostKeys/issues/16), [Windows #19](https://github.com/indipranisha/GhostKeys/issues/19), [macOS #20](https://github.com/indipranisha/GhostKeys/issues/20), [Android #21](https://github.com/indipranisha/GhostKeys/issues/21)) | Verify setup from a clean machine and document keyboard-only navigation and assistive-technology results for each role tested. |
| Near term | Keyboard layout and Unicode coverage ([#17](https://github.com/indipranisha/GhostKeys/issues/17)) | Publish a repeatable test set with expected results and known platform limitations. |
| Next | Transfer recovery and status ([#18](https://github.com/indipranisha/GhostKeys/issues/18), [iOS #22](https://github.com/indipranisha/GhostKeys/issues/22)) | Test resets and interrupted transfers and document when the destination needs manual inspection. Preserve the existing no-automatic-replay behavior. |
| Next | Release distribution | Improve package verification and evaluate Windows signing, macOS notarization, and wider iOS distribution. |
| Explore | Accessible input integrations and developer APIs | Define a small testable interface that preserves receiver authorization and user control. |

Use the [feature request form](https://github.com/indipranisha/GhostKeys/issues/new?template=feature.yml) to propose a change. Pick up scoped work through the [contributing guide](CONTRIBUTING.md).
