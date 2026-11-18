"""
Render high-resolution cartoon avatar PNGs for all 20 Rajasthan Royals players using Matplotlib & PIL,
overwriting the old mismatched editorial photos so BOTH .svg and .png are guaranteed to be the
correct, stylized cartoon avatars with accurate names, ranks, roles, and RR colors.
"""

import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image

PLAYERS = [
    {"id": 37052, "name": "Naman Dhir", "role": "Finisher / Hitter", "rank": 1, "type": "BATTER", "accent": "#EA1A85", "jersey": "23"},
    {"id": 4703, "name": "Rishabh Pant", "role": "Wicketkeeper-Batter", "rank": 2, "type": "BATTER", "accent": "#004BA0", "jersey": "17"},
    {"id": 20702, "name": "Tristan Stubbs", "role": "360° Finisher", "rank": 3, "type": "BATTER", "accent": "#EA1A85", "jersey": "30"},
    {"id": 4391, "name": "Liam Livingstone", "role": "Power All-Rounder", "rank": 4, "type": "BATTER", "accent": "#004BA0", "jersey": "24"},
    {"id": 2533, "name": "Najibullah Zadran", "role": "Middle Power Hitter", "rank": 5, "type": "BATTER", "accent": "#EA1A85", "jersey": "05"},
    {"id": 2877, "name": "Vijay Shankar", "role": "Crisis Stabilizer", "rank": 6, "type": "BATTER", "accent": "#004BA0", "jersey": "59"},
    {"id": 2921, "name": "Fakhar Zaman", "role": "Top-Order Aggressor", "rank": 7, "type": "BATTER", "accent": "#EA1A85", "jersey": "39"},
    {"id": 50284, "name": "Vaibhav Sooryavanshi", "role": "Teen Prodigy", "rank": 8, "type": "BATTER", "accent": "#004BA0", "jersey": "08"},
    {"id": 4708, "name": "Rinku Singh", "role": "Clutch Finisher", "rank": 9, "type": "BATTER", "accent": "#EA1A85", "jersey": "35"},
    {"id": 2984, "name": "Sikandar Raza", "role": "Pressure All-Rounder", "rank": 10, "type": "BATTER", "accent": "#004BA0", "jersey": "21"},

    {"id": 2490, "name": "Mohammad Nawaz", "role": "Left-Arm Orthodox", "rank": 1, "type": "BOWLER", "accent": "#004BA0", "jersey": "07"},
    {"id": 5979, "name": "Abrar Ahmed", "role": "Mystery Spinner", "rank": 2, "type": "BOWLER", "accent": "#EA1A85", "jersey": "40"},
    {"id": 34485, "name": "Sufiyan Muqeem", "role": "Left-Arm Wrist-Spin", "rank": 3, "type": "BOWLER", "accent": "#004BA0", "jersey": "27"},
    {"id": 781, "name": "Sunil Narine", "role": "Mystery Squeeze", "rank": 4, "type": "BOWLER", "accent": "#EA1A85", "jersey": "74"},
    {"id": 4101, "name": "Mitchell Santner", "role": "Left-Arm Controller", "rank": 5, "type": "BOWLER", "accent": "#004BA0", "jersey": "13"},
    {"id": 22471, "name": "Matthew Humphreys", "role": "Left-Arm Dart", "rank": 6, "type": "BOWLER", "accent": "#EA1A85", "jersey": "19"},
    {"id": 2382, "name": "Jamie Overton", "role": "Enforcer Fast", "rank": 7, "type": "BOWLER", "accent": "#004BA0", "jersey": "44"},
    {"id": 3644, "name": "Kuldeep Yadav", "role": "Left-Arm Chinaman", "rank": 8, "type": "BOWLER", "accent": "#EA1A85", "jersey": "23"},
    {"id": 4926, "name": "Shadab Khan", "role": "Leg-Break Master", "rank": 9, "type": "BOWLER", "accent": "#004BA0", "jersey": "29"},
    {"id": 6355, "name": "Shaheen Afridi", "role": "Elite Strike Pace", "rank": 10, "type": "BOWLER", "accent": "#EA1A85", "jersey": "10"}
]

