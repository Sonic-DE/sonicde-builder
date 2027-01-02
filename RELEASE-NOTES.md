<!--
  - SPDX-FileCopyrightText: None
  - SPDX-License-Identifier: CC0-1.0
-->
<!-- Every release has the same subsection headings. -->
<!-- markdownlint-configure-file { "MD024": { "siblings_only": true } } -->

# SonicDE Release Notes for Packagers

What changes for packagers in each SonicDE release, newest first. Each release says
which packages were added, renamed or removed, which dependencies changed, and what
you need to do. What users get from each package is in that package's own
`RELEASE-NOTES.md`.

SonicDE ships three release groups together:

- **Core:** the desktop, e.g. 6.8.0.
- **Frameworks:** e.g. 6.31.0.
- **System:** the applications, e.g. 26.08.2.

A few packages keep their own version numbers. Point releases such as 6.8.0.2 fix
single packages between releases.

| SonicDE release | Frameworks | System | Released |
| --- | --- | --- | --- |
| [6.8.4](#684-december-2026) | 6.33.0 | 26.12.0 | December 2026 |
| [6.8.2](#682-november-2026) | 6.31.0 (new packages only) | 26.08.3 | November 2026 |
| [6.8.0](#680-october-2026) | 6.31.0 | 26.08.2 | October 2026 |
| [6.7.5](#675-september-2026) | 6.30.0 | 26.08.0 | September 2026 |
| [6.7.4](#674-august-2026) | 6.29.0 | 26.04.3.x | August 2026 |
| [6.7.3](#673-july-2026) | 6.28.0 | 26.04.3 | July 2026 |
| [6.7.0 to 6.7.2](#670-to-672-june-2026) | 6.27.0 | | June 2026 |
| [6.6.5](#665-may-2026) | 6.26.0 | | May 2026 |
| [6.6.4](#664-april-2026) | 6.25.0 | | April 2026 |
| [6.6.3](#663-march-2026) | 6.24.0 | | March 2026 |
| [6.6.1 and 6.6.2](#661-and-662-february-and-march-2026) | | | February and March 2026 |
| [6.5.x](#65x-november-2025-to-january-2026) | 6.23.0 | | November 2025 to January 2026 |
| [6.4.5](#645-september-2025) | | | September 2025 |

A package counts as added in the release where it first shipped as a SonicDE
package. The [package index](#package-index) at the end lists every package with its
first release.

## Upcoming release

### Dependency changes

- **sonic-screenies** (6.8.4.1) no longer depends on **OpenCV** (`opencv`,
  `media-libs/opencv`, `libopencv-dev`); drop it from build and runtime dependencies.
- **sonic-text-editor** (26.12.0.1) now depends on system **KDSingleApplication**
  (`KDSingleApplication-qt6`, MIT license) instead of bundling `3rdparty/SingleApplication`.
  Add `kdsingleapplication` (Arch/Artix/FreeBSD), `dev-libs/kdsingleapplication` (Gentoo),
  or `libkdsingleapplication-qt6-dev` (Debian/Devuan) to its build and runtime dependencies.

## 6.8.4 (December 2026)

Frameworks 6.33.0, System 26.12.0.

### Packages added

- **sonic-partition-manager-core** (System): SonicDE's fork of KPMcore, the partition and file system library
  behind sonic-partition-manager. It needs sonic-frameworks-core-addons, sonic-frameworks-internationalization,
  sonic-frameworks-widgets-addons, sonic-polkit and, on Linux, libblkid (util-linux).
- **sonic-connect** (System): SonicDE's fork of KDE Connect, which links phones and other devices to the desktop. It
  is X11 only. Besides SonicDE's own packages it needs KPeople, Qt Multimedia, Qt Connectivity (Bluetooth), D-Bus,
  libei, libevdev, libfakekey, libX11 and libXtst. At runtime it uses `sshfs` to browse a phone's files.
- **sonic-text-editor** (System): SonicDE's fork of Kate and KWrite. It needs sonic-frameworks-logging. Its SQL plugin
  needs Qt SQL and QtKeychain (`Qt6Keychain`), and is left out without them.
- **sonic-keyring-manager** (System): SonicDE's fork of KWalletManager, for managing saved passwords.
- **sonic-frameworks-bookmarks-edit** (System): SonicDE's fork of KEditBookmarks, the bookmark editor.

### Packages removed

- **sonic-frameworks-file-search** (Frameworks), SonicDE's copy of Baloo, the file indexer. Nothing in SonicDE
  uses it any more: Ecco and the launcher search the folders themselves. Remove the package and drop it from your
  SonicDE packages' dependency lists, together with LMDB, which only it needed. Its last release is 6.31.0.1.

### Dependency changes

- **KPeople and KContacts** are new dependencies, needed by sonic-connect. SonicDE uses KDE's own releases unchanged;
  the builder builds 6.33.0 of each against SonicDE's Frameworks. Your distribution's packages work if they can be
  installed alongside SonicDE's Frameworks.
- **sonic-pyside** accepts any clang that CMake can find, not only LLVM 21. Gentoo's LLVM 21 is still tried first,
  and `-solution-define llvm-cmake-dir=<dir>` points the build at another LLVM.
- **sonic-pyside** now supports NumPy arrays and needs NumPy at build time and at runtime. A build that finds NumPy
  crashes without it at runtime. To build without NumPy support, pass an empty `-DNUMPY_INCLUDE_DIR=`.
- **sonic-theme-sdk** no longer uses Qt 5 Compat (`qt6-5compat`) at build time or at runtime; drop it from
  the package's dependencies.
- **aspell** and **openconnect** are optional. Without them the build continues with a warning and leaves out
  the Aspell spell-check plugin and the OpenConnect VPN plugin.
- **sonic-frameworks-io-extras** now depends on sonic-frameworks-logging. It no longer installs
  `kio-extras.categories`.
- **sonic-frameworks-internationalization** now depends on sonic-frameworks-logging, for its QML module.
- **sonic-frameworks-runner** now depends on sonic-frameworks-ipc and sonic-frameworks-logging.
- **sonic-frameworks-settings** now needs Qt 6.11 or newer.
- **sonic-frameworks-text-editor** now depends on sonic-frameworks-logging. It no longer installs
  `ktexteditor.categories`.
- **sonic-frameworks-windowsystem** now depends on sonic-frameworks-logging. It no longer installs
  `kwindowsystem.categories`.
- **sonic-audio-applet-pulse** now depends on sonic-frameworks-logging. It no longer installs
  `plasmapa.categories`; its messages go to the host program's log.
- **sonic-accounts-integration** now depends on sonic-frameworks-logging. It no longer installs
  `kaccounts.categories`.
- **sonic-dr-robotnik** now depends on sonic-frameworks-logging. It no longer installs
  `drkonqi.categories`.
- **sonic-ecco** now depends on sonic-frameworks-logging. It no longer installs `dolphin.categories`.
- **sonic-frameworks-app-info** now depends on sonic-frameworks-logging. It no longer installs
  `kservice.categories`.
- **sonic-frameworks-file-metadata** now depends on sonic-frameworks-logging. It no longer installs
  `kfilemetadata.categories`.
- **sonic-frameworks-holidays** now depends on sonic-frameworks-logging. It no longer installs
  `kholidays.categories`.
- **sonic-frameworks-settings-utils** now depends on sonic-frameworks-logging. It no longer installs
  `kcmutils.categories`.
- **sonic-frameworks-xml-gui** now depends on sonic-frameworks-logging. It no longer installs
  `kxmlgui.categories`.
- **sonic-gtk-theme-bridge** now depends on sonic-frameworks-logging. It no longer installs
  `kde-gtk-config.categories`.
- **sonic-interface-libraries** now depends on sonic-frameworks-logging. It no longer installs
  `plasma-framework.categories`.
- **sonic-keybind-daemon** no longer installs `kglobalacceld.categories`.
- **sonic-screen-library** now depends on sonic-frameworks-logging. It no longer installs
  `libkscreen.categories`.
- **sonic-terminal** no longer installs `konsole.categories`.
- **sonic-win** no longer installs `org_kde_kwin_x11.categories`.
- **sonic-workspace** no longer installs `plasma-workspace.categories`, `klipper.categories`,
  `libnotificationmanager.categories`, `components/batterycontrol.categories` or
  `kcm_regionandlang.categories`.
- **sonic-workspace-addons** no longer installs `kdeplasma-addons.categories`.
- **Recommended at runtime:** `fd` (name search), `ripgrep` or `ripgrep-all` (content search) and `plocate`
  (searching everywhere). File search works without them, more slowly; SonicDE no longer runs a file indexer.
- **Recommended: PipeWire 1.6.10 or newer.** Older PipeWire crashes when the desktop session ends, because
  its X11 bell module handles the closed display connection twice.
- **sonic-frameworks-purpose** and **sonic-desktop-interface** now depend on sonic-accounts-integration. Both
  already used it when it was installed (YouTube and Nextcloud sharing, the OpenDesktop plugin); build it first.
- **sonic-workspace** now depends on sonic-exiv2-library, sonic-frameworks-ipc, sonic-frameworks-logging and
  sonic-frameworks-user-feedback. It already used the exiv2 and user-feedback libraries when installed; the
  dependency makes sure SonicDE's own copies are built first. Its launcher file search runs as its own program,
  started on demand.
- **Baloo is no longer used:** sonic-ecco, sonic-workspace and sonic-desktop-interface no longer depend on
  sonic-frameworks-file-search, and sonic-ecco no longer looks for baloo-widgets. sonic-ecco now requires Qt
  Multimedia (`qt6-multimedia`) for its media previews.
- **FreeBSD (and GhostBSD) is a supported platform.** SonicDE builds there for `/usr/local`, with the system's
  Qt 6 and LLVM 21 (`/usr/local/llvm21`). `./install-deps` prints the FreeBSD package names from each
  manifest's `platform-packages`. These are left out on FreeBSD, with everything that needs only them:
  sonic-thunderbolt, sonic-frameworks-modemmanager, sonic-frameworks-bluetooth and sonic-bluetooth-runtime, and
  the system libraries ModemManager, libnl, libsensors, libblkid and libmount. sonic-network-manager and
  sonic-mobile-interface build without mobile broadband there. FreeBSD only: `dnsmasq` for
  sonic-network-manager's hotspots, and `unix-selfauth-helper` for unlocking the screen; sonic-screenlocker
  installs the `kde` PAM service (`etc/pam.d/kde`) that uses it. At runtime on FreeBSD, sonic-workspace's
  image wallpapers need `qt6-imageformats` for WebP and TIFF pictures, and sonic-mobile-interface's screen
  recorder uses Qt Multimedia's FFmpeg backend (in `qt6-multimedia`) with `ffmpeg`'s VP9 or H.264 encoder.
- **System libraries the builder now declares**, which these packages already used: tesseract for
  sonic-screenies, libqalculate for sonic-workspace, and poppler-qt6 for sonic-frameworks-file-metadata (PDF
  metadata, left out without it). New manifests `os-installed/tesseract`, `os-installed/libqalculate` and
  `os-installed/poppler-qt6`; check that your packages depend on them.
- **sonic-frameworks-io-extras**: the builder now declares the SonicDE packages it already used, among them
  sonic-frameworks-zeroconf (`KF6DNSSD`) for the SMB worker, sonic-activities and sonic-activities-stats. Make
  your package depend on SonicDE's versions of these, not your distribution's KDE Frameworks. Likewise
  sonic-screen uses sonic-frameworks-image-formats, sonic-system-monitor sonic-frameworks-quick-charts, and
  sonic-workspace-addons sonic-frameworks-unit-conversion.
- **More SonicDE packages the builder now declares**, which these packages already used: sonic-polkit for
  sonic-frameworks-auth, sonic-frameworks-feeds for sonic-frameworks-addons-downloader,
  sonic-frameworks-spell-check and sonic-frameworks-text-widgets for sonic-frameworks-xml-gui, sonic-daemon and
  sonic-frameworks-keyring for sonic-frameworks-io, sonic-frameworks-networkmanager,
  sonic-frameworks-quick-charts and sonic-frameworks-quick-ui-addons for sonic-workspace, and
  sonic-frameworks-core-addons for sonic-accounts-integration, sonic-activities, sonic-activities-stats,
  sonic-frameworks-auth, sonic-frameworks-crash-handler, sonic-frameworks-keyring,
  sonic-frameworks-quick-ui-addons, sonic-frameworks-runner and sonic-system-info. Make your packages
  depend on SonicDE's versions of these.
- **sonic-frameworks-doctools** now requires sonic-frameworks-logging; build it first. It installs a new
  program, `docbook2markdown6`, which turns QDoc's DocBook output for SonicDE's libraries into Markdown pages
  for the API reference on sonicde.org; add it to your package's file list. It needs no new dependencies. Its `kf.doctools.core` logging category is
  gone (its programs log through Sonic Logging now), so drop any `QT_LOGGING_RULES` that name it.
- **sonic-frameworks-io** now requires sonic-frameworks-logging; build it first. It no longer installs
  `kio.categories`: its `kf.kio.*` logging categories are gone (it logs through Sonic Logging now), so
  drop any `QT_LOGGING_RULES` that name them.
- **sonic-workspace**: the Users settings page's `org.kde.kcm_users` logging category is gone (it logs through
  Sonic Logging now), so drop any `QT_LOGGING_RULES` that name it, and its `kcmusers.categories` file is no
  longer installed.
- **sonic-win** installs a new header, `include/SonicKeyboardLayout/KeyboardLayoutIpc.h` (the keyboard layout
  service's protocol); add it to the package's file list (or a -devel package). sonic-workspace and
  sonic-desktop-interface need it to build; both already depend on sonic-win. Restart the session after upgrading
  these three packages together, since sonic-win, the lock screen and the keyboard service must speak the same
  protocol version.
- **sonic-polkit-agent** now requires sonic-frameworks-ipc and sonic-frameworks-logging, and installs a new
  header, `include/SonicPolkitAgent/PolkitAgentIpc.h`; add it to the package's file list (or a -devel
  package). **sonic-workspace** now needs that header to build, so build sonic-polkit-agent first. Restart the
  polkit agent (or log in again) after upgrading so it opens its new socket.
- **sonic-frameworks-keyring** now requires sonic-frameworks-logging and sonic-frameworks-ipc; build them first.
  It installs a new development header, `KF6/KWallet/KeyringIpc.h`.
- **sonic-frameworks-image-formats** now requires sonic-frameworks-logging; build it first.
- **sonic-frameworks-data-views** now requires sonic-frameworks-logging; build it first.
- **sonic-win** now uses `KToolsArea::followDecoration()`, new in sonic-frameworks-color-scheme after 6.31.0.1:
  build it against sonic-frameworks-color-scheme 6.33.0.
- **sonic-mobile-interface** no longer needs sonic-pipewire (KPipeWire). It now needs sonic-frameworks-logging,
  Qt 6.11 Multimedia with the FFmpeg backend (with a VP9 or H.264 encoder) and xcb-randr. It installs a new
  program, `sonic-mobile-screenrecorder`, in the libexec directory; add it to your package's file list.
- **sonic-decoration** now needs Qt 6.11 Widgets and D-Bus, sonic-frameworks-logging and
  sonic-frameworks-internationalization (it already used KF6 I18n). It installs a new library,
  `libkdecorations3titlebarmenu` (`KDecoration3::TitleBarMenu`), with its headers; add them to your package's
  file list. sonic-silver links it, so build sonic-decoration first.
- **sonic-tv-interface** now needs sonic-silver at runtime: its TV global themes, Silver Light - TV and Silver
  Dark - TV, use Silver's style, colours, icons and splash screen. The look-and-feel folder
  `org.kde.plasma.bigscreen` is replaced by `org.sonicde.silver.tv.light` and `org.sonicde.silver.tv.dark`, and the
  `plasma_lookandfeel_org.kde.plasma.bigscreen` translations are gone; update your package's file list.
  sonic-workspace moves users of the old theme over at login.
- **sonic-mobile-interface** now needs sonic-silver at runtime, for the same reason: its global theme is now Silver
  Light - Mobile and Silver Dark - Mobile. The look-and-feel folder `org.kde.silver.mobile` is replaced by
  `org.sonicde.silver.mobile.light` and `org.sonicde.silver.mobile.dark`; update your package's file list.
  sonic-workspace moves users of the old theme over at login.
- **sonic-terminal** (System) now uses Qt's private Gui API (`Qt6::GuiPrivate`), so rebuild it whenever Qt is
  updated, even between minor releases (on Gentoo, depend on `dev-qt/qtbase:6=`).
- **sonic-partition-manager** now builds against sonic-partition-manager-core instead of your distribution's
  kpmcore; build sonic-partition-manager-core first and drop the kpmcore dependency.
- **sonic-frameworks-cmake-modules** (Extra CMake Modules) supports only Qt 6: the `BUILD_WITH_QT6` option is gone and
  any `QT_MAJOR_VERSION` other than 6 stops the configure. It no longer installs the Qt 5-only files
  `KDEInstallDirs5.cmake`, `ECMQmlModule5.cmake`, `ECMQueryQmake.cmake`, `ECMCreateQmFromPoFiles.cmake`,
  `FindQHelpGenerator.cmake`, `toolchain/ECMAndroidDeployQt5.cmake`, `toolchain/deployment-file.json.in` and
  `toolchain/deployment-file-qt514.json.in`; drop them from your package's file list.
- **xdg-desktop-portal-sonicde** has needed these since 6.7.3.1, and the builder now declares them: libei and
  libeis (`libei-1.0`, `libeis-1.0`), PipeWire, xkbcommon and xkbcommon-x11, and the xcb modules xcb,
  xcb-composite, xcb-damage, xcb-xfixes, xcb-randr, xcb-shm, xcb-xtest, xcb-xinput, xcb-render, xcb-ewmh,
  xcb-image and xcb-renderutil. Check that your package depends on all of them (FreeBSD: `libei`, `libxcb`,
  `libxkbcommon`, `pipewire`, `xcb-util-wm`, `xcb-util-image`, `xcb-util-renderutil`).
- **sonic-network-manager**: the builder now declares what it already used: OpenConnect (its OpenConnect VPN
  plugin, with Qt WebEngine Widgets, is only built when OpenConnect is found), the mobile broadband provider
  database (`mobile-broadband-provider-info`, read by the mobile connection wizard), and GLib's gio and gmodule.
  Make sure your package depends on them so the VPN plugin and wizard are complete.
  It also needs Sonic Logging (sonic-frameworks-logging) now, and `dbus-daemon` to run its tests.
  On FreeBSD its network daemon needs polkit (`polkit`) running at runtime: without it only root can
  change network connections. Hotspots there need `dnsmasq` (new `os-installed/dnsmasq`, FreeBSD
  only) and share the connection through pf, in the anchor `sonic-network/*` (a system that runs
  pf with its own `/etc/pf.conf` needs `nat-anchor "sonic-network/*"` in it), or through
  sonic-firewall's ipfw rules when those are on.
- **sonic-frameworks-holidays** builds its scanner with the `FlexLexer.h` of your installed flex instead of a
  bundled copy, so it builds with newer flex releases. Debian and Devuan need `libfl-dev` for it (new
  `os-installed/flexlexer`); Arch and FreeBSD ship the header with flex.

### Actions

- **On FreeBSD, SonicDE's Frameworks install the same files as FreeBSD's `kf6-*` packages** (the same library
  names under `/usr/local`, such as `libKF6Archive.so.6`). Mark each SonicDE Frameworks package as conflicting
  with the `kf6-*` package it replaces.
- **sonic-partition-manager-core installs the same files as kpmcore** (`libkpmcore`, the `KPMcore` CMake
  package, the `kpmcore` plugins and the `org.kde.kpmcore` helper, D-Bus and polkit files). Mark it as
  replacing and conflicting with your distribution's kpmcore.
- **The other new System packages install the same files as the KDE packages they come from.** Mark sonic-connect as
  replacing and conflicting with kdeconnect, sonic-text-editor with kate and kwrite, sonic-keyring-manager with
  kwalletmanager, and sonic-frameworks-bookmarks-edit with keditbookmarks.
- **sonic-network-manager on FreeBSD installs a network service** that takes NetworkManager's place on the
  system bus: `sonic-network-daemon` in the libexec directory, the rc.d script `sonic_network_daemon` in
  `${sysconfdir}/rc.d`, `org.freedesktop.NetworkManager.conf` in `share/dbus-1/system.d`,
  `org.freedesktop.NetworkManager.policy` in `share/polkit-1/actions`, and `libsonic-libnm.so` (the libnm
  functions it uses, which networkmanager-shim only stubs). Add them to your package's file list, add
  LGPL-2.1-or-later to its license field for the library, and enable the service on install
  (`sysrc sonic_network_daemon_enable=YES`). None of these are installed on Linux.
- **sonic-firewall on FreeBSD installs the rc.d script `sonic_firewall_service`** in `${sysconfdir}/rc.d` and the
  firewall backends `ipfwbackend.so` and `pfbackend.so` in `kf6/plasma_firewall`; add them to your package's file
  list and enable the service on install (`sysrc sonic_firewall_service_enable=YES`). Its polkit policy
  (`org.sonicde.firewall.servicehelper.policy`, all platforms) gains two actions for changing rules and reading
  logs. At runtime it writes `${sysconfdir}/sonic-firewall/`; leave that directory out of the package.
- **Restart sonic-firewall-service after upgrading sonic-firewall** (all platforms): its protocol is now version 2,
  and the settings page doesn't use a service still running the old version.
- **On FreeBSD and GhostBSD the system tray needs a dynamic linker with FreeBSD commit `fa848d4d0c03`**
  ("rtld: more caution when parsing in digest_notes()"). Without it, the linker in 15.0 and 15.1 can crash
  while loading the camera indicator applet, and the desktop shell freezes; the tray then can't be added.
  It's in stable/15 (and so 15.2). On 15.1, ship or require a base system (`/libexec/ld-elf.so.1`) with it.
- **License change: sonic-frameworks-color-scheme, sonic-frameworks-quick-ui and
  sonic-frameworks-quick-desktop-style now contain GPL-2.0-or-later code** (the new tools-area files), so their
  binaries as a whole are GPL-2.0-or-later. Update the license field of those packages.
- **sonic-frameworks-color-scheme gains `KToolsArea`**, the one implementation of the shared titlebar and toolbar
  transparency settings; sonic-silver, sonic-win and sonic-qt-theme-bridge use it. It adds API without breaking
  binary compatibility; upgrade it with them.
- **License change: sonic-decoration now contains GPL code.** The new `libkdecorations3titlebarmenu` is
  GPL-2.0-or-later (parts GPL-2.0-only OR GPL-3.0-only, and the bundled D-Bus menu importer
  LGPL-2.0-or-later); `libkdecorations3` itself stays LGPL. Add the GPL licenses to the package's license field.
- **sonic-desktop-interface no longer installs Qt logging category files**: it logs through Sonic Logging now.
  Drop `kcm_gamecontroller.categories`, `kcm_kded.categories`, `kcm_keyboard.categories`, `kcmkeys.categories`,
  `kcm_mouse.categories`, `kcm_tablet.categories` and `kcm_touchscreen.categories`
  (in `share/qlogging-categories6`) from your package's file list.
- **sonic-frameworks-keyring no longer installs `kwallet.categories`** (in `share/qlogging-categories6`): it
  logs through Sonic Logging now. Drop the file from your package's file list, and any `QT_LOGGING_RULES`
  that name the `kf.wallet.*` categories.
- **sonic-frameworks-data-views no longer installs `kitemviews.categories`** (in `share/qlogging-categories6`):
  it logs through Sonic Logging now. Drop the file from your package's file list, and any `QT_LOGGING_RULES`
  that name the `kf.itemviews` category.
- **sonic-frameworks-image-formats installs a new plugin, `kimg_apng.so`**, in Qt's `plugins/imageformats`
  directory: it plays animated PNG pictures. Add it to your package's file list.
- **sonic-frameworks-data-views installs a new file, `qt6kf6itemviews_metatypes.json`**, in Qt's
  `metatypes` directory (`lib64/qt6/metatypes`): add it to your package's file list.
- **sonic-screen-library drops `KScreen::Log`**: the `KScreen/Log` and `kscreen/log.h` headers and their
  exported functions are gone, and with them `~/.local/share/kscreen/kscreen.log` and `KSCREEN_LOGGING`.
  Remove the headers from your package's file list, and upgrade sonic-screen together with it.
- **More root helpers now write their own logs** where no service manager captures their output:
  sonic-workspace's `/var/log/sonic/fontinst.log` and `/var/log/sonic/plasma-localegen-helper.log`, and
  sonic-workspace-addons' `/var/log/sonic/kameleonhelper.log` and `/var/log/sonic/kameleon-qmk-helper.log`.
  Cover them in your logrotate rules.

## 6.8.2 (November 2026)

System 26.08.3. Several Core and System packages now need the new Frameworks packages below.

### Packages added

Three new Frameworks packages, first released as 6.31.0. Build them in this order, before the packages that
use them:

1. **sonic-frameworks-logging** (`SonicLogging`, `Sonic::Logging`): needs Qt 6.11 Core.
2. **sonic-frameworks-init-info** (`SonicInitInfo`, `Sonic::InitInfo`): needs Qt 6.11 Core and sonic-frameworks-logging; Qt 6.11 D-Bus is optional.
3. **sonic-frameworks-ipc** (`SonicIpc`, `Sonic::Ipc`): needs Qt 6.11 Core and Network, and sonic-frameworks-logging.

All three need Extra CMake Modules (sonic-frameworks-cmake-modules) and are licensed
GPL-2.0-or-later.

### Dependency changes

- **QXLibre** ([X11Libre/QXLibre](https://github.com/X11Libre/QXLibre)), a Qt platform plugin for X11, is a new
  optional runtime dependency. It isn't part of SonicDE: Core programs use it when it's installed and fall back to
  Qt's `xcb` plugin when it isn't.
- **sonic-login-manager** now requires sonic-frameworks-init-info, sonic-frameworks-ipc and sonic-frameworks-logging.
- **sonic-desktop-interface** and **sonic-screenlocker** now require sonic-frameworks-ipc and sonic-frameworks-logging.
- **sonic-win** now requires sonic-frameworks-ipc, sonic-frameworks-logging and the xcb XTEST library (`xcb-xtest`,
  part of libxcb). It installs a new CMake package, `SonicWinDwellClickerIpc`, with the header
  `SonicWin/DwellClickerIpc.h`; add them to your package's file list. **sonic-desktop-interface** now needs it to
  build, and installs two new QML modules, `org.sonicde.dwellclicker.ipc` and `org.kde.plasma.access.kcm`; add them
  to your package's file list.
- **sonic-silver** and **sonic-keybind-daemon** now require sonic-frameworks-logging.
- **sonic-firewall** now requires sonic-frameworks-init-info, sonic-frameworks-ipc and sonic-frameworks-logging.
- **sonic-workspace-addons** now requires sonic-frameworks-logging. Its new Sonic Menu widget needs
  sonic-workspace at runtime (the Kicker and session QML modules); it replaces the kMenu widget from the KDE Store
  and does not need Plasma5Support. Its Terminal Panel widget needs sonic-terminal at runtime.
- **sonic-tv-interface** and **sonic-mobile-interface** now need sonic-keyboard at runtime: their sessions select the
  `sonicvirtualkeyboard` input method for the on-screen keyboard.
- **sonic-theme-sdk** no longer needs Plasma5Support. Its `plasmaengineexplorer` program, man page and
  translations are gone; drop them from your package's file list.
- **sonic-terminal** (System) now requires Qt 6 Qml, Quick, QuickControls2 and QuickWidgets, sonic-frameworks-ipc and
  sonic-frameworks-logging, and at runtime sonic-frameworks-quick-ui (Kirigami), sonic-frameworks-qml-bridge and
  sonic-frameworks-quick-desktop-style. It installs a new QML module, `org.sonicde.terminal`, so other programs
  can show a terminal; add it to your package's file list. The KPart stays.
- **sonic-ecco** (System) now needs sonic-terminal at runtime (the terminal panel).

### Actions

- **Upgrade sonic-qt-theme-bridge, sonic-frameworks-quick-ui, sonic-frameworks-quick-desktop-style,
  sonic-frameworks-quick-silver-style and sonic-silver together.** The title bar and toolbar settings are now
  shared, theme-independent settings (`[ToolsArea]` in `kdeglobals`) that all five read; Silver moves its users'
  existing settings there once. No new packages to depend on, but sonic-qt-theme-bridge, sonic-silver and sonic-win
  need the sonic-frameworks-color-scheme release with `KToolsArea`; sonic-frameworks-quick-ui adds API
  (`Theme.toolsArea`) without breaking binary compatibility.
- **License change: sonic-qt-theme-bridge and sonic-frameworks-quick-silver-style now contain GPL-2.0-or-later
  code** (the new tools-area files), so their binaries as a whole are GPL-2.0-or-later. Update the license field of
  those packages.
- **sonic-plasma5-support-library is no longer released.** It has left the Core release list, so it gets no
  new tags. Keep its 6.8.0 package or replace it with your distribution's KDE `plasma5support`.
- **Restart the display manager after upgrading sonic-login-manager.** The greeter, the settings page and the helper now talk over a new protocol, and old and new versions can't talk to each other.
- **Upgrade sonic-desktop-interface as a whole.** The keyboard layout applet and the keyboard service now use keyboard protocol version 2. The screen locker and the applet switch to the new protocol the next time they start.
- **The TV and mobile login sessions have new file names** in `xsessions`: `plasma-bigscreen-x11.desktop` is
  now `sonicde-tv.desktop` and `plasma-mobile.desktop` is now `sonicde-mobile.desktop`. Update the file lists of
  sonic-tv-interface and sonic-mobile-interface. Display managers remember sessions by file name, so people who
  used one of them pick it again once after upgrading.
- **Set the root log directory at build time** with `-DSONIC_LOGGING_ROOT_DIR=…` in sonic-frameworks-logging (default `/var/log/sonic`). sonic-login-manager's `LOG_FILE` option is gone.
- **Ship or update logrotate rules** to cover:
  - `/var/log/sonic/*.last`;
  - service-managed logs such as `/var/log/sonic/soniclogin.log`;
  - `/var/log/sonic-login-manager.err`.

  The shipped OpenRC and dinit rules use `copytruncate` for logs the service manager opened.
- **dinit packages:** install the new `soniclogin-logdir` scripted service. The service files run `soniclogin --prepare-log-directory` before the service manager opens the log.
- **Reinstall anything installed with `./build-repo … --install` or `./build-all --install`.** Staged builds
  wrote the builder's private staging directory (`state/install-stage/<prefix>/lib`) into installed programs'
  library search path (RUNPATH), so root programs such as `sonic-firewall-service` and `soniclogin` would load
  libraries from a directory the building user can write to. Staged builds now turn off ECM's link-path RPATH
  (`-DKDE_SKIP_RPATH_SETTINGS=ON`); an install prefix other than `/usr` gets that prefix's `lib64` and `lib`
  instead. Check with `readelf -d <program> | grep -i runpath`. Distribution packages built outside the
  builder aren't affected.
- **sonic-firewall installs a root daemon, `sonic-firewall-service`,** in the libexec directory, with service
  files for systemd, OpenRC, runit, s6, dinit and sysvinit. Enable it on every init, systemd included, so the
  firewall settings use it; without it they fall back to the KAuth helper, which still works.
  - It uses the same init switches as sonic-login-manager: by default the build machine's inits are detected;
    `-DMANUAL_INITS=ON` installs none, or exactly those named with `-D<INIT>_FOUND=ON`; `-DSPLIT_BUILD=ON`
    installs all of them, one CPack component each. The OpenRC and sysvinit packages both own
    `/etc/init.d/sonic-firewall-service` and conflict; choosing both without `SPLIT_BUILD` stops the configure
    with an error.
  - It needs the system D-Bus and polkit running. Its runit, s6, dinit and sysvinit files depend on a D-Bus
    service named `dbus`; rename the dependency if your distribution calls it something else (for example
    `dbus-srv`).
- **sonic-firewall also installs a KAuth fallback helper,** its D-Bus system service and policy files, and its
  polkit action `org.sonicde.firewall.servicehelper`, which the daemon checks too. Include all of them in the
  package.
- **sonic-login-manager's sysvinit script was rewritten** as an LSB script that needs `start-stop-daemon`.
  Init detection no longer reports sysvinit when OpenRC is present, and choosing both with
  `-DMANUAL_INITS=ON -DOPENRC_FOUND=ON -DSYSVINIT_FOUND=ON` without `SPLIT_BUILD` now stops the configure,
  because both install `init.d/soniclogin`. The BSD `rc.d` script now follows the same switches
  (`BSD_FOUND`), so `-DMANUAL_INITS=ON` leaves it out on BSD too. On an OpenRC system that also has sysvinit,
  check that `/etc/init.d/soniclogin` is the OpenRC script after upgrading.

### Log locations

- **Root programs** log to `/var/log/sonic/<binary>.log`. The directory is root-owned with mode 0755. An older `soniclogin`-owned `/var/log/sonic` is moved aside to `/var/log/sonic.untrusted-<timestamp>` on first start, not deleted.
- **User programs** log to `~/.local/state/sonic/<binary>.log`.
- **journald** also receives all messages where it runs.
- **Programs run by a service manager** (runit, s6, OpenRC `supervise-daemon`, dinit, systemd), and programs whose output goes to `~/.xsession-errors`, log to that output instead of their own file. sonic-login-manager's daemon logs to:
  - `/var/log/sonic/soniclogin.log` on OpenRC and dinit;
  - `/var/log/sonic/soniclogin/` on runit (`svlogd`) and s6 (`s6-log`);
  - the journal on systemd.
- **sonic-firewall's daemon and helpers** log to the journal on systemd. Elsewhere the daemon writes
  `/var/log/sonic/sonic-firewall-service.log`, and the helpers write `/var/log/sonic/kde_ufw_plugin_helper.log`
  and `/var/log/sonic/kcm_firewall_service_helper.log`; cover them in your logrotate rules.
- **Old log files are deleted once, on first start:**
  - `/var/log/sonic-login-manager.log`;
  - `~/.local/state/sonic/desktop-interface.log`;
  - `~/.local/state/sonic/screenlocker.log`;
  - their `.last` copies;
  - runit's `/var/log/sonic-login-manager/` directory.

  A file still in use as the program's own output is kept. `/var/log/sonic-login-manager.err` is kept and still used.

## 6.8.0 (October 2026)

Frameworks 6.31.0, System 26.08.2. Point releases 6.8.0.1 to 6.8.0.3 followed for
sonic-login-manager and a few other packages.

### Packages added

- **sonic-gamma**
- **sonic-keyboard**
- **sonic-power-management**
- **sonic-print-management:** needs CUPS.
- **sonic-silver-sound-theme**
- **sonic-system-settings**
- **sonic-theme-sdk**

### Packages renamed

Replace the old package with the new one and keep an upgrade path:

- **sonic-frameworks-silver-icons** is now **sonic-silver-icons**.
- **silver-sddm** is now **sonic-silver-sddm**.
- **sonic-pyside-setup** is now **sonic-pyside**.

### Dependency changes

- **sonic-keyboard** is now required by sonic-login-manager, sonic-screenlocker and sonic-workspace.
- **sonic-frameworks-quick-silver-style** is now required by sonic-login-manager (6.8.0.2).
- **sonic-frameworks-color-scheme** is now required by sonic-login-manager and sonic-screenlocker (6.8.0.3).
- **Missing dependencies were added to the manifests** of:
  - sonic-daemon;
  - sonic-frameworks-settings-ui and sonic-frameworks-settings-utils;
  - sonic-frameworks-text-editor and sonic-frameworks-ui-components;
  - sonic-screen.

  If your packages were built from older manifests, check them against the current ones.

### Actions

- Core is now based on upstream Plasma 6.8. Rebuild all Core packages together.

## 6.7.5 (September 2026)

Frameworks 6.30.0, System 26.08.0.

### Packages added

- **sonic-tv-interface**
- **sonic-frameworks-qt-integration** (Frameworks)
- **sonic-accounts-integration** (System)
- **sonic-partition-manager** (System)
- **sonic-system-log** (System)

### Packages removed

- **sonic-plasma5-support-library.** No SonicDE package needs the Plasma 5 or Qt 5 support libraries any
  more, so remove it from your SonicDE packages' dependency lists. KDE applications that still need it can use
  KDE's own `plasma5support` package from your distribution; SonicDE doesn't have to provide it.

### Dependency changes

New system build dependencies:

- **bison, flex and perl.**
- **shared-mime-info**, which provides `update-mime-database`.
- **OpenCV 4.7 or newer, or OpenCV 5.**
- **sonic-dr-robotnik** (the crash reporter) now needs the Python modules `psutil`, `pygdbmi` and `sentry-sdk` at run time.

### Actions

- System applications are now based on upstream 26.08, up from 26.04.

## 6.7.4 (August 2026)

Frameworks 6.29.0. This is the release where nearly all of KDE Frameworks became
SonicDE Frameworks.

### Packages added

- **Core:**
  - sonic-breeze-sddm;
  - sonic-rdp-server.
- **Frameworks 6.29.0:**
  - sonic-daemon;
  - sonic-oxygen-icons;
  - sonic-frameworks-:
    - app-info, archive, autocomplete, barcode, bluetooth, bookmarks;
    - data-models, data-views, dbus, device-integration;
    - feeds, file-metadata, holidays, image-formats, internationalization;
    - keyring, modemmanager, networkmanager, notifications, notification-settings;
    - package, progress-ui, pseudo-terminal, purpose, qml-bridge, quick-charts;
    - root-shell, settings, spell-check, status-notification, svg;
    - text-editor, text-widgets, unit-conversion, widgets-addons, xml-gui, zeroconf.
- **System 26.04.3.1:**
  - sonic-ecco;
  - sonic-terminal.
- **Own version:** sonic-frameworks-quick-ui-addons 1.13.1.

### Actions

- Replace every distribution KF6 package with its SonicDE Frameworks counterpart. Don't mix SonicDE Frameworks with distribution KF6 packages of the same library.

## 6.7.3 (July 2026)

Frameworks 6.28.0, with point release 6.28.0.1 in late July and early August.

### Packages added

- **Core:**
  - sonic-activities-stats, sonic-activity-manager-daemon;
  - sonic-bluetooth-runtime, sonic-browser-integration;
  - sonic-disks, sonic-dr-robotnik, sonic-drawing-tablet;
  - sonic-file-search-ui, sonic-firewall;
  - sonic-frameworks-keyring-pam, sonic-frameworks-quick-silver-style;
  - sonic-gtk-theme-bridge, sonic-launcher-menu-edit;
  - sonic-oxygen, sonic-oxygen-sounds;
  - sonic-pipewire, sonic-plasma5-support-library, sonic-polkit-agent, sonic-qt-theme-bridge;
  - sonic-screenies, sonic-silver-gtk, sonic-ssh-password-prompt;
  - sonic-system-monitor, sonic-system-stats;
  - sonic-terminal-tools, sonic-thunderbolt, sonic-vault;
  - sonic-welcome-center, sonic-write-daemon;
  - xdg-desktop-portal-sonicde.
- **Frameworks 6.28.0 / 6.28.0.1:**
  - sonic-frameworks-:
    - addons-downloader, color-scheme, crash-handler, file-search;
    - icon-themes, idle-tracker, quick-desktop-style;
    - settings-ui, settings-utils, syntax-highlighting;
    - text-codec, ui-components, user-feedback;
    - silver-icons (renamed to sonic-silver-icons in 6.8.0).
  - sonic-frameworks-via 6.27.0.
- **System 26.04.3:** sonic-frameworks-io-extras.
- **Own versions:**
  - sonic-crypto-library 2.3.10;
  - sonic-frameworks-io-fuse 6.0.0;
  - sonic-frameworks-sso 8.61.1;
  - sonic-polkit 0.201.1;
  - sonic-pyside-setup 6.11.1.1 (renamed to sonic-pyside in 6.8.0);
  - sonic-qt-accounts-library 1.17.1;
  - sonic-quick-image-editor 0.6.2.1.1.

## 6.7.0 to 6.7.2 (June 2026)

Frameworks 6.27.0.

### Packages added

- **sonic-breeze** (6.7.2)
- **sonic-frameworks-cmake-modules** (6.27.0.1): SonicDE's Extra CMake Modules. Build it first; every SonicDE package needs it.

## 6.6.5 (May 2026)

Frameworks 6.26.0.

### Packages added

- **Core:**
  - sonic-audio-applet-pulse;
  - sonic-mobile-interface;
  - sonic-network-manager;
  - sonic-night-light.
- **Frameworks:** sonic-frameworks-open-collab.
- **System:** sonic-exiv2-library.

## 6.6.4 (April 2026)

Frameworks 6.25.0.

### Packages added

- **Core:**
  - sonic-activities;
  - sonic-decoration;
  - sonic-system-monitor-library;
  - sonic-workspace-addons;
  - sonic-workspace-wallpapers.
- **Frameworks:**
  - sonic-frameworks-core-addons;
  - sonic-frameworks-doctools;
  - sonic-frameworks-gui-addons;
  - sonic-frameworks-keybind;
  - sonic-frameworks-quick-ui;
  - sonic-frameworks-runner.

## 6.6.3 (March 2026)

Frameworks 6.24.0.

### Packages added

- **Core:**
  - sonic-interface-libraries;
  - sonic-keybind-daemon;
  - sonic-login-manager;
  - sonic-screen;
  - sonic-screenlocker.
- **Frameworks:**
  - sonic-frameworks-auth;
  - sonic-frameworks-io.

## 6.6.1 and 6.6.2 (February and March 2026)

### Packages added

- **sonic-desktop-interface** (6.6.1)
- **sonic-screen-library** (6.6.2)
- **sonic-system-info** (6.6.2)

## 6.5.x (November 2025 to January 2026)

Frameworks 6.23.0.

### Packages added

- **sonic-workspace** (6.5.3)
- **sonic-silver** (6.5): SonicDE's default theme.
- **sonic-frameworks-windowsystem** (6.23.0)
- **silver-sddm** (1.0.0, January 2026): renamed to sonic-silver-sddm in 6.8.0.

### Actions

- SonicDE packages no longer support Qt 5 or KDE Frameworks 5. Build them against Qt 6 only.

## 6.4.5 (September 2025)

The first SonicDE release.

### Packages added

- **sonic-win:** SonicDE's X11 window manager and compositor. It replaces the upstream window manager, and SonicDE doesn't support Wayland sessions.

## Package Index

Every SonicDE package and the release it first shipped in. Packages with no release
yet ship in the upcoming release or aren't built on their own.

| Package | First release | SonicDE release |
| --- | --- | --- |
| sonic-accounts-integration | 26.08.0 | 6.7.5 |
| sonic-activities | 6.6.4 | 6.6.4 |
| sonic-activities-stats | 6.7.3 | 6.7.3 |
| sonic-activity-manager-daemon | 6.7.3 | 6.7.3 |
| sonic-audio-applet-pulse | 6.6.5 | 6.6.5 |
| sonic-bluetooth-runtime | 6.7.3 | 6.7.3 |
| sonic-breeze | 6.7.2 | 6.7.0 to 6.7.2 |
| sonic-breeze-sddm | 6.7.4 | 6.7.4 |
| sonic-browser-integration | 6.7.3 | 6.7.3 |
| sonic-connect | 26.12.0 | 6.8.4 |
| sonic-crypto-library | 2.3.10 | 6.7.3 |
| sonic-daemon | 6.29.0 | 6.7.4 |
| sonic-decoration | 6.6.4 | 6.6.4 |
| sonic-desktop-interface | 6.6.1 | 6.6.1 |
| sonic-disks | 6.7.3 | 6.7.3 |
| sonic-dr-robotnik | 6.7.3 | 6.7.3 |
| sonic-drawing-tablet | 6.7.3 | 6.7.3 |
| sonic-ecco | 26.04.3.1 | 6.7.4 |
| sonic-exiv2-library | 26.08.0 | 6.6.5 |
| sonic-file-search-ui | 6.7.3 | 6.7.3 |
| sonic-firewall | 6.7.3 | 6.7.3 |
| sonic-frameworks-addons-downloader | 6.28.0.1 | 6.7.3 |
| sonic-frameworks-app-info | 6.29.0 | 6.7.4 |
| sonic-frameworks-archive | 6.29.0 | 6.7.4 |
| sonic-frameworks-auth | 6.24.0 | 6.6.3 |
| sonic-frameworks-autocomplete | 6.29.0 | 6.7.4 |
| sonic-frameworks-barcode | 6.29.0 | 6.7.4 |
| sonic-frameworks-bluetooth | 6.29.0 | 6.7.4 |
| sonic-frameworks-bookmarks | 6.29.0 | 6.7.4 |
| sonic-frameworks-bookmarks-edit | 26.12.0 | 6.8.4 |
| sonic-frameworks-cmake-modules | 6.27.0.1 | 6.7.0 to 6.7.2 |
| sonic-frameworks-color-scheme | 6.28.0.1 | 6.7.3 |
| sonic-frameworks-core-addons | 6.25.0 | 6.6.4 |
| sonic-frameworks-crash-handler | 6.28.0 | 6.7.3 |
| sonic-frameworks-data-models | 6.29.0 | 6.7.4 |
| sonic-frameworks-data-views | 6.29.0 | 6.7.4 |
| sonic-frameworks-dbus | 6.29.0 | 6.7.4 |
| sonic-frameworks-device-integration | 6.29.0 | 6.7.4 |
| sonic-frameworks-doctools | 6.25.0 | 6.6.4 |
| sonic-frameworks-feeds | 6.29.0 | 6.7.4 |
| sonic-frameworks-file-metadata | 6.29.0 | 6.7.4 |
| sonic-frameworks-file-search | 6.28.0 | 6.7.3 (removed in 6.8.4; last tagged 6.31.0.1) |
| sonic-frameworks-gui-addons | 6.25.0 | 6.6.4 |
| sonic-frameworks-holidays | 6.29.0 | 6.7.4 |
| sonic-frameworks-icon-themes | 6.28.0.1 | 6.7.3 |
| sonic-frameworks-idle-tracker | 6.28.0.1 | 6.7.3 |
| sonic-frameworks-image-formats | 6.29.0 | 6.7.4 |
| sonic-frameworks-init-info | 6.31.0 | 6.8.2 |
| sonic-frameworks-internationalization | 6.29.0 | 6.7.4 |
| sonic-frameworks-io | 6.24.0 | 6.6.3 |
| sonic-frameworks-io-extras | 26.04.3 | 6.7.3 |
| sonic-frameworks-io-fuse | 6.0.0 | 6.7.3 |
| sonic-frameworks-ipc | 6.31.0 | 6.8.2 |
| sonic-frameworks-keybind | 6.25.0 | 6.6.4 |
| sonic-frameworks-keyring | 6.29.0 | 6.7.4 |
| sonic-frameworks-keyring-pam | 6.7.3 | 6.7.3 |
| sonic-frameworks-logging | 6.31.0 | 6.8.2 |
| sonic-frameworks-modemmanager | 6.29.0 | 6.7.4 |
| sonic-frameworks-networkmanager | 6.29.0 | 6.7.4 |
| sonic-frameworks-notification-settings | 6.29.0 | 6.7.4 |
| sonic-frameworks-notifications | 6.29.0 | 6.7.4 |
| sonic-frameworks-open-collab | 6.26.0 | 6.6.5 |
| sonic-frameworks-package | 6.29.0 | 6.7.4 |
| sonic-frameworks-progress-ui | 6.29.0 | 6.7.4 |
| sonic-frameworks-pseudo-terminal | 6.29.0 | 6.7.4 |
| sonic-frameworks-purpose | 6.29.0 | 6.7.4 |
| sonic-frameworks-qml-bridge | 6.29.0 | 6.7.4 |
| sonic-frameworks-qt-integration | 6.30.0 | 6.7.5 |
| sonic-frameworks-quick-charts | 6.29.0 | 6.7.4 |
| sonic-frameworks-quick-desktop-style | 6.28.0 | 6.7.3 |
| sonic-frameworks-quick-silver-style | 6.7.3 | 6.7.3 |
| sonic-frameworks-quick-ui | 6.25.0 | 6.6.4 |
| sonic-frameworks-quick-ui-addons | 1.13.1 | 6.7.4 |
| sonic-frameworks-root-shell | 6.29.0 | 6.7.4 |
| sonic-frameworks-runner | 6.25.0 | 6.6.4 |
| sonic-frameworks-settings | 6.29.0 | 6.7.4 |
| sonic-frameworks-settings-ui | 6.28.0 | 6.7.3 |
| sonic-frameworks-settings-utils | 6.28.0 | 6.7.3 |
| sonic-frameworks-spell-check | 6.29.0 | 6.7.4 |
| sonic-frameworks-sso | 8.61.1 | 6.7.3 |
| sonic-frameworks-status-notification | 6.29.0 | 6.7.4 |
| sonic-frameworks-svg | 6.29.0 | 6.7.4 |
| sonic-frameworks-syntax-highlighting | 6.28.0.1 | 6.7.3 |
| sonic-frameworks-text-codec | 6.28.0 | 6.7.3 |
| sonic-frameworks-text-editor | 6.29.0 | 6.7.4 |
| sonic-frameworks-text-widgets | 6.29.0 | 6.7.4 |
| sonic-frameworks-ui-components | 6.28.0 | 6.7.3 |
| sonic-frameworks-unit-conversion | 6.29.0 | 6.7.4 |
| sonic-frameworks-user-feedback | 6.28.0 | 6.7.3 |
| sonic-frameworks-via | 6.27.0 | 6.7.3 |
| sonic-frameworks-widgets-addons | 6.29.0 | 6.7.4 |
| sonic-frameworks-windowsystem | 6.23.0 | 6.5.x |
| sonic-frameworks-xml-gui | 6.29.0 | 6.7.4 |
| sonic-frameworks-zeroconf | 6.29.0 | 6.7.4 |
| sonic-gamma | 6.8.0 | 6.8.0 |
| sonic-gtk-theme-bridge | 6.7.3 | 6.7.3 |
| sonic-interface-libraries | 6.6.3 | 6.6.3 |
| sonic-keybind-daemon | 6.6.3 | 6.6.3 |
| sonic-keyboard | 6.8.0 | 6.8.0 |
| sonic-keyring-manager | 26.12.0 | 6.8.4 |
| sonic-l10n-templates | none | translation templates, not built |
| sonic-launcher-menu-edit | 6.7.3 | 6.7.3 |
| sonic-login-manager | 6.6.3 | 6.6.3 |
| sonic-mobile-interface | 6.6.5 | 6.6.5 |
| sonic-network-manager | 6.6.5 | 6.6.5 |
| sonic-night-light | 6.6.5 | 6.6.5 |
| sonic-oxygen | 6.7.3 | 6.7.3 |
| sonic-oxygen-icons | 6.29.0 | 6.7.4 |
| sonic-oxygen-sounds | 6.7.3 | 6.7.3 |
| sonic-partition-manager | 26.08.0 | 6.7.5 |
| sonic-partition-manager-core | 26.12.0 | 6.8.4 |
| sonic-pipewire | 6.7.3 | 6.7.3 |
| sonic-plasma5-support-library | 6.7.3 | 6.7.3 (removed in 6.7.5; last tagged 6.8.0) |
| sonic-polkit | 0.201.1 | 6.7.3 |
| sonic-polkit-agent | 6.7.3 | 6.7.3 |
| sonic-power-management | 6.8.0 | 6.8.0 |
| sonic-print-management | 6.8.0 | 6.8.0 |
| sonic-pulseaudio-library | none | not yet released |
| sonic-pyside | 6.11.1.1 | 6.7.3 (as sonic-pyside-setup) |
| sonic-qt-accounts-library | 1.17.1 | 6.7.3 |
| sonic-qt-theme-bridge | 6.7.3 | 6.7.3 |
| sonic-quick-image-editor | 0.6.2.1.1 | 6.7.3 |
| sonic-rdp-server | 6.7.4 | 6.7.4 |
| sonic-screen | 6.6.3 | 6.6.3 |
| sonic-screen-library | 6.6.2 | 6.6.1 and 6.6.2 |
| sonic-screenies | 6.7.3.1 | 6.7.3 |
| sonic-screenlocker | 6.6.3 | 6.6.3 |
| sonic-silver | 6.5 | 6.5.x |
| sonic-silver-gtk | 6.7.3 | 6.7.3 |
| sonic-silver-icons | 6.28.0 | 6.7.3 (as sonic-frameworks-silver-icons) |
| sonic-silver-sddm | 1.0.0 | 6.5.x (as silver-sddm) |
| sonic-silver-sound-theme | 6.8.0 | 6.8.0 |
| sonic-ssh-password-prompt | 6.7.3 | 6.7.3 |
| sonic-system-info | 6.6.2 | 6.6.1 and 6.6.2 |
| sonic-system-log | 26.08.0 | 6.7.5 |
| sonic-system-monitor | 6.7.3 | 6.7.3 |
| sonic-system-monitor-library | 6.6.4 | 6.6.4 |
| sonic-system-settings | 6.8.0 | 6.8.0 |
| sonic-system-stats | 6.7.3 | 6.7.3 |
| sonic-terminal | 26.04.3.1 | 6.7.4 |
| sonic-terminal-tools | 6.7.3 | 6.7.3 |
| sonic-text-editor | 26.12.0 | 6.8.4 |
| sonic-theme-sdk | 6.8.0 | 6.8.0 |
| sonic-thunderbolt | 6.7.3 | 6.7.3 |
| sonic-tv-interface | 6.7.5 | 6.7.5 |
| sonic-vault | 6.7.3 | 6.7.3 |
| sonic-welcome-center | 6.7.3 | 6.7.3 |
| sonic-win | 6.4.5 | 6.4.5 |
| sonic-workspace | 6.5.3 | 6.5.x |
| sonic-workspace-addons | 6.6.4 | 6.6.4 |
| sonic-workspace-wallpapers | 6.6.4 | 6.6.4 |
| sonic-write-daemon | 6.7.3 | 6.7.3 |
| xdg-desktop-portal-sonicde | 6.7.3.1 | 6.7.3 |
