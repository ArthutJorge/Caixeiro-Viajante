import random
from solution import Solution

class Chromosome:
    def __init__(self, keys, fitness):
        self.keys = keys
        self.fitness = fitness

    def __lt__(self, other): # compare two chromosomes by fitness
        return self.fitness < other.fitness


class TSPDecoder:
    def __init__(self, problem):
        self.problem = problem
        self.pickups = set() 
        self.deliveries = {}
        self.id_map = []

        for city in self.problem.cities:
            if city.id != 1: # depot
                self.id_map.append(city.id)
                if city.node_type == 0:
                    self.pickups.add(city.id)
                else:
                    self.deliveries[city.id] = city.related

    def decode(self, keys):
        route = [city for _, city in sorted(zip(keys, self.id_map))]
        full_route = [1] + route + [1]
        cost = self.problem.evaluate(full_route)

        visited = set()
        for node in route:
            if node in self.pickups:
                visited.add(node)
            else:
                if self.deliveries[node] not in visited:
                    cost += 1e6 # penalize if delivery is done before its pickup

        return full_route, cost

class BRKGA:
    def __init__(self, decoder, n_genes, population_size, elite_frac, mutant_frac, bias, generations, verbose=False):
        self.decoder = decoder
        self.n_genes = n_genes
        self.pop_size = population_size
        self.n_elites = max(1, int(elite_frac * population_size))
        self.n_mutants = int(mutant_frac * population_size)
        self.n_offspring = population_size - self.n_elites - self.n_mutants
        self.bias = bias
        self.generations = generations
        self.verbose = verbose

    def _create_population(self):
        population = []
        for _ in range(self.pop_size):
            keys = [random.random() for _ in range(self.n_genes)]  
            fitness = self.decoder.decode(keys)[1]               
            population.append(Chromosome(keys, fitness))
        return population

    def _evolve_generation(self, elites, non_elites):
        mutants = []
        for _ in range(self.n_mutants):
            keys = [random.random() for _ in range(self.n_genes)]
            fitness = self.decoder.decode(keys)[1]
            mutants.append(Chromosome(keys, fitness))

        offspring = []
        while len(offspring) < self.n_offspring:
            e, n = random.choice(elites), random.choice(non_elites)
            keys = [e.keys[i] if random.random() < self.bias else n.keys[i] for i in range(self.n_genes)]
            fitness = self.decoder.decode(keys)[1]
            offspring.append(Chromosome(keys, fitness))

        return elites + mutants + offspring

    def run(self):
        population = self._create_population()
        best = min(population)

        for gen in range(1, self.generations + 1):
            population.sort()
            elites, non_elites = population[:self.n_elites], population[self.n_elites:]
            population = self._evolve_generation(elites, non_elites)

            curr_best = min(population)
            if curr_best.fitness < best.fitness:
                best = curr_best
            if self.verbose:
                print(f"Gen {gen}: Best fitness = {best.fitness}")

        route, cost = self.decoder.decode(best.keys)
        return Solution(route, cost)
