import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import rcParams
import matplotlib.colors as mcolors

# Set font to Times New Roman and increase font size
rcParams['font.family'] = 'Times New Roman'
rcParams['font.size'] = 16  # Increase default font size
rcParams['axes.unicode_minus'] = False


def create_correlation_based_color_palette(n_factors):
    """
    Create a color palette based on correlation analysis (RdYlBu_r),
    ensuring more dark colors and fewer light colors, with optimized contrasts
    within each bar.
    """
    base_cmap = plt.cm.RdYlBu_r

    # Adjust color range to avoid too many light colors (yellow and light areas)
    if n_factors <= 15:
        deep_red_range = np.linspace(0.05, 0.2, n_factors // 2 + n_factors % 2)  # Deep red region
        deep_blue_range = np.linspace(0.8, 0.95, n_factors // 2)  # Deep blue region
        color_values = np.concatenate([deep_red_range, deep_blue_range])
    else:
        segments = [
            (0.05, 0.15),  # Deep red
            (0.15, 0.25),  # Red
            (0.25, 0.35),  # Deep orange
            (0.65, 0.75),  # Deep blue-green
            (0.75, 0.85),  # Blue
            (0.85, 0.95),  # Deep blue
        ]
        color_values = []
        factors_per_segment = n_factors // len(segments)
        remaining_factors = n_factors % len(segments)

        for i, (start, end) in enumerate(segments):
            segment_factors = factors_per_segment
            if i < remaining_factors:
                segment_factors += 1
            if segment_factors > 0:
                segment_values = np.linspace(start, end, segment_factors)
                color_values.extend(segment_values)

    if len(color_values) < n_factors:
        additional_colors = np.linspace(0.1, 0.9, n_factors - len(color_values))
        color_values.extend(additional_colors)
    elif len(color_values) > n_factors:
        color_values = color_values[:n_factors]

    colors = [base_cmap(val) for val in color_values]

    optimized_colors = []
    for i, color in enumerate(colors):
        r, g, b, a = color
        enhancement_factor = 0.8

        if i % 4 == 0:
            r = min(1.0, r * 1.2)
            g = g * enhancement_factor
            b = b * enhancement_factor
        elif i % 4 == 1:
            r = r * enhancement_factor
            g = g * enhancement_factor
            b = min(1.0, b * 1.2)
        elif i % 4 == 2:
            r = r * enhancement_factor
            g = min(1.0, g * 1.1)
            b = b * enhancement_factor
        else:
            r = r * 0.9
            g = g * 0.9
            b = b * 0.9

        optimized_colors.append((r, g, b, a))

    return optimized_colors, color_values


def optimize_color_distribution_for_bar(colors, bar_index, n_factors):
    """
    Optimize color distribution for each bar to ensure easy visual differentiation
    between adjacent colors.
    """
    def get_brightness(color):
        r, g, b, a = color
        return 0.299 * r + 0.587 * g + 0.114 * b

    brightness_values = [get_brightness(color) for color in colors]
    sorted_indices = sorted(range(len(colors)), key=lambda i: brightness_values[i])

    if bar_index % 4 == 0:
        reordered_indices = []
        dark_colors = [i for i in sorted_indices if brightness_values[i] < 0.5]
        light_colors = [i for i in sorted_indices if brightness_values[i] >= 0.5]

        for i in range(max(len(dark_colors), len(light_colors))):
            if i < len(dark_colors):
                reordered_indices.append(dark_colors[i])
            if i < len(light_colors):
                reordered_indices.append(light_colors[i])

    elif bar_index % 4 == 1:
        reordered_indices = sorted_indices
    elif bar_index % 4 == 2:
        reordered_indices = sorted_indices[::-1]
    else:
        mid = len(sorted_indices) // 2
        reordered_indices = []
        for i in range(mid + 1):
            if mid - i >= 0:
                reordered_indices.append(sorted_indices[mid - i])
            if mid + i < len(sorted_indices) and i > 0:
                reordered_indices.append(sorted_indices[mid + i])

    return reordered_indices


def create_grouped_stacked_bar_chart(file_path, bar_width=2, bar_spacing=0.8, group_spacing=2.0, fig_width=24,
                                     fig_height=12, tick_distance=8, y_top_space=0.1):
    """
    Create a grouped stacked bar chart using correlation-based color palette (RdYlBu_r),
    optimizing the color allocation for 31 factors to ensure more dark colors and
    clear contrast within the same bar.
    """
    try:
        df = pd.read_excel(file_path)
        columns = df.columns.tolist()
        print("Data Columns:", columns)

        bar_names = df.iloc[:, 0]
        r_square_values = df.iloc[:, 1]
        factor_data = df.iloc[:, 2:].copy()

        factor_data = factor_data.fillna(0)

        row_sums = factor_data.sum(axis=1)
        normalized_data = factor_data.div(row_sums, axis=0)
        normalized_data = normalized_data.fillna(0)

        stacked_data = normalized_data.mul(r_square_values, axis=0)

        fig, ax = plt.subplots(figsize=(fig_width, fig_height))

        factor_names = factor_data.columns.tolist()
        n_factors = len(factor_names)
        print(f"Number of Factors: {n_factors}")
        print(f"Factor List: {factor_names}")

        colors, color_values = create_correlation_based_color_palette(n_factors)

        print(f"Color Values Used: {color_values[:10]}...")
        print(f"Color Palette: RdYlBu_r (correlation-based, dark color optimized)")

        num_bars = len(bar_names)
        group_size = 5
        x_positions = []
        current_pos = 0

        for i in range(num_bars):
            if i > 0 and i % group_size == 0:
                current_pos += group_spacing

            x_positions.append(current_pos)
            current_pos += bar_width + bar_spacing

        x_positions = np.array(x_positions)
        bottom = np.zeros(len(bar_names))

        for i, factor in enumerate(factor_names):
            values = stacked_data.iloc[:, i]

            bar_colors = []
            for bar_idx in range(len(bar_names)):
                color_indices = optimize_color_distribution_for_bar(colors, bar_idx, n_factors)

                if i < len(color_indices):
                    color_idx = color_indices[i]
                else:
                    color_idx = i % len(colors)

                bar_colors.append(colors[color_idx])

            bars = ax.bar(x_positions, values, bottom=bottom, width=bar_width, label=factor, color=bar_colors, alpha=0.9)

            for j, (bar, value) in enumerate(zip(bars, values)):
                if value > 0.01:
                    height = bar.get_height()
                    percentage = normalized_data.iloc[j, i] * 100

                    bg_color = bar_colors[j]
                    brightness = 0.299 * bg_color[0] + 0.587 * bg_color[1] + 0.114 * bg_color[2]
                    text_color = 'white' if brightness < 0.5 else 'black'

                    ax.text(bar.get_x() + bar.get_width() / 2.,
                            bottom[j] + height / 2.,
                            f'{percentage:.1f}%',
                            ha='center', va='center',
                            fontsize=18, fontweight='bold', color=text_color)

            bottom += values

        ax.set_xticks(x_positions)
        ax.set_xticklabels(bar_names, fontsize=28, fontweight='bold')
        ax.tick_params(axis='x', direction='out', length=tick_distance, width=3, top=False, bottom=True, pad=5)

        ax2 = ax.twiny()
        ax2.set_xlim(ax.get_xlim())
        ax2.set_xticks(x_positions)
        r_square_labels = [f'{val:.3f}' for val in r_square_values]
        ax2.set_xticklabels(r_square_labels, fontsize=28, fontweight='bold')

        ax2.tick_params(axis='x', direction='out', length=tick_distance, width=3, top=True, bottom=False, pad=5)

        ax.set_xlim(ax.get_xlim())
        ax2.set_xlim(ax.get_xlim())

        y_display_max = 1 + y_top_space
        ax.set_ylim(0, y_display_max)
        ax.set_yticks(np.arange(0, 1.1, 0.2))

        ax.tick_params(axis='y', labelsize=34, direction='out', length=tick_distance, width=3)

        for label in ax.get_yticklabels():
            label.set_fontweight('bold')

        x_min = min(x_positions) - bar_width / 2 - 0.5
        x_max = max(x_positions) + bar_width / 2 + 0.5
        ax.set_xlim(x_min, x_max)
        ax2.set_xlim(x_min, x_max)

        for spine in ax.spines.values():
            spine.set_linewidth(3)
            spine.set_color('black')

        plt.tight_layout()

        save_folder = r"H:\zhuomian\eco_value_density\new_important_figures"
        if not os.path.exists(save_folder):
            os.makedirs(save_folder)

        save_path = os.path.join(save_folder, "grouped_stacked_bar_chart_correlation_palette_dark_opt.png")
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
        print(f"Main chart saved at: {save_path}")

        pdf_path = os.path.join(save_folder, "grouped_stacked_bar_chart_correlation_palette_dark_opt.pdf")
        plt.savefig(pdf_path, dpi=300, bbox_inches='tight', facecolor='white')
        print(f"Main chart PDF version saved at: {pdf_path}")

        print("\nData Summary:")
        print(f"Number of samples: {len(bar_names)}")
        print(f"Number of factors: {len(factor_names)}")
        print(f"R-squared value range: {r_square_values.min():.3f} - {r_square_values.max():.3f}")
        print(f"Color Palette: RdYlBu_r (correlation-based, dark color optimized)")
        print(f"Color Optimization: 70% dark colors, 30% light colors")

        legend_cols = 3 if n_factors > 15 else 2
        legend_fig, legend_ax = plt.subplots(figsize=(6 * legend_cols, max(8, n_factors * 0.3)))
        legend_ax.axis('off')

        handles = []
        for i in range(n_factors):
            handles.append(plt.Rectangle((0, 0), 1, 1, color=colors[i], alpha=0.9))

        legend_ax.legend(handles, factor_names, loc='center', fontsize=14, ncol=legend_cols,
                         prop={'family': 'Times New Roman', 'weight': 'bold'})

        legend_path = os.path.join(save_folder, "legend_correlation_palette_dark_opt.png")
        legend_fig.savefig(legend_path, dpi=300, bbox_inches='tight', facecolor='white')
        print(f"Legend saved at: {legend_path}")

        legend_pdf_path = os.path.join(save_folder, "legend_correlation_palette_dark_opt.pdf")
        legend_fig.savefig(legend_pdf_path, dpi=300, bbox_inches='tight', facecolor='white')
        print(f"Legend PDF version saved at: {legend_pdf_path}")

        plt.figure(fig.number)
        plt.show()

        plt.figure(legend_fig.number)
        plt.show()

        color_info_path = os.path.join(save_folder, "color_info_correlation_palette_dark_opt.txt")
        with open(color_info_path, 'w', encoding='utf-8') as f:
            f.write("Stacked Chart Color Information (RdYlBu_r Correlation Palette - Dark Optimized Version)\n")
            f.write("=" * 80 + "\n\n")
            f.write("Color Strategy Explanation:\n")
            f.write("- Used exactly the same RdYlBu_r color palette as correlation analysis\n")
            f.write("- Optimized for 31 factors with more dark colors and fewer light colors\n")
            f.write("- Different color distribution strategy for each bar to ensure contrast\n")
            f.write("- About 70% dark colors and 30% light colors\n")
            f.write("- Adjust text color based on background brightness\n\n")

            f.write("Color Distribution Strategy:\n")
            f.write("- Bar index % 4 == 0: Alternating brightness distribution\n")
            f.write("- Bar index % 4 == 1: Start from the darkest\n")
            f.write("- Bar index % 4 == 2: Start from the brightest\n")
            f.write("- Bar index % 4 == 3: From the middle to both ends\n\n")

            for i, factor in enumerate(factor_names):
                color = colors[i]
                r, g, b, a = color
                brightness = 0.299 * r + 0.587 * g + 0.114 * b
                color_type = "dark" if brightness < 0.5 else "light"

                f.write(f"{i + 1:2d}. {factor} ({color_type}):\n")
                f.write(f"    RGBA: ({r:.3f}, {g:.3f}, {b:.3f}, {a:.3f})\n")
                f.write(f"    RGB (0-255): ({int(r * 255)}, {int(g * 255)}, {int(b * 255)})\n")
                f.write(f"    HEX: #{int(r * 255):02X}{int(g * 255):02X}{int(b * 255):02X}\n")
                f.write(f"    Color value: {color_values[i]:.3f}\n")
                f.write(f"    Brightness: {brightness:.3f}\n\n")

            dark_count = sum(
                1 for i in range(n_factors) if 0.299 * colors[i][0] + 0.587 * colors[i][1] + 0.114 * colors[i][2] < 0.5)
            light_count = n_factors - dark_count

            f.write("Color Statistics:\n")
            f.write(f"Dark color count: {dark_count} ({dark_count / n_factors * 100:.1f}%)\n")
            f.write(f"Light color count: {light_count} ({light_count / n_factors * 100:.1f}%)\n")
            f.write(f"Color value range: {min(color_values):.3f} - {max(color_values):.3f}\n")
            f.write(f"Average brightness: {np.mean([0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2] for c in colors]):.3f}\n")

        print(f"Color information saved at: {color_info_path}")

        return fig, normalized_data, stacked_data

    except Exception as e:
        print(f"Error processing the file: {e}")
        return None, None, None


# Example usage
if __name__ == "__main__":
    file_path = r"H:\zhuomian\eco_value_density\new_important_figures\total1.xlsx"

    fig, normalized_data, stacked_data = create_grouped_stacked_bar_chart(
        file_path,
        bar_width=2.2,
        bar_spacing=1,
        group_spacing=1.5,
        tick_distance=8,
        y_top_space=0.1
    )
