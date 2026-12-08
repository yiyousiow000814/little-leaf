# Little Leaf

A cozy café game made with Godot.

## Run

1. Install the Godot editor version specified in the [toolchain lock](tools/ci/toolchain.json). The project is already set to **GL Compatibility**.
2. Clone or download this repository, then import `game/project.godot` in Godot.
3. Wait for the assets to import, then press **F5** to play.

For experiments, use copied saves in a separate profile. For automated checks, start with the [developer test guide](docs/development/README.md#test); pressing **F5** is not a test run.

[Development roadmap](docs/roadmap.md) · [Choose a guide](docs/README.md) · [Assets and licenses](docs/art-audio/README.md)

No repository-wide open-source license has been selected.

## Find the work

| Area | Entry |
| --- | --- |
| Product scope and agent instructions | [One roadmap](docs/roadmap.md), [AGENTS.md](AGENTS.md) |
| Game and source resources | `game/`: project, scene, export presets, scripts, assets, data and shaders |
| Regression checks, fixtures and manual diagnostics | [tests/README.md](tests/README.md) |
| Build and release tooling | [tools/README.md](tools/README.md), `.github/workflows/` |
| Browser and cloud platform boundaries | `platform/web/`, `platform/firebase/` |
| Design, development, art/audio, testing and release | [Documentation by purpose](docs/README.md) |

## Checked Web builds and releases

[GitHub Actions setup, release trigger, evidence, and recovery guide](docs/release/README.md)
