import matplotlib.pyplot as plt
import pandas as pd

def plot_decomp(df_decomp):
    # 1. Exclude the ligand and keep residue numbers
    df_clean = df_decomp[~df_decomp["Residue"].str.startswith("L::")].copy()
    
    # R::ILE:78 splits to ['R', '', 'ILE', '78'], so we need index 2 (name) and 3 (number)
    df_clean["Residue"] = df_clean["Residue"].apply(
        lambda x: x.split(":")[2] + x.split(":")[3]
    )

    # 2. Select columns, sort by TOTAL energy
    cols_to_plot = ["Electrostatic", "van der Waals", "TOTAL"]
    plot_df = df_clean.set_index("Residue")[cols_to_plot]
    plot_df = plot_df.sort_values("TOTAL")
    
    # 3. Set up the plot
    fig, ax = plt.subplots(figsize=(14, 6))
    
    # 4. Plot the grouped bar chart
    plot_df.plot(
        kind="bar",
        ax=ax,
        width=0.8,
        color=["#d62728", "#1f77b4", "#2ca02c"], 
        edgecolor="black",
        linewidth=0.5
    )
    
    # 5. Formatting
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title("Per-Residue Energy Decomposition (Protein Only)", fontsize=16, pad=15, fontweight="bold")
    ax.set_xlabel("Residue", fontsize=14, fontweight="bold")
    ax.set_ylabel("Energy (kcal/mol)", fontsize=14, fontweight="bold")
    
    plt.xticks(rotation=45, ha="right", fontsize=12, fontweight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    
    # 6. Legend outside
    ax.legend(
        title="Energy Component", 
        loc="upper left", 
        bbox_to_anchor=(1.01, 1), 
        framealpha=0.9
    )
    
    plt.tight_layout()
    plt.show()
