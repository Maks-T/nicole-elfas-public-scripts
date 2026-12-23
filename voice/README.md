# Озвучка урока Nicole Elfas

Скрипт озвучивает `lesson.json` бесплатными голосами и собирает `lesson.zip`, который загружается в Lab. Ключи не нужны, нужны Python 3.10+ и интернет.

```bash
pip install -r requirements.txt
```

```bash
python voice.py lesson.json --zip lesson.zip
```

Озвучиваются слова (`items[].term`), примеры (`items[].example`) и абзацы пересказа (`summary[].s`). Основной голос — Microsoft Edge TTS; если он недоступен, весь урок читает Google TTS. Если часть файлов не получилась, скрипт завершается с кодом 1: запустите ту же команду ещё раз, готовые файлы не переделываются.

| Параметр | Что делает |
| --- | --- |
| `--voice en-GB-SoniaNeural` | другой голос Edge, список: `edge-tts --list-voices` |
| `--rate=-10%` | медленнее или быстрее, только для Edge |
| `--provider edge` или `gtts` | только один сервис |
| `--jobs 4` | сколько файлов делать одновременно, от 1 до 8 |

## Что внутри архива

```
lesson.json          урок
audio/index.json     [{"file": "audio/….mp3", "text": "We work out before lunch."}]
audio/*.mp3
```

Тексты в `index.json` должны точно совпадать с текстами в `lesson.json`: по ним Lab находит место записи.

## Агенту

1. Сделай `lesson.json` по промпту.
2. Запусти команды выше. При коде 1 повтори запуск.
3. Верни `lesson.zip`.

Edge TTS и Google TTS — онлайн-сервисы Microsoft и Google, доступ к ним идёт через неофициальные библиотеки `edge-tts` и `gTTS`. Текст урока отправляется в эти сервисы.
