from FranksZooPlayer import Player

class MyAI(Player):
    def __init__(self, cardlist):
        super().__init__(cardlist, "MyAI")

    def play(self, lastplay, possible, state):
        # Always pass or choose the first option
        return possible[0]


# python -u FranksZoo.py 100 fzdefault.txt MyAI FranksZooBeginners
