<p align="center"><img src="docs/icon.png" width="128" alt=""></p>
<h1 align="center">Aorta</h1>
<p align="center"><b>The ⌘ Tab your Mac should have come with.</b><br>
Every window, your music and your Mac's vitals, in the same Liquid Glass as macOS's own switcher.</p>

[![Watch the 34-second film: one hold of ⌘, from app to app, through windows, workspaces and songs](docs/video.png)](docs/aorta.mp4)

<p align="center"><a href="docs/aorta.mp4">Watch the film</a> (34 seconds, with sound: the music in it is the song in the player)</p>

```sh
brew install --cask farhanmansurii/tap/aorta && aorta start
```

Needs macOS 15 or later on Apple silicon. Free and open source.

## Why

- **It looks like it belongs.** The same glass, corners, icon size and type as the switcher of macOS 27. It follows your Liquid Glass slider, and dark and light.
- **It goes to windows, not just apps.** Also to minimized ones, and to those on other Spaces.
- **It knows your tiling workspaces.** With Rift, AeroSpace or yabai, each window says which workspace it is on.
- **It plays your music.** ⌘ Tab, then `N`. The song changes, and you stay where you are.
- **It is small.** A native app of less than 2 MB that uses about 25 MB of memory. No Electron, no web view.
- **It is quick.** The switcher is built before you need it, so opening it takes Aorta about 1 ms of work.[^1]

## Three views

Press `V` in the switcher to change between them.

![Icons: the switcher with six apps, and a music player with widgets below it](docs/icons.png)

| Windows | List |
|---|---|
| ![Pictures of windows with their titles](docs/windows.png) | ![A list of windows](docs/list.png) |

## Keys

Hold ⌘, press Tab, and then:

| | |
|---|---|
| `Tab` `←` `→` | Choose |
| `1` – `9` | Go to that window |
| `Space` or `P` | Play or pause |
| `.` or `N` | Next song |
| `,` or `B` | Previous song |
| `V` | Change the view |
| `W` `M` `H` `Q` | Close, minimize, hide, quit |
| `esc` | Leave without switching |

The **right ⌘ and a letter** opens the app whose name starts with it, without the switcher.

## Make it yours

![The settings window with a live preview](docs/settings.png)

A live preview shows each change: view, how strong the glass is, position, icon and text size, font, spacing, corners. Choose widgets for CPU, memory, battery, network, disk space and the time. Hide apps that you never switch to.

## Tiling window managers

Aorta shows the workspace of each window in its subtitle, like `web · Safari`. There is nothing to set up: if [Rift](https://github.com/acsandmann/rift), [AeroSpace](https://github.com/nikitabobko/AeroSpace) or [yabai](https://github.com/koekeishiya/yabai) runs, Aorta asks it when you press ⌘ Tab. Turn it off in Settings → Size & Text → Workspaces.

Tested with Rift 0.9. AeroSpace and yabai are built from their documentation, so [tell me](https://github.com/farhanmansurii/aorta/issues) if something is off.

## Music

Aorta shows and controls what plays in Apple Music and Spotify without any setup.

Connect Spotify to also get covers, and to control your phone or speakers. This needs Spotify Premium and a free app of your own at Spotify. `aorta spotify` shows the three steps.

## First start

1. Aorta has no certificate from Apple yet, so macOS stops it once. Click **Done**, then open System Settings → Privacy & Security, scroll down, and click **Open Anyway**.
2. Aorta opens its settings and shows which permissions it needs. Click **Allow…**, and drag Aorta into the list that opens.
3. Turn on **Open at Login** there, so that ⌘ Tab is Aorta's after each restart.

![The page with the permissions and the start at login](docs/general.png)

The permission for ⌘ Tab is called **Accessibility**. macOS 27 calls it **Device Control and Data Access**, and from 27.3 on **System & App Protection Override**. **Screen Recording** is only for the pictures of windows.

> [!IMPORTANT]
> Quit Aorta before you take its permission away: `aorta quit`. There are reports that keyboard and mouse can stop if a running app of this kind loses it.

## What it can see

The Accessibility permission is strong: it lets an app read every key. macOS has no smaller one for taking over ⌘ Tab. So this is what Aorta does with it:

- It looks at key presses to find ⌘ Tab and its shortcuts. It saves no keys.
- It goes online only to Spotify, and only if you connect it. There is no tracking and no update check.
- Your Spotify sign-in stays in the Keychain. Pictures of windows stay in memory.
- If Aorta hangs, macOS ends it after 10 minutes, and ⌘ Tab works as before.

## Commands

```
aorta start | quit | restart | status | login | spotify | version
```

## Known limits

- Letter keys go by their place on an American keyboard.
- The original glass uses parts of macOS that Apple does not document. An update of macOS can change them.
- Search inside the switcher is not finished.

## Build it

Aorta is written in Blood. You need its toolchain (the version is in `workspace.blood`) and Apple's command line tools.

```sh
tools/build.sh        # makes out/Aorta.app and the zip
blood test core       # tests the rules, without macOS
```

`core/` has the rules, `app/` the program, `mac/` the calls to macOS.

## Thanks

To [clottr](https://github.com/maria-rcks/clottr), [yabai](https://github.com/koekeishiya/yabai), clot and Blood Type. See [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

[MIT license](LICENSE). Aorta has nothing to do with Apple or Spotify. Their names and icons belong to them.

[^1]: The middle of 60 openings on an M1, from the call to the finished panel. The first opening after a start is slower, and your display adds its own frame.
