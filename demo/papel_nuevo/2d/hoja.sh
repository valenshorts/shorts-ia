v=$1; shift; rm -f fr/$v/test_*; node shoot_nc.js $v "$@"; montage $(ls fr/$v/test_*.jpg | sort -t_ -k2 -V) -resize 300x -tile 8x -geometry +4+4 fr/hoja_$v.jpg
