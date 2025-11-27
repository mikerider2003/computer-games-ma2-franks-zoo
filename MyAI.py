import copy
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


            print("Deck info:", self.deck_info, flush=True)
            print(f"\n{'='*50}\n", flush=True)

            # Compute animal stats
            self.animal_stats = self._animal_stats()
            print("\nAnimal stats:", self.animal_stats, flush=True)

            # Keep track of remaining cards in deck
            self.remaining_cards = copy.deepcopy(self.deck_info)

    def _animal_score(self):
        """Asign a score to each animal based on its attributes."""
        for name, info in self.deck_info.items():
            score = 0
            score += len(info["predator_names"]) * 2
            score += len(info["prey_names"]) * 1
            score += len(info["transform_names"]) * 1.5
            score += len(info["substitute_names"]) * 1
        return score
    
    def _update_remaining_cards(self, played_cards):
        """Update the count of remaining cards in the deck."""
        for card in played_cards:
            name = self.name_by_id.get(card.id)
            if name and name in self.remaining_cards:
                self.remaining_cards[name]["count"] -= 1

    def play(self, lastplay, possible, state):
        # Always pass or choose the first option

        self._update_remaining_cards()

        return possible[0]


# python -u FranksZoo.py 100 fzdefault.txt MyAI FranksZooBeginners
