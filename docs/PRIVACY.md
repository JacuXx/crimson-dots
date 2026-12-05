# Public files and local data

The export uses an explicit selection of scripts, configuration, visual assets and Caelestia patches. It does not copy a home directory or a complete configuration tree.

The public package excludes credentials, agent directories, logs, caches, Caelestia state, hidden-window history, session data, network connections, chat screenshots and machine backups. The SVG preview is illustrative. Videos were recorded on demonstration workspaces with prepared terminal content and notifications silenced. The panel tour uses temporary view-only filters to hide notifications and media details; those filters are absent from the installed theme. The demo dashboard avatar is an anime illustration. Videos have no audio or identifying metadata.

Personal paths are resolved through HOME/XDG. Imported wallpapers use a generic `custom` filename with the original extension. User-imported images are copied outside the repository.

The installer has no telemetry, does not read GitHub accounts and only contacts external services when `--cursor` is requested. That option downloads the two public sources documented in `scripts/cursor-sources.json` and verifies their checksums.

Installation backups and subsequent state are stored in the user's state directory, outside the repository. They contain local paths and file contents needed for restoration; do not publish them.

`check_privacy.py` detects several common key formats and personal paths. It cannot guarantee that arbitrary new files are free of secrets. Review additions before publishing them.
