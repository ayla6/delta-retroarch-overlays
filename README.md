# Delta skins for RetroArch

A simple, sloppy port of the [Delta](https://github.com/rileytestut/Delta) emulator's
GBA and DS skins to RetroArch overlays. **It's made for specifically my phone**, a Samsung
Galaxy M23 (1080x2408), with integer scaling. It may line up on other 1080x2400-ish phones
and probably won't on anything else. Sharing it in case it's useful to someone.

The layouts were checked in a simulation of RetroArch's overlay code, not widely tested.

![Upright](preview/upright.png)
![Sideways](preview/sideways.png)

*(The first two black DS skins are shown with the d-pad and A pressed.)*

| Skin | Original colour | Black |
|---|---|---|
| GBA | `delta-gba.cfg` | `delta-gba-black.cfg` |
| DS, no gap between screens | `delta-ds-nogap.cfg` | `delta-ds-nogap-black.cfg` |
| DS, gap between screens | `delta-ds-gap.cfg` | `delta-ds-gap-black.cfg` |

## Setup

Put this folder somewhere RetroArch can read and choose a `.cfg` under
On-Screen Overlay > Overlay Preset.

- **On-Screen Overlay:** Overlay Opacity 100%, Auto-Scale Overlay **off**, Auto-Rotate Overlay on
- **Video > Scaling:** Integer Scale on
- **DS upright:** top/bottom layout, screen gap 0 (nogap skins) or 16 (gap skins)
- **DS sideways:** left/right layout, and Viewport Anchor Bias Y = 0
- **GBA upright (optional):** Viewport Anchor Bias Y (Portrait) around 0.25 centres the game.
  Keep it at 0 for DS.

### Rotating with DS games

The skin rotates by itself, but RetroArch doesn't tell the core about it. In the melonDS DS
core options set # of Screen Layouts = 2, Layout #1 = Top/Bottom, Layout #2 = Left/Right.
Then tap the small screens button (between L and R upright, bottom row sideways) after
rotating. It sends R3, which is "Next Screen Layout" in **melonDS DS**; the older melonDS core
uses a different button.

The ▶▶ button toggles fast-forward.

Expected scales: DS 4x both ways, GBA 4x upright and 6x sideways.

## Credits

All the artwork comes from Delta, by **Riley Testut** and the Delta contributors:

- [GBADeltaCore](https://github.com/rileytestut/GBADeltaCore): GBA skin
- [MelonDSDeltaCore](https://github.com/rileytestut/MelonDSDeltaCore): DS skin
- [DSDeltaCore](https://github.com/rileytestut/DSDeltaCore): DS landscape shoulder buttons

This is an unofficial port. It is not affiliated with or endorsed by Delta, AltStore,
libretro or Nintendo.

### Changes from the originals (December 2026)

Converted from PDF to PNG, rearranged to fit integer-scaled games on this screen, new
landscape layouts, black recolours, fast-forward and screen layout buttons (Delta's button art with new symbols), pressed-button states, and RetroArch `.cfg` files.
`build/build.py` generates everything from the original files.

## License

[AGPL-3.0](COPYING), the same as Delta. The core repos holding the artwork have no licence
file of their own; this follows the licence of the main Delta project, which includes them
as submodules. If you hold rights to the artwork and want something changed or removed,
please open an issue.
