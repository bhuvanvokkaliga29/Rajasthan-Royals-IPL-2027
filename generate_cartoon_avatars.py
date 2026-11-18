"""
Generate custom ultra-premium cricket cartoon vector avatars for all 20 Rajasthan Royals finalists.
Each avatar features a stylized cartoon cricket character in Rajasthan Royals kit (Pink & Royal Blue),
tailored by player role (explosive batter with helmet/bat, spin bowler gripping seam, pace bowler in delivery stride),
with custom jersey numbers, facial features/hair/beards, dynamic action elements, and player name badges.
"""

import os
import json

# Final 20 Player specifications for custom cartoon avatar generation
PLAYERS = [
    # --- BATTERS ---
    {
        "id": 37052, "name": "Naman Dhir", "role": "Finisher / Hitter", "rank": 1, "type": "batter",
        "jersey": "23", "skin": "#E0A97E", "hair": "#1C1917", "hair_style": "short_fade", "facial_hair": "stubble",
        "gear": "helmet_grill", "pose": "pull_shot", "bg_accent": "#EA1A85"
    },
    {
        "id": 4703, "name": "Rishabh Pant", "role": "Wicketkeeper-Batter", "rank": 2, "type": "batter",
        "jersey": "17", "skin": "#DDA175", "hair": "#1C1917", "hair_style": "spiky", "facial_hair": "beard",
        "gear": "wk_keeping_helmet", "pose": "helicopter_shot", "bg_accent": "#004BA0"
    },
    {
        "id": 20702, "name": "Tristan Stubbs", "role": "360° Finisher", "rank": 3, "type": "batter",
        "jersey": "30", "skin": "#F8D5B8", "hair": "#78350F", "hair_style": "swept_blond", "facial_hair": "clean",
        "gear": "modern_helmet", "pose": "reverse_sweep", "bg_accent": "#EA1A85"
    },
    {
        "id": 4391, "name": "Liam Livingstone", "role": "Power All-Rounder", "rank": 4, "type": "batter",
        "jersey": "24", "skin": "#F4CBAB", "hair": "#92400E", "hair_style": "comb_over", "facial_hair": "stubble",
        "gear": "modern_helmet", "pose": "monstrous_six", "bg_accent": "#004BA0"
    },
    {
        "id": 2533, "name": "Najibullah Zadran", "role": "Middle Power Hitter", "rank": 5, "type": "batter",
        "jersey": "05", "skin": "#D39669", "hair": "#0F172A", "hair_style": "short_crop", "facial_hair": "full_beard",
        "gear": "helmet_grill", "pose": "slog_sweep", "bg_accent": "#EA1A85"
    },
    {
        "id": 2877, "name": "Vijay Shankar", "role": "Crisis Stabilizer", "rank": 6, "type": "batter",
        "jersey": "59", "skin": "#CE8D5A", "hair": "#1E293B", "hair_style": "neat_part", "facial_hair": "full_beard",
        "gear": "helmet_grill", "pose": "straight_drive", "bg_accent": "#004BA0"
    },
    {
        "id": 2921, "name": "Fakhar Zaman", "role": "Top-Order Aggressor", "rank": 7, "type": "batter",
        "jersey": "39", "skin": "#D89968", "hair": "#1C1917", "hair_style": "crew_cut", "facial_hair": "stubble",
        "gear": "helmet_grill", "pose": "loft_cover_drive", "bg_accent": "#EA1A85"
    },
    {
        "id": 50284, "name": "Vaibhav Sooryavanshi", "role": "Teen Prodigy Finisher", "rank": 8, "type": "batter",
        "jersey": "08", "skin": "#CD8C58", "hair": "#09090B", "hair_style": "youthful_crop", "facial_hair": "clean",
        "gear": "youth_helmet", "pose": "punchy_cut", "bg_accent": "#004BA0"
    },
    {
        "id": 4708, "name": "Rinku Singh", "role": "Clutch Chase Finisher", "rank": 9, "type": "batter",
        "jersey": "35", "skin": "#D59263", "hair": "#18181B", "hair_style": "strong_jaw_fade", "facial_hair": "full_beard",
        "gear": "helmet_grill", "pose": "clutch_six_finish", "bg_accent": "#EA1A85"
    },
    {
        "id": 2984, "name": "Sikandar Raza", "role": "Pressure All-Rounder", "rank": 10, "type": "batter",
        "jersey": "21", "skin": "#CE8B5B", "hair": "#1C1917", "hair_style": "short_fade", "facial_hair": "groomed_beard",
        "gear": "helmet_grill", "pose": "ramp_scoop", "bg_accent": "#004BA0"
    },

    # --- BOWLERS ---
    {
        "id": 2490, "name": "Mohammad Nawaz", "role": "Left-Arm Orthodox", "rank": 1, "type": "bowler",
        "jersey": "07", "skin": "#DDA175", "hair": "#18181B", "hair_style": "side_part", "facial_hair": "short_beard",
        "gear": "rr_cap", "pose": "orthodox_release", "bg_accent": "#004BA0"
    },
    {
        "id": 5979, "name": "Abrar Ahmed", "role": "Mystery Leg-Spinner", "rank": 2, "type": "bowler",
        "jersey": "40", "skin": "#D59364", "hair": "#111827", "hair_style": "spectacled_crop", "facial_hair": "neat_beard",
        "gear": "sports_glasses", "pose": "carrom_finger_twist", "bg_accent": "#EA1A85"
    },
    {
        "id": 34485, "name": "Sufiyan Muqeem", "role": "Left-Arm Wrist-Spin", "rank": 3, "type": "bowler",
        "jersey": "27", "skin": "#D28E5F", "hair": "#0F172A", "hair_style": "modern_fade", "facial_hair": "stubble",
        "gear": "rr_headband", "pose": "googly_wrist_cock", "bg_accent": "#004BA0"
    },
    {
        "id": 781, "name": "Sunil Narine", "role": "Mystery Spin Squeeze", "rank": 4, "type": "bowler",
        "jersey": "74", "skin": "#8C5832", "hair": "#0A0A0A", "hair_style": "signature_mohawk", "facial_hair": "goatee",
        "gear": "gold_chain", "pose": "mystery_hidden_ball", "bg_accent": "#EA1A85"
    },
    {
        "id": 4101, "name": "Mitchell Santner", "role": "Left-Arm Controller", "rank": 5, "type": "bowler",
        "jersey": "13", "skin": "#F3CBAB", "hair": "#713F12", "hair_style": "wavy_brown", "facial_hair": "clean",
        "gear": "sports_glasses", "pose": "dart_arm_action", "bg_accent": "#004BA0"
    },
    {
        "id": 22471, "name": "Matthew Humphreys", "role": "Tall Left-Arm Dart", "rank": 6, "type": "bowler",
        "jersey": "19", "skin": "#F7D6BD", "hair": "#A16207", "hair_style": "tall_quiff", "facial_hair": "clean",
        "gear": "rr_cap", "pose": "high_release_dart", "bg_accent": "#EA1A85"
    },
    {
        "id": 2382, "name": "Jamie Overton", "role": "Enforcer Fast-Medium", "rank": 7, "type": "bowler",
        "jersey": "44", "skin": "#F4CDB0", "hair": "#92400E", "hair_style": "buzzed_sides", "facial_hair": "rugged_beard",
        "gear": "wrist_strap", "pose": "bouncing_grunt", "bg_accent": "#004BA0"
    },
    {
        "id": 3644, "name": "Kuldeep Yadav", "role": "Left-Arm Chinaman", "rank": 8, "type": "bowler",
        "jersey": "23", "skin": "#D39466", "hair": "#1C1917", "hair_style": "classic_part", "facial_hair": "clean",
        "gear": "rr_cap", "pose": "wrist_spin_flight", "bg_accent": "#EA1A85"
    },
    {
        "id": 4926, "name": "Shadab Khan", "role": "Leg-Break Master", "rank": 9, "type": "bowler",
        "jersey": "29", "skin": "#DA9C6E", "hair": "#0F172A", "hair_style": "styled_pomp", "facial_hair": "sharp_beard",
        "gear": "rr_headband", "pose": "flipper_release", "bg_accent": "#004BA0"
    },
    {
        "id": 6355, "name": "Shaheen Afridi", "role": "Elite Left-Arm Strike", "rank": 10, "type": "bowler",
        "jersey": "10", "skin": "#DB9B6B", "hair": "#111827", "hair_style": "flowing_locks", "facial_hair": "designer_beard",
        "gear": "eagle_celebration", "pose": "yorker_in_swinger", "bg_accent": "#EA1A85"
    }
]

