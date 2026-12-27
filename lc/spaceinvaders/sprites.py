from dataclasses import dataclass


@dataclass
class Sprite:

    raw: str

    def __post_init__(self):
        self._arr = [row for row in self.raw.split("\n") if len(row)]
        if len(self._arr) == 0:
            raise ValueError("sprite should contain rows")
        self.height = len(self._arr)
        self.width = len(self._arr[0])
        for row in self._arr:
            if len(row) != self.width:
                raise ValueError(
                    f"all rows of a sprite should be same size ({self.width}) for sprite, found {len(row)}"
                )

    def lpad(self, pad):
        if pad == 0:
            return Sprite(raw=self.raw)
        return Sprite.empty(height=self.height, width=pad).rcat(self)

    def rpad(self, pad):
        if pad == 0:
            return Sprite(raw=self.raw)
        return self.rcat(Sprite.empty(height=self.height, width=pad))

    def rcat(self, next_: "Sprite", pad=0):
        if self.height != next_.height:
            raise ValueError("can only concatenate sprtes of same height")
        return Sprite(
            "\n".join((a + (" " * pad) + b) for (a, b) in zip(self._arr, next_._arr))
        )

    @classmethod
    def empty(cls, *, height: int, width: int):
        return cls("\n".join(" " * width for _ in range(height)))

    def print(self):
        for row in self._arr:
            print(row)


_VALID_MASK_CHARS = set("\n 123456789abcdef")


def healthify(sprite: Sprite, mask: Sprite):
    if sprite.height != mask.height or sprite.width != mask.width:
        raise ValueError(
            f"mask size {(mask.height,mask.width)} needs to match sprite size {(sprite.height,sprite.width)}"
        )
    mask_chars = set(mask.raw)
    if mask_chars.difference(_VALID_MASK_CHARS):
        raise ValueError(
            f"masks can only contain: {_VALID_MASK_CHARS}, found: {mask_chars.difference(_VALID_MASK_CHARS)}"
        )
    res = []
    arr = [[c for c in row] for row in sprite._arr]
    for c in "0123456789abcdef":
        for i in range(sprite.height):
            for j in range(sprite.width):
                if mask._arr[i][j] == c:
                    arr[i][j] = " "
        res.append(Sprite("\n".join(("".join(row) for row in arr))))
    return res


PLAYER = Sprite(r"""
 △ 
/ \
└-┘
""")

SHIELD = Sprite(r"""
╔═══╗
║╔═╗║
╚╝ ╚╝
""")
SHIELD_BY_HEALTH = healthify(
    SHIELD,
    Sprite(r"""
abcde
57f86
12 34
"""),
)

BANSHEE = Sprite(r"""
 .-. 
(o o)
 \~/ 
 /|\ 
/___\
""")
BANSHEE_BY_HEALTH = healthify(
    BANSHEE,
    Sprite(r"""
 ded 
bf fc
 9fa 
 678 
12345
"""),
)

CERBERUS = Sprite(r"""
  (o)
(o)/ 
 \(o)
  |  
//\\ 
""")

HYDRA = Sprite(r"""
 \|/ 
--O--
 /|\ 
  |  
 / \ 
""")

HYDRA_BY_HEALTH = healthify(
    HYDRA,
    Sprite(r"""
 8d9 
4aeb5
 6c7 
  3  
 1 2 
"""),
)

YETI = Sprite(r"""
.---.
(o o)
( ^ )
/| |\
/   \
""")

YETI_BY_HEALTH = healthify(
    YETI,
    Sprite(r"""
bcdcb
9e ea
7 e 8
35 64
1   2
"""),
)
