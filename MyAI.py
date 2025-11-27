from FranksZooPlayer import Player

class MyAI(Player):
    def __init__(self, cardlist):
        super().__init__(cardlist, "MyAI")
        
        if hasattr(cardlist, "cardlist") and hasattr(cardlist.cardlist, "cards"):
            cardlist = cardlist.cardlist

        self.cardlist = cardlist

        self.deck_info = {}

        self.name_by_id = {}
        self.info_by_id = {}

        for c in self.cardlist.cards:
            info = {
                "id": c.id,
                "count": c.number,
                "predator_names": [p.name for p in c.predator],
                "prey_names": [q.name for q in c.prey],
                "transform_names": [t.name for t in c.transform],
                "substitute_names": [s.name for s in c.substitute],
            }

            # index by name
            self.deck_info[c.name] = info

            # index by id
            self.name_by_id[c.id] = c.name
            self.info_by_id[c.id] = info

    def play(self, lastplay, possible, state):
        # Always pass or choose the first option
        return possible[0]


# python -u FranksZoo.py 100 fzdefault.txt MyAI FranksZooBeginners
