# Wordoku

A small Python project that turns Sudoku into a word puzzle. Solve the grid using letters, then find the chosen word running horizontally or vertically through the completed puzzle.

I built the original version to make a printable puzzle booklet. This public version uses neutral examples and a standalone Sudoku generator, with SVG output for printing and a LaTeX file containing the puzzle and its solution.

![Example Wordoku puzzle](example/puzzle.svg)

## Try it

Requires **Python 3.10+** and uses only the standard library.

```bash
python wordoku.py --word LOGIC --seed 7
```

Open `output/puzzle.svg` in a browser to play or print it. The nine allowed letters are printed below the grid. The same directory contains `solution.svg` and `wordoku.tex`. To compile the latter, use a LaTeX installation:

```bash
pdflatex -output-directory=output output/wordoku.tex
```

Choose a word with at most nine distinct letters, such as `LOGIC`, `STUDY`, or `MATH`. Accents are normalized. Repeated letters are rejected because each of the nine Sudoku symbols must map to a different letter.

```bash
python wordoku.py --word STUDY --seed 42 --empty-cells 45 --output my-puzzle
```

`--empty-cells` is a target: the generator retains a clue whenever removing it would create more than one solution. The seed makes the generated puzzle repeatable. Files in the output directory are replaced when you run the command again.

## How it works

1. Shuffle a valid Sudoku template to produce a completed numeric grid.
2. Remove clues one at a time, using a backtracking solver to keep a unique solution.
3. Select a row or column segment and map its digits to the chosen word.
4. Assign the remaining letters bijectively and export the puzzle and answer key.

The template shuffling gives a practical source of varied grids; it does not sample all possible Sudoku solutions uniformly. This is a puzzle-making experiment, without difficulty grading or an interactive game UI.

## Background and credit

The original prototype used [der3318/sudoku-generator](https://github.com/der3318/sudoku-generator) for numeric Sudoku generation and solving, extended with letter mapping, image generation, and a LaTeX booklet workflow. That project deserves credit for the starting point. The standalone generator and exports in this public snapshot are a new implementation; the upstream source is not bundled here.
