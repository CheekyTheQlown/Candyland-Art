# Cuts the recorded Studio clips into a 42 s silent trailer (1920x1080, 30 fps) and adds the title card.
import subprocess, sys, os
FF, D = sys.argv[1], sys.argv[2]
TITLE = r"C:/Users/Thursday/Documents/Projects/Candyland-Art/Store/StoreIcon_Title_1024.png"
TOTAL = 42.0  # (45 s less the Crown Keeper shot, cut 2026-12-23 at PenguinoDolphino's ask)
SHOTS = [  # (clip, start, length)  v2 2026-12-23: 45 s, lively scenery first
    ("city", 2.6, 3.4),        # rising over Big Apple City to the apple
    ("factory", 1.6, 3.2),     # the donut factory line: icing, donuts on the belt
    ("gumball", 1.3, 3.3),     # a gumball machine rolls out the turn's gumballs
    ("rocket2", 1.6, 4.8),     # Sundae Summit: the rocket launch
    ("rides", 4.6, 3.0),       # Banana Rocket
    ("rides", 15.5, 2.5),      # Taffy Jet
    ("swipe", 1.5, 3.0),       # Butterscotch Swipe
    ("cocoa", 15.6, 3.8),      # Cocoa Mines: big balls crash through the bridge
    ("skate3", 0.3, 4.2),      # the skateboard over the Beach and Glaze islands
    ("coronation", 2.0, 2.0),
    ("coronation", 5.6, 2.0),
    ("coronation", 8.6, 2.0),
]
FIT = "scale=-2:1080,crop=1920:1080,fps=30,setsar=1,format=yuv420p"
parts = []
for i, (clip, ss, t) in enumerate(SHOTS):
    out = os.path.join(D, "seg%02d.mp4" % i)
    vf = FIT + ",fade=t=in:st=0:d=0.12,fade=t=out:st=%.2f:d=0.12" % (t - 0.12)
    if i == 0:
        vf = FIT + ",fade=t=in:st=0:d=0.6,fade=t=out:st=%.2f:d=0.12" % (t - 0.12)
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-ss", str(ss), "-t", str(t), "-i", os.path.join(D, clip + ".mp4"),
                    "-an", "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "18", out], check=True)
    parts.append(out)
used = sum(s[2] for s in SHOTS)
card = TOTAL - used
# title card: the fireworks frame blurred behind, the title art zooming in a little, fade to black at the end
out = os.path.join(D, "seg99.mp4")
fc = ("[0:v]" + FIT + ",boxblur=18:2,eq=brightness=-0.06[bg];"
      "[1:v]scale=860:860,format=rgba[t];"
      "[bg][t]overlay=x=(W-w)/2:y=(H-h)/2,"
      "zoompan=z='min(1+0.0015*on,1.08)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30,"
      "fade=t=in:st=0:d=0.4,fade=t=out:st=%.2f:d=0.8,format=yuv420p[v]" % (card - 0.8))
subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-ss", "10.0", "-t", "%.2f" % card, "-i", os.path.join(D, "coronation.mp4"),
                "-loop", "1", "-t", "%.2f" % card, "-i", TITLE, "-filter_complex", fc, "-map", "[v]", "-an",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-t", "%.2f" % card, out], check=True)
parts.append(out)
lst = os.path.join(D, "list.txt")
open(lst, "w").write("".join("file '%s'\n" % p.replace("\\", "/") for p in parts))
final = os.path.join(D, "CandyIslands_Trailer_42s.mp4")
subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", final], check=True)
print("card %.1f s ->" % card, final)
