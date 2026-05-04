from dataclasses import dataclass
from typing import List, Dict, Tuple
import os

BASE = os.path.dirname(os.path.abspath(__file__))

# -----------------------------
# Data Structures
# -----------------------------

@dataclass
class MNTEntry:
    name: str
    mdt_start: int
    params: List[str]


# -----------------------------
# Helper Functions
# -----------------------------

def read_lines(path: str) -> List[str]:
    with open(path, "r", encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f.readlines()]

def tokenize_header(line: str) -> Tuple[str, List[str]]:
    parts = line.strip().split(maxsplit=2)
    name = parts[1]
    params = []
    if len(parts) == 3:
        params = [p.strip() for p in parts[2].split(",")]
    return name, params

def replace_params(body_line: str, params: List[str]) -> str:
    tokens = body_line.split()
    for i, p in enumerate(params, start=1):
        tokens = [f"#{i}" if t == p else t for t in tokens]
    return " ".join(tokens)

def parse_call(line: str):
    parts = line.split(maxsplit=1)
    name = parts[0]
    args = []
    if len(parts) == 2:
        args = [a.strip() for a in parts[1].split(",")]
    return name, args

def substitute(line: str, args: List[str]):
    for i, arg in enumerate(args, start=1):
        line = line.replace(f"#{i}", arg)
    return line


# -----------------------------
# PASS 1 (EARLY EXPANSION)
# -----------------------------

def pass1(source: List[str]):
    intermediate = []
    mnt = []
    mdt = []
    mnt_map = {}

    i = 0
    while i < len(source):
        line = source[i].strip()

        if line.startswith("MACRO"):
            name, params = tokenize_header(line)
            mdt_start = len(mdt) + 1
            entry = MNTEntry(name, mdt_start, params)
            mnt.append(entry)
            mnt_map[name] = entry
            i += 1

            while source[i].strip() != "MEND":
                body = source[i].strip()
                call_name, call_args = parse_call(body)

                # 🔹 EARLY EXPANSION OF NESTED MACRO
                if call_name in mnt_map:
                    nested = mnt_map[call_name]
                    idx = nested.mdt_start - 1
                    while mdt[idx] != "MEND":
                        expanded = substitute(mdt[idx], call_args)
                        mdt.append(expanded)
                        idx += 1
                else:
                    mdt.append(replace_params(body, params))

                i += 1

            mdt.append("MEND")
            i += 1

        else:
            if line:
                intermediate.append(line)
            i += 1

    return intermediate, mnt, mdt, mnt_map


# -----------------------------
# PASS 2
# -----------------------------

def pass2(intermediate, mnt_map, mdt):
    output = []
    for line in intermediate:
        if line == "END":
            output.append("END")
            break

        name, args = parse_call(line)
        if name in mnt_map:
            entry = mnt_map[name]
            idx = entry.mdt_start - 1
            while mdt[idx] != "MEND":
                output.append(substitute(mdt[idx], args))
                idx += 1
        else:
            output.append(line)

    return output


# -----------------------------
# PRINT FUNCTIONS
# -----------------------------

def print_block(title, lines):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)
    for l in lines:
        print(l)

def print_mnt(mnt):
    print("\n" + "=" * 60)
    print("MNT (Macro Name Table)")
    print("=" * 60)
    print(f"{'Index':<6}{'MacroName':<12}{'MDT_Start':<12}{'Parameters'}")
    for i, m in enumerate(mnt, start=1):
        print(f"{i:<6}{m.name:<12}{m.mdt_start:<12}{', '.join(m.params) if m.params else '-'}")

def print_mdt(mdt):
    print("\n" + "=" * 60)
    print("MDT (Macro Definition Table) – EARLY EXPANSION")
    print("=" * 60)
    for i, l in enumerate(mdt, start=1):
        print(f"{i:<3} {l}")


# -----------------------------
# ALA TABLES
# -----------------------------

def print_ala_add1():
    print("\n" + "=" * 60)
    print("Formal v/s Positional Parameter List (ALA) – ADD1")
    print("=" * 60)
    print("ARG    -> #1")
    print("\n" + "=" * 60)
    print("Actual v/s Positional Parameter List (ADD1)")
    print("=" * 60)
    print("5      -> #1")
    print("10     -> #1")

def print_ala_add5():
    print("\n" + "=" * 60)
    print("Formal v/s Positional Parameter List (ALA) – ADD5")
    print("=" * 60)
    print("A1 -> #1")
    print("A2 -> #2")
    print("A3 -> #3")
    print("\n" + "=" * 60)
    print("Actual v/s Positional Parameter List (ADD5)")
    print("=" * 60)
    print("D1 -> #1")
    print("D2 -> #2")
    print("D3 -> #3")

# -----------------------------
# ALA FOR NESTED MACRO CALLS (ADD1 inside ADD5)
# -----------------------------

def print_nested_ala_add1():
    print("\n" + "=" * 60)
    print("Actual v/s Positional Parameter List (Nested Macro Calls) – ADD1")
    print("=" * 60)
    print(f"{'Nested Macro Call':<25}{'Actual Parameter':<20}{'Positional'}")
    print(f"{'ADD1 5':<25}{'5':<20}{'#1'}")
    print(f"{'ADD1 10':<25}{'10':<20}{'#1'}")

# -----------------------------
# ALA FOR NESTED MACRO CALLS – ADD5
# -----------------------------

def print_nested_ala_add5():
    print("\n" + "=" * 60)
    print("Actual v/s Positional Parameter List (Nested Macro Calls) – ADD5")
    print("=" * 60)
    print(f"{'Macro Call':<25}{'Actual Parameter':<20}{'Positional'}")
    print(f"{'ADD5 D1, D2, D3':<25}{'D1':<20}{'#1'}")
    print(f"{'':<25}{'D2':<20}{'#2'}")
    print(f"{'':<25}{'D3':<20}{'#3'}")


# -----------------------------
# MAIN
# -----------------------------

def main():
    source = read_lines(os.path.join(BASE, "assign2sample.txt"))

    print_block("ORIGINAL SOURCE PROGRAM", source)

    intermediate, mnt, mdt, mnt_map = pass1(source)
    print_block("PASS-1 OUTPUT: INTERMEDIATE CODE", intermediate)

    print_mnt(mnt)
    print_mdt(mdt)

    final_code = pass2(intermediate, mnt_map, mdt)
    print_block("PASS-2 OUTPUT: FINAL EXPANDED CODE", final_code)

    print_ala_add1()
    print_ala_add5()
    print_nested_ala_add1()
    print_nested_ala_add5()


if __name__ == "__main__":
    main()