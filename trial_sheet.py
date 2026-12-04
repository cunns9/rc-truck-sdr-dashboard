import cv2, glob, sys, numpy as np, csv
rows = {r["trial"]: r for r in csv.DictReader(open("data/trials.csv"))}
trials, out = sys.argv[1].split(","), sys.argv[2]
tiles = []
for t in trials:
    for at in ("2s", "5s"):
        f = sorted(glob.glob(f"data/trial_photos/trial{int(t):02d}_*_{at}.jpg"))
        im = cv2.imread(f[-1]) if f else np.zeros((240, 320, 3), np.uint8)
        r = rows.get(t, {})
        lab = f"T{t} {r.get('distance_ft','')}ft {r.get('target','')[:12]} @{at}"
        cv2.putText(im, lab, (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3)
        cv2.putText(im, lab, (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        lab2 = f"cam {r.get('camera_detected')} blk0 {r.get('blocked_at_start')}"
        cv2.putText(im, lab2, (4, 234), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 3)
        cv2.putText(im, lab2, (4, 234), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
        tiles.append(im)
cols = 4
while len(tiles) % cols:
    tiles.append(np.zeros((240, 320, 3), np.uint8))
cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]))