def generate_cartoon_svg(p):
    """
    Creates an ultra-premium, dynamic cartoon vector illustration SVG for each player.
    Features:
    - Glowing neon polygon arena backdrop
    - Cartoon athletic torso in official Rajasthan Royals Pink & Royal Blue jersey with Gold piping
    - Custom facial structure, hair style, facial hair, accessories (glasses, headbands, helmets, chains)
    - Dynamic bat/ball action equipment
    - Emblazoned RR monogram, rank badge, and bold player typography
    """
    is_bat = p["type"] == "batter"
    accent = p["bg_accent"]
    secondary_accent = "#004BA0" if accent == "#EA1A85" else "#EA1A85"
    rank_str = f"#{p['rank']:02d}"
    
    # Glasses accessory for Abrar Ahmed and Mitchell Santner
    glasses_svg = ""
    if p["gear"] == "sports_glasses":
        glasses_svg = """
        <!-- Cartoon Sports Glasses -->
        <rect x="150" y="152" width="42" height="24" rx="6" fill="rgba(0, 75, 160, 0.4)" stroke="#111827" stroke-width="4"/>
        <rect x="208" y="152" width="42" height="24" rx="6" fill="rgba(0, 75, 160, 0.4)" stroke="#111827" stroke-width="4"/>
        <line x1="192" y1="162" x2="208" y2="162" stroke="#111827" stroke-width="4"/>
        <path d="M 150 160 L 138 156 M 250 160 L 262 156" stroke="#111827" stroke-width="3" stroke-linecap="round"/>
        """

    # Headband for Sufiyan & Shadab
    headband_svg = ""
    if p["gear"] == "rr_headband":
        headband_svg = """
        <!-- RR Pink Headband -->
        <path d="M 136 126 C 160 116, 240 116, 264 126 L 266 140 C 240 130, 160 130, 134 140 Z" fill="#EA1A85" stroke="#FFFFFF" stroke-width="2"/>
        <circle cx="200" cy="131" r="4" fill="#D4AF37"/>
        """

    # Helmet vs Cap vs Hair
    headgear_svg = ""
    if is_bat:
        # High-tech Batting Helmet in Royal Blue with Pink & Gold Visor/Grill
        headgear_svg = f"""
        <!-- Cartoon Batting Helmet Shell -->
        <path d="M 132 144 C 128 85, 272 85, 268 144 C 268 160, 262 170, 255 174 L 145 174 C 138 170, 132 160, 132 144 Z" fill="#003580" stroke="#001F4D" stroke-width="4"/>
        <!-- Helmet Peak / Brim -->
        <path d="M 126 142 Q 200 132 274 142 L 278 148 Q 200 138 122 148 Z" fill="#EA1A85"/>
        <!-- Titanium Safety Face Grill -->
        <path d="M 142 168 Q 200 182 258 168 L 255 204 Q 200 220 145 204 Z" fill="none" stroke="#D4AF37" stroke-width="5" stroke-linejoin="round"/>
        <line x1="160" y1="172" x2="162" y2="208" stroke="#D4AF37" stroke-width="4"/>
        <line x1="200" y1="175" x2="200" y2="214" stroke="#D4AF37" stroke-width="4"/>
        <line x1="240" y1="172" x2="238" y2="208" stroke="#D4AF37" stroke-width="4"/>
        <!-- RR Monogram on Helmet -->
        <circle cx="200" cy="112" r="14" fill="#EA1A85" stroke="#FFFFFF" stroke-width="2"/>
        <text x="200" y="117" font-family="'Impact', 'Arial Black', sans-serif" font-size="12" font-weight="900" fill="#FFFFFF" text-anchor="middle">RR</text>
        """
    else:
        # Bowler Hair + Optional Cap
        if p["gear"] == "rr_cap":
            headgear_svg = f"""
            <!-- Rajasthan Royals Bowler Cap -->
            <path d="M 136 138 C 132 94, 268 94, 264 138 Z" fill="#EA1A85" stroke="#003580" stroke-width="3"/>
            <path d="M 124 138 Q 200 126 276 138 L 286 144 Q 200 130 114 144 Z" fill="#004BA0"/>
            <!-- Gold Crown Emblem on Cap -->
            <polygon points="194,122 197,114 200,120 203,114 206,122" fill="#D4AF37"/>
            """
        else:
            # Stylized Hair
            hair_color = p["hair"]
            headgear_svg = f"""
            <!-- Stylized Cartoon Hair -->
            <path d="M 134 146 C 130 80, 270 80, 266 146 C 255 120, 240 108, 200 108 C 160 108, 145 120, 134 146 Z" fill="{hair_color}"/>
            <path d="M 140 110 Q 170 90 200 92 Q 230 90 260 110 Q 235 98 200 100 Q 165 98 140 110 Z" fill="#38BDF8" opacity="0.3"/>
            """

    # Facial Hair (Beard / Stubble / Clean)
    beard_svg = ""
    if p["facial_hair"] in ["full_beard", "sharp_beard", "groomed_beard", "rugged_beard"]:
        beard_svg = f"""
        <!-- Cartoon Beard -->
        <path d="M 148 196 Q 160 236 200 240 Q 240 236 252 196 Q 242 222 200 226 Q 158 222 148 196 Z" fill="#1C1917"/>
        <path d="M 180 204 Q 200 212 220 204" stroke="#1C1917" stroke-width="5" stroke-linecap="round"/>
        """
    elif p["facial_hair"] == "stubble":
        beard_svg = f"""
        <!-- Cartoon Stubble -->
        <path d="M 152 200 Q 164 230 200 234 Q 236 230 248 200" fill="none" stroke="#27272A" stroke-width="4" stroke-dasharray="2,3"/>
        """
    elif p["facial_hair"] == "goatee":
        beard_svg = f"""
        <!-- Signature Goatee -->
        <path d="M 188 206 Q 200 238 212 206 Z" fill="#1C1917"/>
        """

    # Action Equipment (Bat for Batter, Seam Ball for Bowler)
    action_item_svg = ""
    if is_bat:
        # Dynamic Golden-Blade Cricket Bat
        action_item_svg = """
        <!-- Dynamic Cartoon Cricket Bat -->
        <g transform="rotate(-32 300 220)">
            <!-- Handle -->
            <rect x="294" y="90" width="12" height="60" rx="4" fill="#F8FAFC" stroke="#003580" stroke-width="3"/>
            <line x1="294" y1="105" x2="306" y2="105" stroke="#EA1A85" stroke-width="2"/>
            <line x1="294" y1="120" x2="306" y2="120" stroke="#EA1A85" stroke-width="2"/>
            <line x1="294" y1="135" x2="306" y2="135" stroke="#EA1A85" stroke-width="2"/>
            <!-- Blade -->
            <path d="M 288 150 L 312 150 L 316 310 Q 300 324 284 310 Z" fill="#E2BA73" stroke="#854D0E" stroke-width="4"/>
            <!-- Coloured Bat Sticker in RR Pink & Blue -->
            <rect x="292" y="160" width="16" height="70" fill="#EA1A85"/>
            <rect x="292" y="230" width="16" height="25" fill="#004BA0"/>
            <text x="300" y="200" font-family="'Impact', sans-serif" font-size="11" font-weight="900" fill="#FFFFFF" text-anchor="middle" transform="rotate(90 300 200)">ROYALS</text>
        </g>
        <!-- Power Glow Impact Star -->
        <circle cx="340" cy="130" r="14" fill="#FFE500" opacity="0.8"/>
        <polygon points="340,105 344,125 365,130 344,135 340,155 336,135 315,130 336,125" fill="#FFFFFF"/>
        """
    else:
        # Dynamic Seam Cricket Ball with Speed Trajectory
        action_item_svg = """
        <!-- Speed Trajectory Lines -->
        <path d="M 330 250 Q 300 170 330 110" fill="none" stroke="#EA1A85" stroke-width="4" stroke-dasharray="8,6" opacity="0.7"/>
        <path d="M 350 240 Q 320 170 350 120" fill="none" stroke="#38BDF8" stroke-width="3" stroke-dasharray="6,4" opacity="0.8"/>
        <!-- Cartoon White/Red Kookaburra Cricket Ball -->
        <g transform="translate(320, 120)">
            <circle cx="0" cy="0" r="28" fill="#DC2626" stroke="#991B1B" stroke-width="3"/>
            <!-- Spherical 3D shading -->
            <circle cx="-6" cy="-6" r="20" fill="#EF4444" opacity="0.6"/>
            <!-- White Prominent Seam -->
            <path d="M -26 0 Q 0 -16 26 0" fill="none" stroke="#FFFFFF" stroke-width="4"/>
            <path d="M -26 0 Q 0 16 26 0" fill="none" stroke="#FFFFFF" stroke-width="4"/>
            <line x1="-15" y1="-7" x2="-15" y2="7" stroke="#FEF08A" stroke-width="2"/>
            <line x1="-5" y1="-8" x2="-5" y2="8" stroke="#FEF08A" stroke-width="2"/>
            <line x1="5" y1="-8" x2="5" y2="8" stroke="#FEF08A" stroke-width="2"/>
            <line x1="15" y1="-7" x2="15" y2="7" stroke="#FEF08A" stroke-width="2"/>
            <!-- Spin Glow -->
            <circle cx="0" cy="0" r="32" fill="none" stroke="#FFE500" stroke-width="2" stroke-dasharray="6,6"/>
        </g>
        """

    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="100%" height="100%">
  <defs>
    <!-- Background Radiant Gradients -->
    <radialGradient id="bgGlow_{p['id']}" cx="50%" cy="40%" r="60%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.35"/>
      <stop offset="50%" stop-color="{secondary_accent}" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="#030712" stop-opacity="0.95"/>
    </radialGradient>
    
    <linearGradient id="jerseyGrad_{p['id']}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#EA1A85"/>
      <stop offset="55%" stop-color="#EA1A85"/>
      <stop offset="70%" stop-color="#004BA0"/>
      <stop offset="100%" stop-color="#002B66"/>
    </linearGradient>

    <linearGradient id="goldTrim" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#D4AF37"/>
      <stop offset="50%" stop-color="#FDE047"/>
      <stop offset="100%" stop-color="#D4AF37"/>
    </linearGradient>

    <!-- Drop Shadow Filter for 3D Cartoon Pop -->
    <filter id="cartoonShadow" x="-10%" y="-10%" width="130%" height="130%">
      <feDropShadow dx="0" dy="8" stdDeviation="6" flood-color="#000000" flood-opacity="0.6"/>
    </filter>
  </defs>

  <!-- Deep Stadium Background -->
  <rect width="400" height="400" fill="#030712"/>
  <rect width="400" height="400" fill="url(#bgGlow_{p['id']})"/>

  <!-- Geometric Speed Hatching (Monad / Editorial Punctuation) -->
  <g opacity="0.15" stroke="#FFFFFF" stroke-width="1.5">
    <line x1="30" y1="20" x2="370" y2="20"/>
    <line x1="20" y1="60" x2="380" y2="60"/>
    <line x1="20" y1="340" x2="380" y2="340"/>
    <circle cx="200" cy="200" r="160" fill="none" stroke-dasharray="6,10"/>
    <circle cx="200" cy="200" r="185" fill="none" stroke-dasharray="2,8"/>
  </g>

  <!-- Giant Watermarked Rank Number in Background -->
  <text x="200" y="270" font-family="'Impact', 'Arial Black', sans-serif" font-size="210" font-weight="900" fill="#FFFFFF" opacity="0.04" text-anchor="middle">{rank_str}</text>

  <!-- MAIN CARTOON CHARACTER GROUP -->
  <g filter="url(#cartoonShadow)">
    
    <!-- Cartoon Body / Jersey Torso -->
    <!-- Shoulders & Upper Chest -->
    <path d="M 80 400 L 95 315 C 105 275, 140 252, 175 248 L 225 248 C 260 252, 295 275, 305 315 L 320 400 Z" fill="url(#jerseyGrad_{p['id']})" stroke="#020617" stroke-width="4"/>
    
    <!-- Royal Blue Collar with Gold Trim -->
    <path d="M 160 248 L 200 292 L 240 248 Z" fill="#003580" stroke="url(#goldTrim)" stroke-width="3"/>
    
    <!-- Rajasthan Royals Chest Logo -->
    <g transform="translate(142, 310) scale(0.65)">
      <!-- Mini Crest Shield -->
      <path d="M 30 10 L 60 10 Q 75 40 45 75 Q 15 40 30 10 Z" fill="#EA1A85" stroke="#D4AF37" stroke-width="2"/>
      <polygon points="40,25 43,18 45,23 47,18 50,25" fill="#D4AF37"/>
      <text x="45" y="44" font-family="'Impact', sans-serif" font-size="14" font-weight="900" fill="#FFFFFF" text-anchor="middle">RR</text>
    </g>

    <!-- Jersey Number on Right Chest / Sleeve -->
    <text x="250" y="340" font-family="'Impact', 'Arial Black', sans-serif" font-size="28" font-weight="900" fill="#FFFFFF" opacity="0.9">{p['jersey']}</text>

    <!-- Cartoon Neck -->
    <path d="M 175 220 L 175 255 L 225 255 L 225 220 Z" fill="{p['skin']}" stroke="#020617" stroke-width="3"/>
    <!-- Neck shadow -->
    <path d="M 175 220 Q 200 236 225 220 L 225 230 Q 200 246 175 230 Z" fill="#000000" opacity="0.2"/>

    <!-- Cartoon Face Base -->
    <path d="M 145 150 C 140 215, 160 242, 200 242 C 240 242, 260 215, 255 150 C 255 110, 145 110, 145 150 Z" fill="{p['skin']}" stroke="#020617" stroke-width="4"/>

    <!-- Ears -->
    <circle cx="138" cy="170" r="12" fill="{p['skin']}" stroke="#020617" stroke-width="3"/>
    <circle cx="262" cy="170" r="12" fill="{p['skin']}" stroke="#020617" stroke-width="3"/>
    <path d="M 137 166 Q 142 170 137 174" fill="none" stroke="#A16207" stroke-width="2"/>
    <path d="M 263 166 Q 258 170 263 174" fill="none" stroke="#A16207" stroke-width="2"/>

    <!-- Determined Cartoon Eyes -->
    <ellipse cx="174" cy="165" rx="10" ry="12" fill="#FFFFFF" stroke="#020617" stroke-width="3"/>
    <ellipse cx="226" cy="165" rx="10" ry="12" fill="#FFFFFF" stroke="#020617" stroke-width="3"/>
    <!-- Iris & Intense Glint -->
    <circle cx="176" cy="166" r="6" fill="#1E293B"/>
    <circle cx="228" cy="166" r="6" fill="#1E293B"/>
    <circle cx="178" cy="163" r="2.5" fill="#FFFFFF"/>
    <circle cx="230" cy="163" r="2.5" fill="#FFFFFF"/>

    <!-- Fierce Angled Eyebrows -->
    <path d="M 160 152 Q 175 146 190 155" stroke="#111827" stroke-width="5" stroke-linecap="round"/>
    <path d="M 240 152 Q 225 146 210 155" stroke="#111827" stroke-width="5" stroke-linecap="round"/>

    <!-- Cartoon Nose -->
    <path d="M 200 166 L 195 186 L 205 186" fill="none" stroke="#9A3412" stroke-width="3" stroke-linecap="round"/>

    <!-- Confident Competitive Mouth -->
    <path d="M 180 204 Q 200 216 220 204" fill="none" stroke="#020617" stroke-width="4" stroke-linecap="round"/>

    <!-- Beard / Facial Hair layer -->
    {beard_svg}

    <!-- Glasses if applicable -->
    {glasses_svg}

    <!-- Headgear / Helmet / Cap / Hair -->
    {headgear_svg}

    <!-- Headband if applicable -->
    {headband_svg}

    <!-- Action Equipment (Bat / Ball) -->
    {action_item_svg}

  </g>

  <!-- TOP-LEFT LUXURY MONAD PILL BADGE -->
  <g transform="translate(20, 20)">
    <rect width="112" height="28" rx="14" fill="#020617" stroke="#EA1A85" stroke-width="2"/>
    <circle cx="14" cy="14" r="5" fill="#EA1A85"/>
    <text x="64" y="19" font-family="'JetBrains Mono', 'Courier New', monospace" font-size="12" font-weight="700" fill="#FFFFFF" text-anchor="middle" letter-spacing="1">RANK {rank_str}</text>
  </g>

  <!-- TOP-RIGHT ROLE PILL BADGE -->
  <g transform="translate(250, 20)">
    <rect width="130" height="28" rx="14" fill="rgba(0, 75, 160, 0.85)" stroke="#38BDF8" stroke-width="1.5"/>
    <text x="65" y="18" font-family="'JetBrains Mono', 'Courier New', monospace" font-size="11" font-weight="700" fill="#FFFFFF" text-anchor="middle" letter-spacing="0.5">{'BATTER' if is_bat else 'BOWLER'}</text>
  </g>

  <!-- BOTTOM PLAYER IDENTITY CARD STRIP -->
  <g transform="translate(0, 345)">
    <rect width="400" height="55" fill="rgba(2, 6, 23, 0.92)"/>
    <line x1="0" y1="0" x2="400" y2="0" stroke="url(#goldTrim)" stroke-width="2"/>
    <text x="200" y="26" font-family="'Playfair Display', 'Georgia', serif" font-size="19" font-weight="700" fill="#FFFFFF" text-anchor="middle" letter-spacing="0.5">{p['name']}</text>
    <text x="200" y="44" font-family="'JetBrains Mono', monospace" font-size="10" font-weight="600" fill="#F472B6" text-anchor="middle" letter-spacing="1">{p['role'].upper()}</text>
  </g>
</svg>"""
    return svg_content

def main():
    out_dir = os.path.join("dashboard", "assets", "images", "players")
    os.makedirs(out_dir, exist_ok=True)
    
    print(f"Generating 20 Rajasthan Royals cartoon avatar SVGs into: {out_dir}")
    for p in PLAYERS:
        svg_code = generate_cartoon_svg(p)
        # Save as SVG
        svg_filename = f"{p['id']}.svg"
        svg_path = os.path.join(out_dir, svg_filename)
        with open(svg_path, "w", encoding="utf-8") as f:
            f.write(svg_code)
            
        print(f"Generated cartoon avatar: {p['name']} (ID {p['id']}) -> {svg_filename} ({len(svg_code):,} chars)")

if __name__ == "__main__":
    main()

