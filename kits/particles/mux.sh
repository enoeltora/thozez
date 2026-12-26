V=$1; OUT=$2; D=26.6
ffmpeg -y -loglevel error -i "$V" -i narration.wav -i music_brain.wav -i sfx_brain.wav -filter_complex \
"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur=$D,asplit=3[v][vs][vs2];\
[2:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:$D,afade=t=out:st=25.5:d=1.2,volume=0.45[m];[m][vs]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=450[md];\
[3:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:$D,volume=0.38[fx];[fx][vs2]sidechaincompress=threshold=0.05:ratio=2.5:attack=15:release=250[fxd];\
[v][md][fxd]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=9[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t $D -movflags +faststart "$OUT"
