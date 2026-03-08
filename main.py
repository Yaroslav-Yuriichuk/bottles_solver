import tkinter as tk

from tkinter import filedialog
from dotenv import load_dotenv
from solver import Color, Bottle, BottlesState, Move, parse_state, solve_state


def main():
    load_dotenv()

    root = tk.Tk()
    root.withdraw()

    image_path: str = filedialog.askopenfilename(
        title="Select an Image",
        filetypes=[
            ("Supported Images", "*.jpg *.jpeg *.png *.webp *.gif *.heic *.heif"),
        ]
    )

    if not image_path:
        print("No image selected.")
        return

    print("Parsing state from image...")

    try:
        bottles_state: BottlesState = parse_state(image_path)
    except Exception as e:
        print(f"Error parsing image: {e}.")
        bottles_state = BottlesState([])

    if not bottles_state.is_empty():
        print("Image parsing successful.")
        print(f"Bottles:\n{bottles_state}")
    else:
        return

    history: list[Move] = list()
    processed: set[str] = set()

    if solve_state(bottles_state, history, processed):
        print("Solution found with moves:", len(history))

        for move in history:
            print(move)
    else:
        print("No solution found.")


if __name__ == "__main__":
    main()
