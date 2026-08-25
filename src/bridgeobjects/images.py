import os
from pathlib import Path

__all__ = [
    "CARD_IMAGES",
]


CARD_IMAGES = {}
card_image_dir = Path(Path(__file__).parent, "images", "cards")
for directory_name, subdir_list, file_list in os.walk(card_image_dir):
    for file_name in file_list:
        file_path = os.sep.join([directory_name, file_name])
        CARD_IMAGES[Path(file_name).stem] = file_path
