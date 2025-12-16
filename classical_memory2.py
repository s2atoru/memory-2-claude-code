"""
Classical Implementation of Memory-2 Strategy in Iterated Prisoner's Dilemma

This module implements a classical algorithm to simulate and analyze
Memory-2 strategies in the Iterated Prisoner's Dilemma game.
"""

import numpy as np
from typing import List, Tuple, Dict
import itertools
from collections import defaultdict
import time


class PrisonersDilemma:
    """Payoff matrix for Prisoner's Dilemma"""

    def __init__(self, R=3, S=0, T=5, P=1):
        """
        Initialize payoff matrix
        R: Reward for mutual cooperation
        S: Sucker's payoff
        T: Temptation to defect
        P: Punishment for mutual defection
        """
        self.R = R
        self.S = S
        self.T = T
        self.P = P

        # Payoff matrix: [row_action][col_action]
        # 0 = Cooperate, 1 = Defect
        self.payoff_matrix = np.array([
            [R, S],  # I cooperate
            [T, P]   # I defect
        ])

    def get_payoff(self, my_action: int, opp_action: int) -> int:
        """Get payoff for my action against opponent's action"""
        return self.payoff_matrix[my_action, opp_action]


class Memory2Strategy:
    """
    Represents a Memory-2 strategy

    A strategy is defined by 16 bits (one for each possible state)
    State = (my_t-2, my_t-1, opp_t-2, opp_t-1)
    Each bit indicates action: 0 = Cooperate, 1 = Defect
    """

    def __init__(self, strategy_bits: int, initial_actions: Tuple[int, int] = (0, 0)):
        """
        Initialize strategy
        strategy_bits: integer from 0 to 65535 representing the strategy
        initial_actions: tuple of (my_first_action, my_second_action)
        """
        self.strategy_bits = strategy_bits
        self.initial_actions = initial_actions
        # Convert to 16-bit array
        self.strategy = [(strategy_bits >> i) & 1 for i in range(16)]

    def get_action(self, state: Tuple[int, int, int, int]) -> int:
        """
        Get action for given state
        state: (my_t-2, my_t-1, opp_t-2, opp_t-1)
        returns: 0 (Cooperate) or 1 (Defect)
        """
        # Convert state tuple to index (0-15)
        state_index = (state[0] << 3) | (state[1] << 2) | (state[2] << 1) | state[3]
        return self.strategy[state_index]

    def __repr__(self):
        return f"Strategy({self.strategy_bits:05d}, bits={self.strategy})"


class GameSimulator:
    """Simulates games between two Memory-2 strategies"""

    def __init__(self, game: PrisonersDilemma, rounds: int = 200):
        self.game = game
        self.rounds = rounds

    def simulate_game(self, strategy1: Memory2Strategy, strategy2: Memory2Strategy) -> Tuple[float, float]:
        """
        Simulate a game between two strategies
        Returns: (payoff1, payoff2)
        """
        # Initialize history with first two moves
        history1 = list(strategy1.initial_actions)
        history2 = list(strategy2.initial_actions)

        payoff1 = 0
        payoff2 = 0

        # First two rounds use initial actions
        for i in range(2):
            p1 = self.game.get_payoff(history1[i], history2[i])
            p2 = self.game.get_payoff(history2[i], history1[i])
            payoff1 += p1
            payoff2 += p2

        # Remaining rounds use strategy based on memory-2
        for round_num in range(2, self.rounds):
            # Current state for each player
            state1 = (history1[-2], history1[-1], history2[-2], history2[-1])
            state2 = (history2[-2], history2[-1], history1[-2], history1[-1])

            # Get actions from strategies
            action1 = strategy1.get_action(state1)
            action2 = strategy2.get_action(state2)

            # Calculate payoffs
            p1 = self.game.get_payoff(action1, action2)
            p2 = self.game.get_payoff(action2, action1)

            payoff1 += p1
            payoff2 += p2

            # Update history
            history1.append(action1)
            history2.append(action2)

        # Return average payoff per round
        return payoff1 / self.rounds, payoff2 / self.rounds


