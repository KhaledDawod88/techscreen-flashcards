# TechScreen Flashcards

TechScreen Flashcards is a technical interview question bank for QA and data roles (SQL, testing, pandas, data basics). Each question has a short model answer, the follow-up an interviewer is likely to ask, and a red flag answer to avoid. One JSON file builds a flip-card web deck, an Anki import file, share cards and a random mock interview sheet.

How it differs from other interview repos: [askready-interviews](https://github.com/KhaledDawod88/askready-interviews) is one common behavioural question a day with a weak and strong answer. TechScreen is a technical bank you drill and quiz yourself with, and it comes with self-scoring and mock interviews.

## Sample output

| Front | Back |
| --- | --- |
| ![front](samples/card-sql-04-front.svg) | ![back](samples/card-sql-04-back.svg) |

- Flip-card deck with topic filter and "I knew it / Review again" scoring: [samples/deck.html](samples/deck.html)
- Anki import file: [samples/anki.tsv](samples/anki.tsv)
- Mock interview sheet: [samples/mock.md](samples/mock.md)

## Quick start

```bash
git clone https://github.com/KhaledDawod88/techscreen-flashcards
cd techscreen-flashcards
python3 src/build.py --html            # out/deck.html, open it in a browser
python3 src/build.py --anki            # out/anki.tsv (tab separated: front, back, tags)
python3 src/build.py --svg sql-04      # share cards for one question
python3 src/build.py --mock 5 --seed 7 # random 5 question mock interview
```

Python 3.9+ standard library only. No accounts, keys or paid services. Deck scores are saved in your browser's local storage only.

## Add questions

Append an object to `data/questions.json` with `id`, `topic` (SQL, QA or Data), `level`, `question`, `answer`, `follow_up`, `red_flag`. The build checks for duplicate ids and missing fields.

## Layout

- `src/build.py`: deck, Anki, card and mock builders
- `data/questions.json`: the question bank
- `samples/`: rendered examples

Made by Khaled Dawod. MIT license.
