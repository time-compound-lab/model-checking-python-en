# Code for *Model Checking in Python*

Find the Holes in the Specs You Give AI, from an 11-Line Checker to Temporal Logic

All the code from *Model Checking in Python* by Cole Ducade (Time & Compound Lab).

## Get the code

- Click the green **Code** button, then **Download ZIP**.
- Or with git: `git clone https://github.com/time-compound-lab/model-checking-python-en.git`

## Run it

Requirements: Python 3.10 or later (standard library only; everything was tested with 3.12). Only the models in tools need SPIN, NuSMV, or TLA+ (tested with SPIN 6.5.2, NuSMV 2.7.0, and the December 2026 version of TLC)

Example:

```
cd chapters/ch01
python3 seat.py
```

## Layout

`chapters/ch01` through `ch13` hold the files as they stand at the end of each chapter. Every folder works on its own. `research` has the prompts given to the AIs and all the replies: the experiments were run in Japanese, so each folder has the English translation used in the book and, in `original_ja`, the untouched originals (`ai_rule_en` was run in English). In `ai_seat`, `prompt_3` is the one with numbered payment notices and `prompt_4` the one with the third sentence. `code` holds the checkers used to count the replies again, and `tools` the models from Chapter 13.

## License

MIT. Copy it, change it, use it.
