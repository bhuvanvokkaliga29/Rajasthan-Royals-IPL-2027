import json
import os

def main():
    data_path = os.path.join('dashboard', 'data', 'dashboard_data.json')
    with open(data_path, 'r', encoding='utf-8') as f:
        d = json.load(f)

    print(f"Loaded Dashboard Data successfully.")
    print(f"Batters count: {len(d['batters'])}")
    print(f"Bowlers count: {len(d['bowlers'])}")

    missing_images = []
    for p in d['batters'] + d['bowlers']:
        pid = p['player_id']
        pname = p['player_name']
        img_rel = f"assets/images/players/{pid}.png"
        full_path = os.path.join('dashboard', img_rel.replace('/', os.sep))
        if not os.path.exists(full_path):
            missing_images.append((pname, full_path))
        else:
            sz = os.path.getsize(full_path)
            if sz < 1000:
                print(f"Warning: Suspiciously small image for {pname}: {sz} bytes")

    if not missing_images:
        print("ALL 20 PLAYER HEADSHOTS VERIFIED ON DISK! Perfect.")
    else:
        print(f"Missing player images ({len(missing_images)}):")
        for m in missing_images:
            print(f" - {m[0]}: {m[1]}")

    hero_imgs = ['stadium_hero.jpg', 'cricket_pitch.jpg', 'action_batting.jpg', 'action_bowling.jpg']
    for h in hero_imgs:
        p = os.path.join('dashboard', 'assets', 'images', 'hero', h)
        if os.path.exists(p):
            print(f"Hero image '{h}': OK ({os.path.getsize(p):,} bytes)")
        else:
            print(f"Hero image '{h}': MISSING")

    crest = os.path.join('dashboard', 'assets', 'images', 'rr_crest.svg')
    if os.path.exists(crest):
        print(f"RR Crest: OK ({os.path.getsize(crest):,} bytes)")
    else:
        print("RR Crest: MISSING")

    js_files = [
        os.path.join('dashboard', 'assets', 'js', 'dashboard_data.js'),
        os.path.join('dashboard', 'assets', 'js', 'chart.min.js'),
        os.path.join('dashboard', 'assets', 'js', 'app.js')
    ]
    for jf in js_files:
        if os.path.exists(jf):
            print(f"JS file '{os.path.basename(jf)}': OK ({os.path.getsize(jf):,} bytes)")
        else:
            print(f"JS file '{os.path.basename(jf)}': MISSING")

    css_file = os.path.join('dashboard', 'assets', 'css', 'style.css')
    if os.path.exists(css_file):
        print(f"CSS file 'style.css': OK ({os.path.getsize(css_file):,} bytes)")
    else:
        print("CSS file 'style.css': MISSING")

    html_file = os.path.join('dashboard', 'index.html')
    if os.path.exists(html_file):
        print(f"HTML file 'index.html': OK ({os.path.getsize(html_file):,} bytes)")
    else:
        print("HTML file 'index.html': MISSING")

if __name__ == '__main__':
    main()
