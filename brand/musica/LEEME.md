# Base musical de STONES

`tema_stones.py` compone por código (sin muestras ni material de terceros) una base instrumental de 60 s: 80 BPM, re mayor, 20 compases. Cada 2 compases duran 6 s, así que una pieza por láminas de 6 s queda sincronizada. `tema_stones_60s.m4a` es la mezcla ya hecha.

```bash
pip install numpy scipy --break-system-packages
python3 tema_stones.py salida.wav
ffmpeg -i video.mp4 -i salida.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest video-con-musica.mp4
```

Regla de Raúl (24 dic 2026): todo video, reel, animación o story en video se sube con música.
