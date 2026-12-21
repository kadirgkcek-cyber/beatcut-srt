# beatcut-srt

Müzikteki vuruşları bulur ve DaVinci Resolve gibi kurgu programlarında kullanabileceğin kesim işaretlerini SRT dosyası olarak yazar.

*Finds the hits in a music track and writes them as SRT cut markers for DaVinci Resolve and other editors.*

## Kurulum

Python 3.8+ ve [ffmpeg](https://ffmpeg.org) gerekir.

```
pip install numpy
```

Sonra `beatcut.py` dosyasını indir.

## Kullanım

```
python3 beatcut.py muzik.mp3 --fps 25
```

`muzik.cuts.srt` dosyası oluşur. Resolve'da bu dosyayı Media Pool'a al ve müziğin başladığı yere, zaman çizelgesine sürükle. Her altyazının başlangıcı bir kesim noktasıdır. İşin bitince altyazı izini sil veya kapat.

| Seçenek | Ne yapar | Varsayılan |
|---|---|---|
| `-s`, `--sensitivity` | 0 yalnızca güçlü vuruşlar, 1 daha çok vuruş | 0.5 |
| `-g`, `--min-gap` | İki kesim arasındaki en kısa süre (saniye) | 0.25 |
| `-e`, `--every` | Her N vuruştan birini alır | 1 |
| `--fps` | Kesimleri kareye oturtur | kapalı |
| `-o`, `--output` | Çıktı dosyası | girdinin yanı |

## Sınırlar

Araç tempo hesaplamaz, sesteki ani enerji artışlarını (davul, vurgu, geçiş) bulur. Yumuşak geçişli müziklerde az vuruş çıkabilir; `--sensitivity` değerini artır. Sonucu kulağınla kontrol et.

## Test

```
python3 -m unittest
```

## Lisans

MIT
