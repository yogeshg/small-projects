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

BANSHEE = Sprite(r"""
 .-. 
(o o)
 \~/ 
 /|\ 
/___\
""")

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

YETI = Sprite(r"""
.---.
(o o)
( ^ )
/| |\
/   \
""")
