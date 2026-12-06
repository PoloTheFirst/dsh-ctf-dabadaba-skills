# Game Engines, Minecraft, GPU Shaders & Custom VMs

## Desktop & Mobile Game Engines

| Engine | Target Artifacts | Analysis Tools |
| :--- | :--- | :--- |
| **Unity (Mono)** | `*_Data/Managed/Assembly-CSharp.dll` | `ilspycmd`, `ILSpy`, `dnSpyEx`, `AssetStudio` / `UnityPy` |
| **Unity (IL2CPP)** | `GameAssembly.dll` / `libil2cpp.so` + `global-metadata.dat` | `Il2CppDumper` → Ghidra/IDA script + `dummyDll` inspection |
| **Godot** | `game.pck` or embedded PCK trailer in ELF/PE | `gdre_tools` (`gdsdecomp`) to extract `.gd` scripts & `.tscn` scenes |
| **Ren'Py** | `game/*.rpa`, `*.rpyc` | `unrpa` + `unrpyc` (decompile Python/Ren'Py script AST) |
| **RPG Maker MV/MZ** | `www/data/*.json`, encrypted `.rpgmvp` | Inspect JSON event scripts and `System.json` `encryptionKey` |
| **Electron / JS Games** | `resources/app.asar` | `npx @electron/asar extract app.asar ./unpacked` + `webcrack` |
| **Minecraft Worlds** | `region/*.mca`, `level.dat`, `playerdata/*.dat` | Python `nbtlib` / `anvil-parser` to scan signs, books, command blocks, and block coords |

## GPU Shaders & Compute Bytecode

- **SPIR-V (`.spv`, magic `0x07230203`):** Disassemble with `spirv-dis shader.spv -o shader.spvasm` (from `spirv-tools`) or cross-compile back to readable GLSL with `spirv-cross --version 450 shader.spv`.
- **CUDA / PTX / NVVM:** Extract PTX kernels from fatbinaries using `cuobjdump --dump-ptx binary` or `nvdisasm`.
- **eBPF (`.o` / BPF bytecode):** Inspect with `llvm-objdump -d --arch-name=bpf prog.o` or `bpftool prog dump xlated`.

## Custom Bytecode VM Lifting Checklist

1. Locate VM context struct (PC/IP, SP, general registers, flags, memory buffer) in the host executable.
2. Map the opcode switch/jump table completely (note operand encoding: fixed-width vs. variable-length, endianness).
3. Emit a clean text disassembly of the challenge bytecode first; annotate basic blocks and control-flow loops.
4. Translate pure checking loops into `z3` `BitVec` equations or invert reversible arithmetic step by step.

## Extended Packaged Game Engine Extractors (Atlas §13.3)

- **Unity:** `AssetRipper`, `UABE` (Unity Assets Bundle Extractor), `AssetStudio`, `Il2CppDumper`, `Il2CppInspector`, `Cpp2IL`, `dnSpy`/`ILSpy`, `BepInEx`/`MelonLoader`.
- **GameMaker:** `UndertaleModTool`, `GMEdit` (unpack `data.win` GML bytecode, strings, sprites, and room logic).
- **Flash (`.swf`):** `JPEXS Free Flash Decompiler` (`ffdec` ActionScript 2/3 decompilation & asset export), `Ruffle` (safe Rust Flash player), `swfmill`.
- **Scratch (`.sb3`):** Rename `.sb3` to `.zip` and inspect `project.json` with `jq` or run in **TurboWarp** / `scratch-vm`.
- **Visual Novels & RPGs:** `Wolf RPG Editor`, `KiriKiri` (`krkr2` / XP3 extractor), `RPG Maker Decrypter`, `unrpa` / `rpatool` (Ren'Py).
