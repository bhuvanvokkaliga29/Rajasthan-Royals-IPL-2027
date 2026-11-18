"""
download_images.py
Download high-res stadium, team, and player portrait assets for dashboard
"""

import os
import urllib.request

def download_assets():
    os.makedirs("dashboard/assets/images/players", exist_ok=True)
    os.makedirs("dashboard/assets/images/hero", exist_ok=True)
    
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
    
    # Hero and editorial visuals (Unsplash high quality royalty-free sports / cricket stadium)
    editorial_urls = {
        "stadium_hero.jpg": "https://images.unsplash.com/photo-1540747913346-19e32dc3e97e?q=80&w=1920&auto=format&fit=crop", # floodlit cricket / sports arena
        "stadium_atmosphere.jpg": "https://images.unsplash.com/photo-1531415074868-036b107e775a?q=80&w=1600&auto=format&fit=crop", # night match stadium crowd
        "cricket_pitch.jpg": "https://images.unsplash.com/photo-1587280501635-68a0e82cd5ff?q=80&w=1600&auto=format&fit=crop", # lush pitch & turf
        "action_batting.jpg": "https://images.unsplash.com/photo-1512719994953-eabf50895df7?q=80&w=1200&auto=format&fit=crop", # power hitting motion
        "action_bowling.jpg": "https://images.unsplash.com/photo-1574629810360-7efbbe195018?q=80&w=1200&auto=format&fit=crop" # fast pace action
    }
    
    for fname, url in editorial_urls.items():
        dest = os.path.join("dashboard/assets/images/hero", fname)
        if not os.path.exists(dest):
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=10) as resp, open(dest, "wb") as f:
                    f.write(resp.read())
                print(f"Downloaded {fname} ({os.path.getsize(dest):,} bytes)")
            except Exception as e:
                print(f"Failed to download {fname}: {e}")

if __name__ == "__main__":
    download_assets()
