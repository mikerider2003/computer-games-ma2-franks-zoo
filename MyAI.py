from FranksZooPlayer import Player

class MyAI(Player):
    def __init__(self, cardlist):
        super().__init__(cardlist, "MyAI")

        if hasattr(cardlist, "cardlist") and hasattr(cardlist.cardlist, "cards"):
            cardlist = cardlist.cardlist

        self.cardlist = cardlist
        self.deck_info = {}
        self.name_by_id = {}
        
        for c in self.cardlist.cards:
            info = {
                "id": c.id,
                "count": c.number,
                "predator_names": [p.name for p in c.predator],
                "prey_names": [q.name for q in c.prey],
            }
            self.deck_info[c.name] = info
            self.name_by_id[c.id] = c.name

    def get_strategy(self, possible, lastplay, state):
        if len(possible) == 1:
            return possible[0]

        # Set default to pass
        best_play = possible[0] 
        best_score = -float('inf')

        # Evaluate each possible play
        for play in possible:
            score = self.evaluate_play(play, lastplay, state)
            if score > best_score:
                best_score = score
                best_play = play

        return best_play

    def evaluate_play(self, play, lastplay, state):
        # Check for empty plays
        if len(play.cards) == 0: 
            return 0
        
        score = 0
        lead_animal = play.cards[0].name
        animal_info = self.deck_info[lead_animal]
        
        # CARD TYPE CONSIDERATION
        # Defensive strength - few predators = harder to beat
        predator_count = len(animal_info["predator_names"])
        score += (len(self.deck_info) - predator_count) * 4
        
        # Offensive strength - can beat many animals
        prey_count = len(animal_info["prey_names"])
        score += prey_count * 2
        
        # Card efficiency - prefer using more cards when possible
        card_bonus = len(play.cards) * 0.5
        score += card_bonus
        
        # HAND SIZE CONSIDERATION
        my_hand_size = next((p.handsize for p in state.players if p.name == "MyAI"), 15)
        
        # Many cards = be more aggressive
        if my_hand_size > 10:  
            score += 3

        # Few cards = very aggressive
        elif my_hand_size <= 3:  
            score += 10

        
        # Opening Play
        if lastplay is None:
            # Bonus for playing multiple cards to reduce hand
            score += len(play.cards) * 3

            # Prefer common cards for opening
            rarity = animal_info["count"] / sum(c["count"] for c in self.deck_info.values())
            score += (1 - rarity) * 3
        
        # Any play after opening
        else:  
            current_animal = lastplay.cards[0].name
            
            # Bonus for predator plays
            if lead_animal in self.deck_info[current_animal]["predator_names"]:
                score += 25

            # Smaller bonus for same animal plays
            elif lead_animal == current_animal:
                score += 5
        
        # SPECIAL CARD HANDLING
        score += self.evaluate_special_cards(play)
        
        return score

    def evaluate_special_cards(self, play):
        score = 0
        has_chameleon = any(card.name == "chameleon" for card in play.cards)
        has_mosquito = any(card.name == "mosquito" for card in play.cards)
        has_elephant = any(card.name == "elephant" for card in play.cards)
        
        # Count non-special cards (cards that aren't chameleon or mosquito)
        non_special_cards = [card for card in play.cards if card.name not in ["chameleon", "mosquito"]]
        
        # CHAMELEON RULES: Can only be used with at least one normal animal card
        if has_chameleon:
            # Chameleon is valuable when used properly with real animals
            if len(non_special_cards) >= 1:
                score += 8

            # This should never happen in legal plays, but just in case
            else:
                score -= 20  
        
        # MOSQUITO RULES: Can only transform into Elephant when with Elephants
        if has_mosquito:
            # Mosquito with elephant is really valuable
            if has_elephant:
                score += 10
            
            # Mosquito without elephant is useless (can't transform)
            else:
                score -= 8
        
        return score

    def play(self, lastplay, possible, state):        
        return self.get_strategy(possible, lastplay, state)
    
# python FranksZoo.py 1000 fzdefault.txt MyAI FranksZooBeginners