class StrategyAnalyzer:
    """Analyzes Memory-2 strategies to find optimal ones"""

    def __init__(self, game: PrisonersDilemma, rounds: int = 200):
        self.game = game
        self.simulator = GameSimulator(game, rounds)
        self.rounds = rounds

    def create_special_strategies(self) -> Dict[str, Memory2Strategy]:
        """Create well-known strategies"""
        strategies = {}

        # All-C: Always cooperate (all bits 0)
        strategies['All-C'] = Memory2Strategy(0b0000000000000000, (0, 0))

        # All-D: Always defect (all bits 1)
        strategies['All-D'] = Memory2Strategy(0b1111111111111111, (1, 1))

        # Tit-for-Tat (memory-1 embedded in memory-2)
        # Copy opponent's last action
        tft_bits = 0
        for i in range(16):
            # State: (my_t-2, my_t-1, opp_t-2, opp_t-1)
            opp_t_1 = i & 0b0001  # Extract opp_t-1
            if opp_t_1 == 1:
                tft_bits |= (1 << i)
        strategies['Tit-for-Tat'] = Memory2Strategy(tft_bits, (0, 0))

        # Grim Trigger: Cooperate until opponent defects, then always defect
        grim_bits = 0
        for i in range(16):
            my_t_2 = (i >> 3) & 1
            my_t_1 = (i >> 2) & 1
            opp_t_2 = (i >> 1) & 1
            opp_t_1 = i & 1

            # If I defected before, keep defecting
            # If opponent ever defected, I defect
            if my_t_1 == 1 or opp_t_1 == 1 or opp_t_2 == 1:
                grim_bits |= (1 << i)
        strategies['Grim-Trigger'] = Memory2Strategy(grim_bits, (0, 0))

        # Win-Stay-Lose-Shift (Pavlov)
        # Repeat action if payoff was good, change if bad
        # Simplified: cooperate if last round was CC or DD, defect otherwise
        wsls_bits = 0
        for i in range(16):
            my_t_1 = (i >> 2) & 1
            opp_t_1 = i & 1

            # If last round was CD or DC, change action (XOR)
            if my_t_1 != opp_t_1:
                wsls_bits |= (1 << i)
        strategies['WSLS'] = Memory2Strategy(wsls_bits, (0, 0))

        return strategies

    def tournament(self, strategies: List[Memory2Strategy], verbose: bool = False) -> np.ndarray:
        """
        Run round-robin tournament among strategies
        Returns: payoff matrix of shape (n_strategies, n_strategies)
        """
        n = len(strategies)
        payoff_matrix = np.zeros((n, n))

        start_time = time.time()

        for i in range(n):
            for j in range(n):
                p1, p2 = self.simulator.simulate_game(strategies[i], strategies[j])
                payoff_matrix[i, j] = p1

            if verbose and (i + 1) % 100 == 0:
                elapsed = time.time() - start_time
                print(f"Processed {i+1}/{n} strategies ({elapsed:.2f}s)")

        return payoff_matrix

    def find_nash_equilibria(self, payoff_matrix: np.ndarray, strategies: List[Memory2Strategy],
                            threshold: float = 0.01) -> List[int]:
        """
        Find Nash equilibria (approximate)
        A strategy is in Nash equilibrium if no player can improve by unilaterally changing strategy
        """
        n = len(strategies)
        nash_candidates = []

        for i in range(n):
            is_nash = True
            for j in range(n):
                if i != j:
                    # Check if player 1 can improve by switching from i to j
                    # when playing against strategy i
                    current_payoff = payoff_matrix[i, i]
                    alternative_payoff = payoff_matrix[j, i]

                    if alternative_payoff > current_payoff + threshold:
                        is_nash = False
                        break

            if is_nash:
                nash_candidates.append(i)

        return nash_candidates

    def find_top_strategies(self, payoff_matrix: np.ndarray, top_k: int = 10) -> List[Tuple[int, float]]:
        """
        Find top-k strategies by average payoff
        Returns: list of (strategy_index, average_payoff)
        """
        avg_payoffs = np.mean(payoff_matrix, axis=1)
        top_indices = np.argsort(avg_payoffs)[-top_k:][::-1]
        return [(idx, avg_payoffs[idx]) for idx in top_indices]


