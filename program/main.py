import os
from tsp import TSP
from annealing import SimulatedAnnealing  
from brkga import BRKGA, TSPDecoder  

def main():
    path = os.path.join(os.path.dirname(__file__), "instances", "pdtsp-n105")
    cities = TSP.read_cities(path)
    problem = TSP(cities)

    sa = SimulatedAnnealing(problem, t0=1000, alpha=0.999, min_temp=0.01, max_iter=20000, max_att=500, verbose=True)
    brkga = BRKGA(decoder=TSPDecoder(problem), n_genes=len(problem.cities)-1, population_size=len(cities), 
                  elite_frac=0.2, mutant_frac=0.1,bias=0.75, generations=2000, verbose=True)

    sa_solution = sa.run()
    print("Simulated Annealing:")
    print("Best cost found:", sa_solution.cost)
    print("Best route:", sa_solution.value)

    brkga_solution = brkga.run()
    print("\nBRKGA:")
    print("Best cost found:", brkga_solution.cost)
    print("Best route:", brkga_solution.value)

if __name__ == "__main__":
    main()
