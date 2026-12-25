# check.sh clip out_prefix : dense sheets for review
f=$1; p=$2
ffmpeg -v error -y -t 6 -i $f -vf "fps=2.5,scale=360:-1,tile=5x3" -frames:v 1 ${p}_1.jpg &
ffmpeg -v error -y -ss 6 -t 6 -i $f -vf "fps=2.5,scale=360:-1,tile=5x3" -frames:v 1 ${p}_2.jpg &
wait; ffmpeg -hide_banner -i $f -vf "select='gt(scene,0.2)',showinfo" -an -f null - 2>&1 | grep -o "pts_time:[0-9.]*" | tr '\n' ' '
