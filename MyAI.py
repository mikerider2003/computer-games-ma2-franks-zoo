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

        # Initialize card tracking
        self.cards_played = {name: 0 for name in self.deck_info.keys()}
        self.total_cards_played = 0
        

    def _animal_stats(self):
        """Assign score to each animal based on game dynamics."""
        stats = {}
        
        for name, info in self.deck_info.items():
            score = 0
            
            # DEFENSIVE VALUE: Fewer predators = harder to beat = more valuable
            predators_count = len(info["predator_names"])
            score += (predators_count) * 6
            
            # OFFENSIVE VALUE: More prey = can beat more cards = more valuable
            prey_count = len(info["prey_names"])
            score += prey_count * 1

            # TRANSFORM VALUE: More transform options = more flexible = more valuable
            transform_count = len(info["transform_names"])
            score += transform_count * 3

            # CARD PROBABILITY: Rarer cards are more valuable
            probability = self.remaining_card_probability(name)
            if probability < 0.1:
                score *= 5
            elif probability < 0.2:
                score *= 3
            elif probability < 0.5:
                score *= 2
            elif probability < 0.7:
                score *= 1.5
                
            stats[name] = score
        
        return stats

    def get_strategy(self, possible, lastplay):
        """Choose the play with the most cards and least score"""
        if len(possible) == 1:
            return possible[0]

        # Evaluate all non-pass options
        best_play = None
        max_cards = -1
        min_score = float('inf')

        for play in possible[1:]:
            score, num_cards = self.evaluate_play(play)
            # Prefer more cards, then lower score
            if num_cards > max_cards or (num_cards == max_cards and score < min_score):
                max_cards = num_cards
                min_score = score
                best_play = play

        return best_play if best_play else possible[0]

    def evaluate_play(self, play):
        stats = self.animal_stats
        name_by_id = self.name_by_id

        n_cards = len(play)
        score = {}
        has_chameleon = False
        has_elephant = False
        has_mosquito = False

        for card in play.cards:
            card_name = name_by_id.get(card.id)
            if not card_name:
                continue

            if card_name == "Chameleon":
                has_chameleon = True
            elif card_name == "Elephant":
                has_elephant = True
            elif card_name == "Mosquito":
                has_mosquito = True

            score[card_name] = stats.get(card_name, 0)

        # Chameleon logic
        if has_chameleon and n_cards > 1:
            best_mimic_value = 0
            for name, value in score.items():
                if name != "Chameleon":
                    if value > best_mimic_value:
                        best_mimic_value = value
            score["Chameleon"] = best_mimic_value

        # Mosquito + Elephant logic
        if has_mosquito and has_elephant:
            score["Mosquito"] = score.get("Elephant", 0)

        return sum(score.values()), n_cards

    def update_card_tracking(self, state):
        if len(state.history) > 0:
            start_index = getattr(self, 'last_processed_index', 0)
            for i in range(start_index, len(state.history)):
                play = state.history[i]
                for card in play.cards:
                    card_name = self.name_by_id.get(card.id)
                    if card_name:
                        self.cards_played[card_name] += 1
                        self.total_cards_played += 1
            self.last_processed_index = len(state.history)

        # Precompute remaining counts and total remaining
        remaining_counts = {}
        total_remaining = 0
        for name, info in self.deck_info.items():
            remaining = info["count"] - self.cards_played.get(name, 0)
            remaining_counts[name] = remaining
            total_remaining += remaining

        self.remaining_counts = remaining_counts
        self.total_remaining = total_remaining

    
    def remaining_card_probability(self, card_name):
        remaining = self.remaining_counts.get(card_name, 0)
        total_remaining = getattr(self, "total_remaining", 0)
        if total_remaining <= 0:
            return 0.0
        return remaining / total_remaining

    def play(self, lastplay, possible, state):
        # Update card tracking based on game state
        self.update_card_tracking(state)

        # Recalculate animal stats based on updated tracking
        self.animal_stats = self._animal_stats()
        
        return self.get_strategy(possible, lastplay)