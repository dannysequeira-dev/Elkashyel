# Third-party notices and provenance

The root [MIT license](LICENSE) applies to original Elkashyel work. It does not replace licenses, copyright notices or other terms applicable to third-party material.

## Omarchy-derived code

The current prototype includes adapted Omarchy shell plugins and configuration. The upstream MIT notice is reproduced in [docs/UPSTREAM-NOTICE.txt](docs/UPSTREAM-NOTICE.txt), including the copyright of David Heinemeier Hansson. Upstream: https://github.com/omacom/omarchy.

Foundation v15 compared 11 widget files to [Omarchy commit ac2690c](https://github.com/omacom/omarchy/tree/ac2690cd7be4f47e4a255f5e2e78d904d436b068): three match exactly and eight are adapted. It also verified the original hashes of both version-specific lockscreen patch inputs and the exact MIT license body at that revision. The [resource provenance manifest](manifests/provenance.json) records paths, hashes, relationships and the source pin. The remaining project-specific overlay/configuration entries were inventoried and inspected but their exact authorship and any previously copied fragments are not independently established. Other imported material may require additional notices. This is not a certification that all licensing obligations have been resolved.

## External integrations

Elkashyel interfaces with Omarchy, Hyprland, Quickshell, Foot, Zsh, Starship, tmux, Neovim, LazyVim, Fastfetch and Claude Code. These projects retain their own licenses and terms; the Elkashyel license grants no rights to external services or software.

Ignideck is an independent MIT-licensed project, installed from its separately reviewed checkout. The pinned revision is recorded in [manifests/ignideck.json](manifests/ignideck.json); no Ignideck source is vendored. Its upstream licenses, dependency notices, provider terms and alpha limitations remain applicable: https://github.com/dannysequeira-dev/ignideck.

## Branding and assets

The project name and visual identity identify Elkashyel. The software license does not imply endorsement or affiliation. On 2026-12-17, the project owner confirmed both bundled PNG assets (logo and wallpaper) are original project creations generated with AI and do not incorporate third-party artwork supplied by the owner. Their exact hashes are recorded in the provenance manifest. This is an owner declaration, not an independent rights or similarity assessment.

## Ongoing source and asset review

The owner approved the remaining project overlay and external dependency review scope for v1.0.0. Continue reviewing imported material, applicable external/transitive dependency notices and asset rights for future changes, and retain all required notices. Contributions that import third-party material must include source and license information.
