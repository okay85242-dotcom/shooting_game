from typing import Tuple
import pydantic

class OverLayTextLine:
    type: str
    pos: Tuple[int, int]
    size: int
    color: Tuple[int, int, int]


class OverlaySymbol:
    type: str = ["circle", "square"]
    pos: 



class OverlayItem:
    type: OverlayTextLine | OerlaySu



List[OverlayItem] = [
    OverlayItem(type="h1", pos=(200, 200))
]