import re
import pandas as pd


def process_mmgbsa(filepath):
    # Try different encodings in case the .dat file was generated on Windows or Linux
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()
    except UnicodeDecodeError:
        with open(filepath, "r", encoding="cp1252") as f:
            lines = f.read().splitlines()

    # Find the LAST "Delta (Complex - Receptor - Ligand):" block
    start = None
    for i in range(len(lines) - 1, -1, -1):
        if "Delta (Complex - Receptor - Ligand):" in lines[i]:
            start = i
            break

    if start is None:
        raise ValueError("Could not find the final Delta section in the .dat file")

    # Keep only this section
    section = lines[start:]
    text = "\n".join(section)

    # Find the table header
    table_lines = text.splitlines()
    header_idx = None
    for i, line in enumerate(table_lines):
        if line.strip().startswith("Energy Component"):
            header_idx = i
            break

    if header_idx is None:
        raise ValueError("Could not find the energy table header")

    rows = []
    for line in table_lines[header_idx + 1:]:
        s = line.strip()
        
        # Skip empty lines, separator lines (----), and repeated headers
        if not s or s.startswith("-") or s.startswith("Energy Component"):
            continue

        # Split on 2+ whitespace to separate the 8 columns
        parts = re.split(r"\s{2,}", s)
        
        # We need at least the first 4 columns (Component, Average, SD(Prop.), SD)
        if len(parts) < 4:
            continue

        component = parts[0]
        try:
            avg = float(parts[1])
            sd_prop = float(parts[2])
            sd = float(parts[3])
            sem_prop = float(parts[4]) if len(parts) > 4 else None
            sem = float(parts[5]) if len(parts) > 5 else None
            block_sd = float(parts[6]) if len(parts) > 6 else None
            block_sem = float(parts[7]) if len(parts) > 7 else None
        except (ValueError, IndexError):
            continue

        rows.append({
            "Component": component,
            "Average": avg,
            "SD(Prop.)": sd_prop,
            "SD": sd,
            "SEM(Prop.)": sem_prop,
            "SEM": sem,
            "Block SD": block_sd,
            "Block SEM": block_sem,
        })

    # Strip the Delta (Δ) symbol from the component names for cleaner plotting/lookup
    rows = [{**r, "Component": r["Component"].replace("Δ", "")} for r in rows]

    df_energy = pd.DataFrame(rows).set_index("Component")
    print(df_energy)

    # Get the binding free energy
    if "TOTAL" in df_energy.index:
        delta_total = df_energy.loc["TOTAL", "Average"]
        print(f"\nΔTOTAL = {delta_total}")
    else:
        print("\nCould not find TOTAL in the parsed table.")

    return df_energy
