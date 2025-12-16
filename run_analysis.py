"""
Main script to run both classical and quantum analysis of Memory-2 strategies
"""

import sys
import numpy as np

print("="*80)
print(" MEMORY-2 STRATEGY ANALYSIS: CLASSICAL VS QUANTUM COMPUTING")
print("="*80)

# Run classical analysis
print("\n\nPART 1: CLASSICAL ANALYSIS")
print("="*80)

try:
    from classical_memory2 import analyze_memory2_strategies_sample
    classical_results = analyze_memory2_strategies_sample()
except Exception as e:
    print(f"Error in classical analysis: {e}")
    classical_results = None

# Run quantum analysis
print("\n\n\nPART 2: QUANTUM COMPUTING ANALYSIS")
print("="*80)

try:
    from quantum_memory2 import demonstrate_quantum_memory2, QISKIT_AVAILABLE

    if not QISKIT_AVAILABLE:
        print("\nQiskit not available. Installing required packages...")
        print("Please run: pip install -r requirements.txt")
        quantum_results = None
    else:
        quantum_results = demonstrate_quantum_memory2()
except Exception as e:
    print(f"Error in quantum analysis: {e}")
    import traceback
    traceback.print_exc()
    quantum_results = None

# Summary
print("\n\n\nFINAL SUMMARY")
print("="*80)

if classical_results:
    print("\n✓ Classical analysis completed successfully")
    print("  - Analyzed well-known strategies and random samples")
    print("  - Found top-performing strategies")
    print("  - Identified Nash equilibrium candidates")

if quantum_results:
    print("\n✓ Quantum analysis completed successfully")
    print("  - Demonstrated quantum superposition approach")
    print("  - Applied Grover's search algorithm")
    print("  - Compared with classical random sampling")
    print(f"  - Theoretical speedup for full problem: ~256x")

print("\n" + "="*80)
print(" ANALYSIS COMPLETE")
print("="*80)
print("\nFor detailed review, see: REVIEW_MEMORY2_STRATEGY.md")
print("For classical code: classical_memory2.py")
print("For quantum code: quantum_memory2.py")
print("="*80)
