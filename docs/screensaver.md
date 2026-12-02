# Graphical screensaver — experimental integration

## Scope and evidence

The standalone Elkashyel QML renderer was adapted to a normal fullscreen Quickshell window with `QS_APP_ID=org.omarchy.screensaver`. On the development VM (Omarchy 4.5.0-15, Hyprland 0.57.2, Quickshell 0.3.2, one virtual display), the prototype was recognized by Hyprland, became visible after opening the special workspace, dismissed on input, and transitioned to the native secure session lock. The idle preview also ran automatically with the native 150-second screensaver and 300-second lock settings. These are prototype observations, not validation of every supported installation or of this exact packaged revision.

About uses the native Omarchy launcher and activated Fastfetch configuration; no separate About replacement is needed on the tested VM.

## Activation

Stage the existing foundation or full profile first. On an already staged v8 installation, no resource update or deactivation of other components is required. Run as a normal user, from the repository:

```bash
python3 -m unittest discover -s tests -v
python3 bin/elkashyel activate --component screensaver --dry-run
python3 bin/elkashyel activate --component screensaver --apply
bash -lc 'type omarchy-launch-screensaver'
```

Requires an existing regular ~/.bash_profile and the managed renderer and logo, Bash, jq, Hyprland, Quickshell, flock and the native Omarchy commands. The login hook only affects Bash invocations; interactive Zsh commands may still resolve to the native launcher. Existing screensaver hooks are refused. For the earlier experimental runtime hook, inspect and remove only the BEGIN/END ELKASHYEL IDLE PREVIEW block before activation; retain its backup. Do not delete unrelated login settings. The installer records the new hook, launcher and generated renderer in the existing transaction journal. Deactivation restores the original profile and removes the generated files, refusing conflicting changes.

```bash
bash -lc 'omarchy-launch-screensaver force'
python3 bin/elkashyel deactivate --component screensaver --dry-run
# After reviewing the plan:
python3 bin/elkashyel deactivate --component screensaver --apply
```

## Safety and limitations

The native idle service, compositor lock, PAM and wake behavior are untouched. The launcher refuses unknown or pending lock state; respects the native screensaver toggle; uses a runtime flock; and checks for the expected window before opening its workspace. Unsupported monitor layouts and missing graphical prerequisites fall back to the native launcher before graphical startup. Once a graphical process has started, failure returns without relaunching a screensaver, because exit may mean user activity or locking. Do not treat the screensaver as a security boundary.

Only the single-monitor, empty-special-workspace path is experimental. Multi-monitor graphical rendering, crash/timeout handling, exact upstream version compatibility, clean-install behavior and packaged end-to-end tests remain release gates. Native fallback is not guaranteed on arbitrary upstream versions. Avoid concurrent manual starts, and perform activation/deactivation while unlocked with no screensaver running.

## Manual acceptance checklist

- Confirm native login-hook resolution and native fallback with a nonempty special workspace.
- Confirm the graphical window becomes visible and dismisses on keyboard and mouse separately.
- With the native idle service enabled and no inhibitors, verify the screensaver at 150 seconds; dismiss before 300 seconds and confirm the idle cycle cancels.
- Repeat without interaction: verify the secure native lock at 300 seconds, authenticate normally and confirm no residual screensaver window or special workspace.
- Confirm deactivation and transaction rollback restore the login profile.
- Repeat after reboot, and check native behavior on unsupported layouts.

## Lock display power (separate local experiment)

The tested Omarchy lock service uses an internal 5000 ms blank timer and a Process command that calls both keyboard and display brightness off. A local experiment gated only the display-off command using the presence of ~/.config/elkashyel/keep-lock-display-on. The prototype used a privileged backup at /var/lib/elkashyel/lock-display-preview/Service.qml.original. The user confirmed the visible lockscreen behavior.

This is **not** installed or modified by the repository, and is deliberately not part of the user-owned screensaver transaction. The visual LockView customization is also separate. Keep the upstream default on systems without the local experiment. On the development VM only, removing the marker returns display blanking to native behavior; recreating it keeps the display on. Restoring the system file requires checking that its only difference from the recorded original is the expected local patch; do not blindly restore an old backup over an upstream update. Future implementation requires an explicit opt-in privileged operation, exact upstream compatibility checks, conflict-aware restoration, and native secure-lock/authentication tests. Never restart the lock service while locked.
