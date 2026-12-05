# Release 0.3.0 validation

- All 15 local automated tests passed, covering installation, rollback, restoration, paths with spaces, symbolic links and privacy.
- Installation and uninstallation passed with temporary HOME/XDG directories.
- Surface and wallpaper shaders compiled successfully with Qt Shader Baker.
- Hyprland 0.57.2 validated the Lua configuration with `config ok`.
- The optional cursor's pinned downloads passed SHA-256 verification; extraction and native compilation succeeded in a temporary directory.
- The illustrative SVG preview was rendered and inspected.
- Three H.264 MP4 demos contain no audio tracks. Frames were reviewed and identifying metadata removed.
- Static scans found no personal paths or credential patterns. The source session's username and hostname were also checked and are absent from the public files.
- During the initial package export, hashes for all 327 source configuration files were compared; none changed as part of that export.
- The wallpaper animation was tested in a backed-up development session. Two captures with the effect disabled had identical background pixels; captures with the effect enabled showed movement.
- The animation preserves the chosen wallpaper file and path.
- Temporary view-only filters used for the panel tour were removed after recording. All edited shell source files were restored byte for byte.

The full installer has been run with temporary HOME/XDG directories. Live animation testing used a separate patch with a backup. These checks do not replace login testing on every GPU, distribution or future version. The optional GitHub Actions template remains under `docs`; Actions were not enabled in the published repository. The tests above were run locally.
