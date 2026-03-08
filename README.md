# Bottles Solver

An automated solver for the **Water Sort Puzzle** game. Take a screenshot of the puzzle, and the app will use the **Google Gemini** vision API to parse the bottle state from the image, then find a step-by-step solution using a backtracking search algorithm.

---

## Features

- **Image parsing** — select a screenshot of the puzzle and let Gemini identify each bottle's color layers automatically
- **Auto solver** — finds the sequence of moves to sort all bottles using backtracking
- **Colorized output** — bottles and moves are printed in the terminal with true 24-bit RGB colors matching the in-game colors
- **Configurable model** — choose any Gemini model via environment variable

---

## Requirements

- Python 3.12+
- A [Google Gemini API key](https://aistudio.google.com/app/apikey)

---

## Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/Yaroslav-Yuriichuk/bottles_solver
   cd bottles_solver
   ```

2. **Create and activate a virtual environment**

   ```bash
   python -m venv .venv
   .venv\Scripts\activate    # Windows
   source .venv/bin/activate # macOS / Linux
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   Create a `.env` file in the project root:

   ```env
   GEMINI_API_KEY=your_api_key_here
   GEMINI_MODEL=gemini-2.0-flash
   ```

---

## How to Run

```bash
python main.py
```

A file picker dialog will open. Select a screenshot of your Water Sort Puzzle game.

The app will then:
1. Send the image to Gemini to parse the bottle state
2. Print the detected state with colorized bottle labels
3. Run the solver and print each move in order
