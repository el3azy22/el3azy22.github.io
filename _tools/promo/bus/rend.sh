cd /home/claude/promo_bus
timeout 3000 python3 render.py fr > rend.log 2>&1
M=/home/claude/el3azy22.github.io/_tools/promo/the-emirati-football-story.m4a
ffmpeg -v error -y -framerate 30 -i fr/%05d.jpg -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p v.tmp.mp4 && mv v.tmp.mp4 v.mp4
ffmpeg -v error -y -i v.mp4 -ss 6.1 -i $M -map 0:v -map 1:a -c:v copy -af "afade=t=in:d=0.4,loudnorm=I=-16:TP=-1.5" -c:a aac -b:a 192k -shortest bus-promo.tmp.mp4 && mv bus-promo.tmp.mp4 bus-promo.mp4
echo ENC >> rend.log
