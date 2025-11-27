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

        # Compute animal stats
        self.animal_stats = self._animal_stats()

    def _animal_stats(self):
        """Assign strategic value to each animal based on game dynamics."""
        stats = {}
        total_cards = sum(c.number for c in self.cardlist.cards)
        
        for name, info in self.deck_info.items():
            score = 0
            
            # DEFENSIVE VALUE: Fewer predators = harder to beat = more valuable
            predators_count = len(info["predator_names"])
            score += (predators_count) * 2 
            
            # OFFENSIVE VALUE: More prey = can beat more cards = more valuable
            prey_count = len(info["prey_names"])
            score += prey_count * 1.5
            
            # FLEXIBILITY: Special abilities
            score += len(info["transform_names"]) * 2    # Mosquito->Elephant is powerful
            score += len(info["substitute_names"]) * 1.5  # Can be substituted
            
            # AVAILABILITY: Rarer cards might be more valuable (but not always)
            rarity = info["count"] / total_cards
            score += (1 - rarity) * 3  # Slight bonus for rarity
            
            # SPECIFIC STRATEGIC ADJUSTMENTS:
            if name == "chameleon":
                score = 8.0  

            # Bonus for Elephant transformation
            elif name == "mosquito":
                score += 3.0  

            # Cards with no predators (like Whale) hard to beat
            elif predators_count == 0: 
                score += 5.0  
                
            stats[name] = score
        
        return stats

    def get_opening_strategy(self, possible, state):
        """Choose the best opening move"""
        if len(possible) == 1:  # Only pass option (just chameleon)
            return possible[0]
        
        best_play = possible[1]  # First non-pass option
        best_score = -999
        
        for play in possible[1:]:  # Skip pass
            if len(play.cards) == 0:
                continue
                
            score = self.evaluate_opening_play(play, state)
            if score > best_score:
                best_score = score
                best_play = play
        
        return best_play

    def evaluate_opening_play(self, play, state):
        """Score an opening play based on strategic value"""
        score = 0
        
        # Lead animal analysis
        lead_animal = play.cards[0].name
        animal_info = self.deck_info[lead_animal]
        
        # Prefer cards with few predators (harder to beat)
        predator_count = len(animal_info["predator_names"])
        score += (10 - predator_count) * 3
        
        # Prefer playing multiple cards to reduce hand size
        score += len(play.cards) * 2
        
        # Prefer common cards over rare ones for opening
        rarity = animal_info["count"] / 60  # Approximate
        score += (1 - rarity) * 5
        
        # Special bonus for cards that can beat many others
        prey_count = len(animal_info["prey_names"])
        score += prey_count * 1.5

        # Use our precomputed animal stats
        score += self.animal_stats.get(lead_animal, 0) * 0.5
        
        return score

    def get_response_strategy(self, lastplay, possible, state):
        """Choose how to respond to opponent's play"""
        if len(possible) == 1:  # Only pass option
            return possible[0]
        
        # Analyze the current play we need to beat
        current_play_animal = lastplay.cards[0].name
        current_play_count = len(lastplay.cards)
        
        best_play = possible[0]  # Default to pass
        best_score = 0  # Pass gets base score of 0
        
        for play in possible[1:]:  # Evaluate non-pass options
            score = self.evaluate_response_play(play, current_play_animal, current_play_count, state)
            if score > best_score:
                best_score = score
                best_play = play
        
        return best_play

    def evaluate_response_play(self, play, target_animal, target_count, state):
        """Score a response play"""
        score = 0
        lead_animal = play.cards[0].name
        animal_info = self.deck_info[lead_animal]
        
        # Check if we're using predator strategy
        is_predator = lead_animal in self.deck_info[target_animal]["predator_names"]
        
        if is_predator:
            # Predator play - very good!
            score += 15
            # Bonus for using predators with few predators themselves
            predator_count = len(animal_info["predator_names"])
            score += (8 - predator_count) * 2
        else:
            # Same animal, bigger group
            score += 10
            # Bonus if this animal is generally strong
            score += (8 - len(animal_info["predator_names"])) * 1
        
        # Penalty for using too many cards
        card_usage_penalty = len(play.cards) * 0.8
        score -= card_usage_penalty
        
        # Consider hand size - if we have many cards, be more aggressive
        my_hand_size = next((p.handsize for p in state.players if p.name == "MyAI"), 15)
        if my_hand_size > 10:
            score += 3  # More aggressive when we have many cards
        
        # Bonus for using cards that are common (save rare ones)
        rarity = animal_info["count"] / 60
        score += rarity * 2

        # Use our precomputed animal stats
        score += self.animal_stats.get(lead_animal, 0) * 0.3

        # Special card usage evaluation
        score += self.evaluate_special_card_usage(play)
        
        return score

    def evaluate_special_card_usage(self, play):
        """Evaluate how well we're using special cards"""
        score = 0
        has_chameleon = any(card.name == "chameleon" for card in play.cards)
        has_mosquito = any(card.name == "mosquito" for card in play.cards)
        
        if has_chameleon:
            # Chameleon is best used to strengthen already strong plays
            base_animal = next((c for c in play.cards if c.name != "chameleon"), None)
            if base_animal:
                base_strength = self.animal_stats.get(base_animal.name, 0)
                score += base_strength * 0.5  # Bonus proportional to base strength
        
        if has_mosquito:
            # Mosquito should ideally be used with Elephant
            has_elephant = any(card.name == "elephant" for card in play.cards)
            if has_elephant:
                score += 8  # Good use of mosquito
            else:
                score -= 3  # Wasted mosquito
        
        return score

    def update_card_tracking(self, state):
        """Track which cards have been played"""
        # Update from game history (only look at the most recent plays to avoid double-counting)
        if len(state.history) > 0:
            # Only process new plays since last update
            start_index = getattr(self, 'last_processed_index', 0)
            for i in range(start_index, len(state.history)):
                play = state.history[i]
                for card in play.cards:
                    card_name = self.name_by_id.get(card.id)
                    if card_name:
                        self.cards_played[card_name] += 1
                        self.total_cards_played += 1
            self.last_processed_index = len(state.history)

    def play(self, lastplay, possible, state):
        # Update card tracking based on game state
        self.update_card_tracking(state)
        
        if lastplay is None:
            # Opening move
            return self.get_opening_strategy(possible, state)
        else:
            # Response move
            return self.get_response_strategy(lastplay, possible, state)