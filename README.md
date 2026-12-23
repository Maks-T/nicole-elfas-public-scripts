# nicole-elfas-public-scripts

Публичные скрипты Nicole Elfas для ИИ-агентов. Каждый скрипт лежит в своей папке.

## Озвучка урока — `voice/`

Скрипт озвучивает `lesson.json` бесплатными голосами Microsoft Edge TTS или Google TTS и собирает `lesson.zip` для загрузки в Lab. Ключи не нужны, нужны Python 3.10+ и интернет.

```bash
pip install -r voice/requirements.txt
python voice/voice.py lesson.json --zip lesson.zip
```

Если запускаете из папки `voice/`: `pip install -r requirements.txt`, затем `python voice.py lesson.json --zip lesson.zip`. Голос, скорость, сервис и число одновременных файлов описаны в [voice/README.md](voice/README.md).

В архиве `lesson.json`, `audio/index.json` и mp3. Тексты в `index.json` должны точно совпадать с текстами в `lesson.json`: по ним Lab находит место записи.