def analyze_memory2_strategies_sample():
    """
    Analyze a sample of Memory-2 strategies
    Due to computational constraints, we analyze a subset
    """
    print("="*70)
    print("Memory-2 Strategy Analysis (Classical Implementation)")
    print("="*70)

    # Initialize game
    game = PrisonersDilemma(R=3, S=0, T=5, P=1)
    analyzer = StrategyAnalyzer(game, rounds=200)

    # Create special strategies
    print("\n1. Creating well-known strategies...")
    special_strategies = analyzer.create_special_strategies()

    for name, strategy in special_strategies.items():
        print(f"   {name}: strategy_bits={strategy.strategy_bits:016b}")

    # Run tournament on special strategies
    print("\n2. Running tournament on well-known strategies...")
    strategy_list = list(special_strategies.values())
    strategy_names = list(special_strategies.keys())

    payoff_matrix = analyzer.tournament(strategy_list, verbose=False)

    print("\n   Payoff Matrix:")
    print("   " + " ".join(f"{name:>12}" for name in strategy_names))
    for i, name in enumerate(strategy_names):
        print(f"   {name:>12}", end="")
        for j in range(len(strategy_names)):
            print(f" {payoff_matrix[i,j]:>12.3f}", end="")
        print()

    # Analyze results
    print("\n3. Analysis Results:")
    print("\n   Average Payoffs:")
    avg_payoffs = np.mean(payoff_matrix, axis=1)
    for i, name in enumerate(strategy_names):
        print(f"   {name:>15}: {avg_payoffs[i]:.3f}")

    # Sample random strategies
    print("\n4. Sampling random strategies...")
    np.random.seed(42)
    n_samples = 1000
    sample_strategies = [Memory2Strategy(np.random.randint(0, 2**16), (0, 0))
                        for _ in range(n_samples)]

    print(f"   Generated {n_samples} random strategies")

    # Run tournament on sample
    print(f"\n5. Running tournament on {n_samples} random strategies...")
    print("   (This may take a few minutes...)")

    start_time = time.time()
    sample_payoff_matrix = analyzer.tournament(sample_strategies, verbose=True)
    elapsed = time.time() - start_time

    print(f"\n   Tournament completed in {elapsed:.2f} seconds")
    print(f"   Processed {n_samples * n_samples:,} games")
    print(f"   Games per second: {(n_samples * n_samples) / elapsed:.2f}")

    # Find top strategies
    print("\n6. Top 10 strategies by average payoff:")
    top_strategies = analyzer.find_top_strategies(sample_payoff_matrix, top_k=10)

    for rank, (idx, avg_payoff) in enumerate(top_strategies, 1):
        strategy = sample_strategies[idx]
        print(f"   Rank {rank:2d}: Strategy {strategy.strategy_bits:05d} " +
              f"(bits={strategy.strategy_bits:016b}) - Avg Payoff: {avg_payoff:.3f}")

    # Find Nash equilibria candidates
    print("\n7. Searching for Nash equilibria candidates...")
    nash_indices = analyzer.find_nash_equilibria(sample_payoff_matrix, sample_strategies)

    print(f"   Found {len(nash_indices)} Nash equilibrium candidates:")
    for idx in nash_indices[:10]:  # Show first 10
        strategy = sample_strategies[idx]
        avg_payoff = np.mean(sample_payoff_matrix[idx])
        print(f"   Strategy {strategy.strategy_bits:05d} " +
              f"(bits={strategy.strategy_bits:016b}) - Avg Payoff: {avg_payoff:.3f}")

    # Compare with special strategies
    print("\n8. Comparing with well-known strategies:")
    print("\n   Adding special strategies to comparison...")

    all_strategies = strategy_list + sample_strategies
    combined_payoff = np.zeros((len(all_strategies), len(all_strategies)))

    # Copy sample payoff matrix
    combined_payoff[len(strategy_list):, len(strategy_list):] = sample_payoff_matrix

    # Calculate games between special and sample strategies
    for i in range(len(strategy_list)):
        for j in range(len(sample_strategies)):
            p1, p2 = analyzer.simulator.simulate_game(strategy_list[i], sample_strategies[j])
            combined_payoff[i, len(strategy_list) + j] = p1
            combined_payoff[len(strategy_list) + j, i] = p2

    # Games between special strategies
    combined_payoff[:len(strategy_list), :len(strategy_list)] = payoff_matrix

    # Find overall top strategies
    print("\n9. Overall top 10 strategies (including well-known):")
    top_overall = analyzer.find_top_strategies(combined_payoff, top_k=10)

    for rank, (idx, avg_payoff) in enumerate(top_overall, 1):
        if idx < len(strategy_list):
            name = strategy_names[idx]
            print(f"   Rank {rank:2d}: {name:>15} - Avg Payoff: {avg_payoff:.3f}")
        else:
            strategy = sample_strategies[idx - len(strategy_list)]
            print(f"   Rank {rank:2d}: Strategy {strategy.strategy_bits:05d} " +
                  f"(bits={strategy.strategy_bits:016b}) - Avg Payoff: {avg_payoff:.3f}")

    print("\n" + "="*70)
    print("Analysis Complete")
    print("="*70)

    return {
        'special_strategies': special_strategies,
        'sample_strategies': sample_strategies,
        'payoff_matrix': combined_payoff,
        'top_strategies': top_overall
    }


if __name__ == "__main__":
    results = analyze_memory2_strategies_sample()