def render_cartoon_png(p, output_path):
    fig, ax = plt.subplots(figsize=(6, 6), dpi=100)
    fig.patch.set_facecolor('#040814')
    ax.set_facecolor('#040814')
    ax.set_xlim(0, 400)
    ax.set_ylim(0, 400)
    ax.axis('off')

    # Radial/concentric background rings
    accent = p["accent"]
    for r in [180, 150, 120, 90]:
        circ = patches.Circle((200, 200), r, fill=False, edgecolor=accent, alpha=0.12, linewidth=1.5, linestyle='--')
        ax.add_patch(circ)

    # Glow aura behind character
    aura = patches.Circle((200, 210), 110, facecolor=accent, alpha=0.18)
    ax.add_patch(aura)

    # Cartoon Torso / Jersey (Official RR Kit in Pink/Blue)
    jersey_pts = [[90, 0], [115, 120], [150, 160], [250, 160], [285, 120], [310, 0]]
    jersey = patches.Polygon(jersey_pts, closed=True, facecolor='#EA1A85', edgecolor='#002B7F', linewidth=4)
    ax.add_patch(jersey)

    # Blue Collar
    collar_pts = [[160, 160], [200, 110], [240, 160]]
    collar = patches.Polygon(collar_pts, closed=True, facecolor='#004BA0', edgecolor='#D4AF37', linewidth=3)
    ax.add_patch(collar)

    # RR Monogram on chest
    ax.text(200, 65, "ROYALS", fontsize=15, fontweight='black', color='#FFFFFF', ha='center', va='center', fontfamily='sans-serif')
    ax.text(200, 40, f"#{p['jersey']}", fontsize=18, fontweight='bold', color='#D4AF37', ha='center', va='center', fontfamily='monospace')

    # Neck
    neck = patches.Rectangle((175, 155), 50, 35, facecolor='#E0A97E', edgecolor='#1E1E1E', linewidth=3)
    ax.add_patch(neck)

    # Cartoon Head
    head = patches.Ellipse((200, 230), 100, 115, facecolor='#E0A97E', edgecolor='#1E1E1E', linewidth=4)
    ax.add_patch(head)

    # Ears
    ax.add_patch(patches.Circle((145, 230), 12, facecolor='#E0A97E', edgecolor='#1E1E1E', linewidth=3))
    ax.add_patch(patches.Circle((255, 230), 12, facecolor='#E0A97E', edgecolor='#1E1E1E', linewidth=3))

    # Eyes & Glint
    ax.add_patch(patches.Ellipse((178, 240), 16, 20, facecolor='#FFFFFF', edgecolor='#1E1E1E', linewidth=3))
    ax.add_patch(patches.Ellipse((222, 240), 16, 20, facecolor='#FFFFFF', edgecolor='#1E1E1E', linewidth=3))
    ax.add_patch(patches.Circle((180, 240), 6, facecolor='#1E293B'))
    ax.add_patch(patches.Circle((224, 240), 6, facecolor='#1E293B'))
    ax.add_patch(patches.Circle((182, 243), 2.5, facecolor='#FFFFFF'))
    ax.add_patch(patches.Circle((226, 243), 2.5, facecolor='#FFFFFF'))

    # Eyebrows
    ax.plot([165, 190], [255, 250], color='#111827', linewidth=4, solid_capstyle='round')
    ax.plot([235, 210], [255, 250], color='#111827', linewidth=4, solid_capstyle='round')

    # Determined Smile
    arc_x = [182, 200, 218]
    arc_y = [205, 198, 205]
    ax.plot(arc_x, arc_y, color='#1E1E1E', linewidth=4, solid_capstyle='round')

    # Helmet (Batters) vs Cap / Hair (Bowlers)
    if p["type"] == "BATTER":
        # Batting Helmet using Wedge
        helm = patches.Wedge((200, 240), 58, 0, 180, facecolor='#003580', edgecolor='#001F4D', linewidth=4)
        ax.add_patch(helm)
        # Visor Grill
        ax.plot([155, 200, 245], [235, 222, 235], color='#D4AF37', linewidth=4)
        ax.plot([155, 200, 245], [215, 202, 215], color='#D4AF37', linewidth=4)
        ax.plot([200, 200], [250, 202], color='#D4AF37', linewidth=3)
        # Cricket Bat in background
        bat = patches.Rectangle((290, 160), 18, 140, angle=-25, facecolor='#E2BA73', edgecolor='#78350F', linewidth=3)
        ax.add_patch(bat)
    else:
        # Bowler Cap with RR Crown using Wedge
        cap = patches.Wedge((200, 245), 58, 0, 180, facecolor='#EA1A85', edgecolor='#003580', linewidth=4)
        ax.add_patch(cap)
        ax.plot([140, 260], [245, 245], color='#004BA0', linewidth=6, solid_capstyle='round')
        ax.text(200, 270, "★", fontsize=14, color='#D4AF37', ha='center', va='center')
        # Cricket Seam Ball
        ball = patches.Circle((325, 270), 24, facecolor='#DC2626', edgecolor='#991B1B', linewidth=3)
        ax.add_patch(ball)
        ax.plot([305, 345], [270, 270], color='#FFFFFF', linewidth=3, linestyle='--')

    # Monad Pill Header: Rank & Role
    rank_pill = patches.FancyBboxPatch((20, 350), 120, 32, boxstyle="round,pad=3", facecolor='#040814', edgecolor='#EA1A85', linewidth=2)
    ax.add_patch(rank_pill)
    ax.text(80, 366, f"RANK #{p['rank']:02d}", fontsize=11, fontweight='black', color='#FFFFFF', ha='center', va='center', fontfamily='monospace')

    role_pill = patches.FancyBboxPatch((250, 350), 130, 32, boxstyle="round,pad=3", facecolor='#004BA0', edgecolor='#38BDF8', linewidth=1.5)
    ax.add_patch(role_pill)
    ax.text(315, 366, p['type'], fontsize=11, fontweight='black', color='#FFFFFF', ha='center', va='center', fontfamily='monospace')

    # Bottom Identity Banner
    id_banner = patches.Rectangle((0, 0), 400, 52, facecolor='#030712', edgecolor='#D4AF37', linewidth=1.5)
    ax.add_patch(id_banner)
    ax.text(200, 32, p['name'], fontsize=16, fontweight='black', color='#FFFFFF', ha='center', va='center', fontfamily='sans-serif')
    ax.text(200, 14, p['role'].upper(), fontsize=9, fontweight='bold', color='#F472B6', ha='center', va='center', fontfamily='monospace')

    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.savefig(output_path, dpi=100, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()

def main():
    out_dir = os.path.join("dashboard", "assets", "images", "players")
    for p in PLAYERS:
        png_path = os.path.join(out_dir, f"{p['id']}.png")
        render_cartoon_png(p, png_path)
        print(f"Rendered cartoon avatar PNG: {p['name']} -> {p['id']}.png ({os.path.getsize(png_path):,} bytes)")

if __name__ == "__main__":
    main()
