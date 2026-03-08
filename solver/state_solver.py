import json
import os

from .models import Color, BottlesState, Move, Bottle
from .gemini import query_gemini


def parse_state(image_path: str) -> BottlesState:
    system_prompt: str = (
        "You are provided with an image of a water sort puzzle game. "
        "The image contains 12 bottles, each with up to 4 layers of colored liquid. "
        "Your task is to analyze the image and provide a textual representation of the state of the game. "
        "Each bottle should be represented as a list of colors, starting from the bottom layer to the top layer. "
        "If there are two or more layers of the same color in a bottle, they should be represented as multiple entries in the list. "
        f"Use the following color names: {', '.join(color.name for color in Color)}. "
        "Pay attention to the details in the image, and ensure that the colors are correctly identified. "
        "Empty bottles should be represented as an empty list. Always include empty bottles in the output if they are present in the image. "
        "The output should be a list of 12 bottles in the format: [bottle1, bottle2, ..., bottle12], where each bottle is a list of colors. "
        "The output should be in a JSON format, return just the JSON without any additional text or explanation."
        "Start your response with the JSON array of bottles, and do not include any other text before or after the JSON."
    )

    try:
        api_key: str = os.environ.get("GEMINI_API_KEY")
        model: str = os.environ.get("GEMINI_MODEL")

        response_text: str = query_gemini(image_path, system_prompt, api_key=api_key, model=model)
    except Exception as e:
        raise Exception(f"Failed to query Gemini for image analysis, {e}")

    try:
        bottles_data = json.loads(response_text)
    except json.JSONDecodeError:
        raise Exception(f"Failed to parse Gemini response")

    bottles = []

    for bottle_data in bottles_data:
        colors = []

        for color_name in bottle_data:
            try:
                color = Color[color_name]
                colors.append(color)
            except KeyError:
                raise Exception(f"Failed to parse Gemini response, invalid color name '{color_name}' in Gemini response")

        bottles.append(colors)

    return BottlesState([Bottle(colors) for colors in bottles])

def solve_state(state: BottlesState, history: list[Move], processed: set[str]) -> bool:
    state_hash = state.get_hash()

    if state_hash in processed:
        return False

    processed.add(state_hash)

    if state.is_solved():
        return True

    moves = list(state.get_moves())

    if not moves or len(moves) == 0:
        return False

    for move in moves:
        state.apply_move(move)
        history.append(move)

        try:
            if solve_state(state, history, processed):
                return True
        except RecursionError:
            return False

        history.pop()
        state.undo_move(move)

    return False
