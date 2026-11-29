"""Generate a word-based Sudoku with a neutral, printable SVG demo.

This standalone showcase replaces the original prototype's external Sudoku core.
"""
from __future__ import annotations

import argparse
from html import escape
from pathlib import Path
import random
import string
import unicodedata

Grid = list[list[int]]


def count_solutions(grid: Grid, limit: int = 2) -> int:
    """Count up to `limit` completions, restoring the input grid after searching."""
    best = None
    choices = set()
    for row in range(9):
        for col in range(9):
            if grid[row][col]:
                continue
            blocked = set(grid[row]) | {grid[r][col] for r in range(9)}
            blocked |= {
                grid[r][c]
                for r in range(row // 3 * 3, row // 3 * 3 + 3)
                for c in range(col // 3 * 3, col // 3 * 3 + 3)
            }
            candidates = set(range(1, 10)) - blocked
            if not candidates:
                return 0
            if best is None or len(candidates) < len(choices):
                best, choices = (row, col), candidates
    if best is None:
        return 1
    row, col = best
    total = 0
    for value in sorted(choices):
        grid[row][col] = value
        total += count_solutions(grid, limit - total)
        grid[row][col] = 0
        if total >= limit:
            break
    return total


def generate(word: str, seed: int = 7, empty_cells: int = 45):
    """Return numeric puzzle, solution, and a bijective digit-to-letter mapping."""
    word = ''.join(c for c in unicodedata.normalize('NFD', word.upper())
                   if unicodedata.category(c) != 'Mn')
    if not 1 <= len(word) <= 9 or any(c not in string.ascii_uppercase for c in word):
        raise ValueError('Choose a word of 1–9 letters (A–Z, accents normalized).')
    if len(set(word)) != len(word):
        raise ValueError('The word must have distinct letters to preserve Sudoku rules.')
    if not 0 <= empty_cells <= 81:
        raise ValueError('empty_cells must be between 0 and 81.')
    rng = random.Random(seed)
    groups = list(range(3))
    def shuffled(values):
        return rng.sample(list(values), len(values))
    rows = [g * 3 + r for g in shuffled(groups) for r in shuffled(groups)]
    cols = [g * 3 + c for g in shuffled(groups) for c in shuffled(groups)]
    digits = shuffled(range(1, 10))
    solution = [[digits[(r * 3 + r // 3 + c) % 9] for c in cols] for r in rows]
    puzzle = [row[:] for row in solution]
    removed = 0
    for pos in shuffled(range(81)):
        if removed == empty_cells:
            break
        row, col = divmod(pos, 9)
        saved = puzzle[row][col]
        puzzle[row][col] = 0
        if count_solutions(puzzle) == 1:
            removed += 1
        else:
            puzzle[row][col] = saved
    vertical = rng.choice([False, True])
    fixed, start = rng.randrange(9), rng.randrange(10 - len(word))
    path = [(start + i, fixed) if vertical else (fixed, start + i)
            for i in range(len(word))]
    mapping = {solution[r][c]: letter for (r, c), letter in zip(path, word)}
    extras = shuffled(sorted(set(string.ascii_uppercase) - set(word)))
    for value in range(1, 10):
        if value not in mapping:
            mapping[value] = extras.pop()
    return word, puzzle, solution, mapping, path


def render_svg(grid: Grid, mapping: dict[int, str], title: str) -> str:
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 390">',
             '<rect width="360" height="390" fill="white"/>',
             f'<title>{escape(title)}</title>',
             '<g font-family="sans-serif" font-size="20" text-anchor="middle" fill="#17212b">',
             f'<text x="180" y="25">{escape(title)}</text>']
    for row in range(9):
        for col in range(9):
            if grid[row][col]:
                parts.append(f'<text x="{36 + col * 36}" y="{64 + row * 36}">'
                             f'{mapping[grid[row][col]]}</text>')
    parts.append('</g><g stroke="#17212b">')
    for i in range(10):
        width = 2.5 if i % 3 == 0 else .6
        parts.append(f'<path d="M{18 + i * 36} 40V364 M18 {40 + i * 36}H342" '
                     f'fill="none" stroke-width="{width}"/>')
    parts.append('</g>')
    symbols = ' '.join(sorted(mapping.values()))
    parts.append(f'<text x="180" y="384" font-family="sans-serif" font-size="12" '
                 f'text-anchor="middle" fill="#17212b">Letters: {symbols}</text>')
    parts.append('</svg>')
    return '\n'.join(parts) + '\n'


def render_tex(puzzle: Grid, solution: Grid, mapping: dict[int, str]) -> str:
    def table(grid):
        lines = [r'\begin{tabular}{|ccc|ccc|ccc|}', r'\hline']
        for i, row in enumerate(grid):
            lines.append(' & '.join(mapping.get(v, ' ') for v in row) + r' \\')
            if i % 3 == 2:
                lines.append(r'\hline')
        return '\n'.join(lines + [r'\end{tabular}'])
    return '\n'.join([r'\documentclass{article}', r'\begin{document}',
                      r'\section*{Wordoku}', 'Letters: ' + ', '.join(sorted(mapping.values())) + r'\par\medskip',
                      table(puzzle),
                      r'\section*{Solution}', table(solution), r'\end{document}', ''])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--word', default='LOGIC')
    parser.add_argument('--seed', type=int, default=7)
    parser.add_argument('--empty-cells', type=int, default=45)
    parser.add_argument('--output', type=Path, default=Path('output'))
    args = parser.parse_args()
    try:
        word, puzzle, solution, mapping, path = generate(args.word, args.seed, args.empty_cells)
    except ValueError as exc:
        parser.error(str(exc))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'puzzle.svg').write_text(render_svg(puzzle, mapping, 'Wordoku'), encoding='utf-8')
    (args.output / 'solution.svg').write_text(render_svg(solution, mapping, 'Solution'), encoding='utf-8')
    (args.output / 'wordoku.tex').write_text(render_tex(puzzle, solution, mapping), encoding='utf-8')
    print(f'Wrote puzzle.svg, solution.svg and wordoku.tex to {args.output}')
    print(f'Find {word} in the completed grid. Blank cells: {sum(r.count(0) for r in puzzle)}')
    print('Solution word path (1-based): ' + ', '.join(f'({r+1},{c+1})' for r,c in path))


if __name__ == '__main__':
    main()
