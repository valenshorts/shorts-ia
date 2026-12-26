# LUFS, pico y duraciones de out_<c>.mp4
for v in "$@"; do ffmpeg -hide_banner -nostats -i out_$v.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "Peak:|I:" | tr '\n' ' '; ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 out_$v.mp4 | tr '\n' ' '; echo $v; done
