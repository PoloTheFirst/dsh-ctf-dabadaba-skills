# Retro Console ROMs & Game Boy (`.gb` / `.gbc`) Reversing

## Game Boy & Game Boy Color (Sharp SM83 / LR35902)

1. **Header inspection (`0x0100`–`0x014F`):**
   - `0x0100`: Entry point (`nop; jp 0x0150`).
   - `0x0104`–`0x0133`: Nintendo logo bytes.
   - `0x0134`–`0x0143`: ROM title; `0x0143` CGB flag (`0x80`/`0xC0` = Game Boy Color).
   - `0x0147`: Cartridge / MBC mapper type (`0x00` ROM-only, `0x01`–`0x03` MBC1, `0x19`–`0x1E` MBC5).
   - `0x0148`: ROM size (`32 KiB << val`); `0x0149`: External RAM size.
2. **Disassembly & Decompilation:**
   ```bash
   # Disassemble full ROM banks cleanly with mgbdis
   mgbdis.py --output-dir disasm/ challenge.gbc

   # Inspect quickly with radare2 Game Boy architecture
   r2 -a gb -q -c "aaa; pdf @ 0x0150" challenge.gbc
   ```
   - Load into **Ghidra** with the **GhidraBoy** extension for full SM83 memory-mapped I/O (`0xFF00` Joypad, `0xFF40` LCDC, `0x8000`–`0x9FFF` VRAM tiles, `0xC000`–`0xDFFF` WRAM) and bank switching.
3. **Dynamic Debugging & Headless Automation:**
   - **Interactive debuggers:** `SameBoy` (Linux/macOS CLI/GUI debugger) or `bgb` (via `wine` on Linux) for breakpoints on VRAM writes, Joypad reads (`0xFF00`), and tilemap inspection.
   - **Scriptable Python emulation (`PyBoy`):** Read/watch WRAM (`pyboy.memory[0xC000:0xC100]`), dump screen tiles/OCR, or drive deterministic button inputs (`pyboy.button('a')`) to verify state transitions.
4. **Tile & Sprite Forensics:** Flags are frequently drawn in 2bpp 8×8 VRAM tile graphics (`0x8000`–`0x97FF`)—render raw 2bpp tile banks directly with a 20-line Python `PIL` script or inspect Tile Viewer in SameBoy/bgb.

## Other Retro Consoles & Fantasy Consoles

- **NES (`.nes`, iNES header `4E 45 53 1A`, 6502 CPU):** Debug and inspect PPU nametables/CHR tiles in `Mesen`; disassemble with `da65` / `radare2 -a 6502` / Ghidra 6502.
- **Game Boy Advance (`.gba`, ARM7TDMI Thumb/ARM):** Load at `0x08000000` in Ghidra (`ARM:LE:32:v4t`); debug/script in `mGBA`.
- **CHIP-8 (`.ch8`):** 4 KiB memory starting at `0x200`; 2-byte big-endian opcodes—write a clean 30-line Python disassembler.
- **PICO-8 (`.p8` / `.p8.png`):** `.p8.png` hides Lua code/sprites/map in the 2 LSBs of RGBA pixels; extract cleanly with `p8tool` / `shrinko8` or read `.p8` plain Lua source directly.

## Full Console Emulator, Ghidra/IDA Loader & Save-File Matrix (Atlas §13)

| Platform | Emulators & Scripted Debuggers | Disassembler Loaders / Save Tools |
| :--- | :--- | :--- |
| **Game Boy / GBC / GBA** | `SameBoy`, `BGB`, `PyBoy`, `mGBA`, `VBA-M`, `BizHawk` | `GhidraBoy`, `ghidra-gba`, `ida-gameboy`, `mgbdis`, **GBDev / Pan Docs** |
| **NES / SNES** | `Mesen`, `FCEUX`, `Snes9x`, `BizHawk` | `ghidra-nes`, `ghidra-snes`, `ida-nes`, `ida-snes`, **NESdev** |
| **Nintendo 64** | `Project64`, `Mupen64Plus` | `n64loaderwv` (IDA) |
| **Nintendo DS / 3DS** | `DeSmuME`, `melonDS`, `Citra` | Save/dump helpers (`GodMode9`, `Checkpoint`, `JKSM`) |
| **Nintendo Switch** | `Ryujinx` | `hactool`, `GhidraSwitch` (NSO/NRO) |
| **PlayStation 1 / 2 / 3 / 4 / PSP** | `DuckStation`, `PCSX2`, `RPCS3`, `PPSSPP`, `Mednafen` | `ida-psx`, `ghidra-emotionengine` (PS2), `GhidraOrbis` (PS4) |
| **Xbox / Dreamcast / Arcade / Multi** | `Xenia`, `Flycast`, `MAME`, `FinalBurn Neo`, `RetroArch` | `ghidra-xbe`, `BizHawk Lua` scripted RAM inspection |
| **Save files & states** | Compare before/after save pairs in `ImHex`/`Kaitai Struct` | `PKHeX` (Pokémon save validation/checksums), emulator memory viewers |
