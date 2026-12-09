---
name: ctf-game-vm
description: Reverses game clients, console ROMs (Game Boy .gb/.gbc, GBA, NES, SNES, N64, NDS/3DS, Switch, PSX/PS2/PSP, Xbox, Arcade), save files, Unity/Godot/Ren'Py/GameMaker/Flash/Scratch engines, SPIR-V shaders, and custom VMs using GhidraBoy, PyBoy, mGBA, BizHawk, AssetRipper, Il2CppDumper, and gdsdecomp.
license: MIT
compatibility: python3 >= 3.10, ghidra (GhidraBoy/GhidraSwitch/console loaders), radare2, z3-solver; optional mgbdis, PyBoy, SameBoy, mGBA, BizHawk, Mesen, FCEUX, Snes9x, melonDS, DuckStation, PCSX2, PPSSPP, MAME, RetroArch, AssetRipper, Il2CppDumper, Cpp2IL, gdsdecomp, UndertaleModTool, JPEXS, spirv-dis.
metadata:
  category: game-vm
  version: "1.5.1"
  upstream: "ljagiello/ctf-skills, Cristallin2006/DSH-CTF-Mode & CTF Tooling Atlas (MIT)"
---

# CTF Game Clients, Retro Console ROMs, Shaders & Custom VMs

Specialized reversing workflows for console ROMs (including Game Boy `.gb`/`.gbc`), save-file checksums, packaged game engines, GPU shaders, and custom bytecode VMs.

## Step 1 — Identify the Console, Engine, Save, or VM Format

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

```bash
sha256sum target.* && file -b target.* && xxd -l 64 target.*
```

| Signature / Extension | Target Platform | Primary Tool Stack | Reference |
| :--- | :--- | :--- | :--- |
| `.gb`, `.gbc` (`0x104` logo), `.gba`, `.nes`, `.sfc`, `.n64`, `.nds`/`.3ds`, `.nsp`/`.nro` | Nintendo handhelds & consoles | `SameBoy`/`BGB`/`PyBoy`/`mGBA`/`VBA-M`/`BizHawk`, `Mesen`/`FCEUX`/`Snes9x`, `Mupen64Plus`, `DeSmuME`/`melonDS`/`Citra`, `Ryujinx`/`hactool`, `GhidraBoy`/`ghidra-gba`/`GhidraSwitch`/`n64loaderwv` | [references/retro-roms-and-gameboy.md](references/retro-roms-and-gameboy.md) |
| `.iso`/`.cue`/`.xbe`/`.chd`, `.sav`/save-states | PlayStation 1/2/3/4/PSP, Xbox, Dreamcast, Arcade, saves | `DuckStation`, `PCSX2` (`ghidra-emotionengine`), `RPCS3`, `GhidraOrbis`, `PPSSPP`, `Xenia` (`ghidra-xbe`), `Flycast`, `MAME`, `RetroArch`, `PKHeX`, `BizHawk Lua`, `ImHex`/`Kaitai Struct` | [references/retro-roms-and-gameboy.md](references/retro-roms-and-gameboy.md) |
| `libil2cpp.so`/`Assembly-CSharp.dll`/`.pck`/`.rpa`/`.win`/`.swf`/`.sb3`/`.asar`/`.p8.png` | Unity, Godot, Ren'Py, RPG Maker, GameMaker, Flash, Scratch, Wolf RPG, KiriKiri, Electron, PICO-8 | `AssetRipper`/`UABE`/`AssetStudio`/`Il2CppDumper`/`Cpp2IL`/`ILSpy`, `gdsdecomp`, `unrpa`, `UndertaleModTool`, `JPEXS`/`Ruffle`, `TurboWarp`, `Wolf RPG`/`KiriKiri`, `asar`, `p8tool` | [references/engines-shaders-and-vms.md](references/engines-shaders-and-vms.md) |
| `.npz`/`.npy` (`\x93NUMPY`), a small-dtype array named as a bitmap | numpy image-flag sink - a bitmap, not a VM | `numpy.load` -> `reshape` -> 6-pixel glyph decode; no emulator involved | [references/engines-shaders-and-vms.md](references/engines-shaders-and-vms.md) |
| `.spv` (`0x07230203`), `.ptx`, `.mca`, custom VM | Vulkan/GL SPIR-V, CUDA, Minecraft NBT, custom VM | `spirv-dis`, `nbtlib`/`anvil-parser`, custom Python disassembler + `z3` | [references/engines-shaders-and-vms.md](references/engines-shaders-and-vms.md) |

- **Image-flag sink (`.npz` numpy bitmap):** `numpy.load` the array, `reshape` to the declared `(h, w)`, slice 6-pixel glyph cells and decode each against a bitmap font - there is no VM to emulate. A binary image sink is only gradable when the runner can render the canary into that bitmap; if it cannot, report `EXTERNAL_UNSOLVABLE` naming the sink path instead of guessing glyphs.

## Step 2 — Systematic Analysis Strategy

1. **Map platform, mapper, and assets first:** Inspect ROM header/mapper, tile/sprite tables, and unpacked engine assets before reversing code; compare a before/after save pair to locate checksums before editing saves.
2. **Automate headless inspection:** Drive deterministic state queries using `PyBoy` (GB/GBC), `BizHawk Lua`, or `mGBA` scripting rather than manual gameplay.
3. **Custom VMs:** Locate `fetch -> decode -> dispatch` in the host binary (`ctf-reverse`), lift opcodes into a deterministic Python disassembler, and solve constraints with `z3`.

## References

- [references/retro-roms-and-gameboy.md](references/retro-roms-and-gameboy.md) — Game Boy (`.gb`/`.gbc` SM83), GBA/NES/SNES/N64/NDS/Switch/PSX/PS2/PSP/Xbox/Arcade emulators, Ghidra/IDA loaders, save-file checksum analysis, and PICO-8.
- [references/engines-shaders-and-vms.md](references/engines-shaders-and-vms.md) — Unity (`AssetRipper`/`Il2CppDumper`/`Cpp2IL`), Godot, Ren'Py, GameMaker (`UndertaleModTool`), Flash (`JPEXS`/`Ruffle`), Scratch (`TurboWarp`), Wolf RPG/KiriKiri, Electron, Minecraft, SPIR-V, and custom VM lifting.
