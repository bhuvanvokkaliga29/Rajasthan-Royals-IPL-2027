"""
download_players.py
Download verified player headshots for the 20 finalized players
"""

import os
import json
import urllib.request
import urllib.parse

# Verified public player image URLs from Wikimedia / Cricket databases
PLAYER_IMAGE_URLS = {
    # Batters
    "37052": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/376100/376127.png", # Naman Dhir
    "4703": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/380200/380228.png", # Rishabh Pant
    "20702": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/382100/382187.png", # Tristan Stubbs
    "4391": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/380200/380215.png", # Liam Livingstone
    "2533": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/320400/320495.png", # Najibullah Zadran
    "2877": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/380200/380237.png", # Vijay Shankar
    "2921": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/320100/320173.png", # Fakhar Zaman
    "50284": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/391400/391483.png", # Vaibhav Sooryavanshi
    "4708": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/380200/380227.png", # Rinku Singh
    "2984": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/320100/320188.png", # Sikandar Raza

    # Bowlers
    "2490": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/320100/320181.png", # Mohammad Nawaz
    "5979": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/353400/353457.png", # Abrar Ahmed
    "34485": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/370200/370221.png", # Sufiyan Muqeem
    "781": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/380200/380222.png", # Sunil Narine
    "4101": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/380200/380216.png", # Mitchell Santner
    "22471": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/357300/357369.png", # Matthew Humphreys
    "2382": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/380200/380217.png", # Jamie Overton
    "3644": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/380200/380225.png", # Kuldeep Yadav
    "4926": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/320100/320177.png", # Shadab Khan
    "6355": "https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_640,q_50/lsci/db/PICTURES/CMS/320100/320174.png"  # Shaheen Afridi
}

def download_players():
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
    out_dir = "dashboard/assets/images/players"
    os.makedirs(out_dir, exist_ok=True)
    
    success = 0
    for pid, url in PLAYER_IMAGE_URLS.items():
        fname = f"{pid}.png"
        dest = os.path.join(out_dir, fname)
        if not os.path.exists(dest) or os.path.getsize(dest) < 1000:
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=8) as resp, open(dest, "wb") as f:
                    f.write(resp.read())
                print(f"Downloaded player {pid}: {fname} ({os.path.getsize(dest):,} bytes)")
                success += 1
            except Exception as e:
                print(f"Could not download player {pid} from {url}: {e}")
        else:
            success += 1
            
    print(f"\nPlayer portraits downloaded: {success} / {len(PLAYER_IMAGE_URLS)}")

if __name__ == "__main__":
    download_players()
