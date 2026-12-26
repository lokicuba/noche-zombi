# corta los audios de Hugging Face (MOSS-SoundEffect 2.0): bash cortar.sh  -> out/zombie_<voz><n>.ogg
mkdir -p out
# el jefe va bajado de tono (elegido por el dueño)
G='rubberband=pitch=0.78:formant=shifted,equalizer=f=80:t=q:w=1:g=5,'
c(){ X=; [ $1 = jefe ] && X=$G; d=$(python3 -c "print(round($4-$3,2))"); f=$(python3 -c "print(round($4-$3-0.15,2))")
 ffmpeg -nostdin -v error -y -ss $3 -t $d -i $1.flac -af "${X}highpass=f=35,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,afade=t=in:d=0.02,afade=t=out:st=$f:d=0.15" -ac 1 -c:a libvorbis -q:a 3 out/zombie_$1$2.ogg; }
c jefe 1 0.02 1.45; c jefe 2 2.0 3.4; c jefe 3 3.75 5.65; c jefe 4 6.1 7.55; c jefe 5 7.92 9.9
c policia 1 0.42 1.65; c policia 2 1.7 3.5; c policia 3 4.05 5.95; c policia 4 6.35 7.65; c policia 5 7.7 9.35
