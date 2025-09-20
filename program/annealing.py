import random
import math
from solution import Solution

class SimulatedAnnealing:
    def __init__(self, problem, t0, alpha, min_temp, max_iter, max_att, verbose=False):
        self.problem = problem
        self.t0 = t0 # initial temperature
        self.alpha = alpha # cooling rate
        self.min_temp = min_temp
        self.max_iter = max_iter
        self.max_att = max_att
        self.verbose = verbose

    def __create__(self): # greedy search
        unvisited = set(city.id for city in self.problem.cities if city.id != 1)
        pickups_done = set()
        route = [1]

        while unvisited:
            candidates = [city for city in unvisited # candidate must be pickups or deliveries whose pickups are already done
                if self.problem.cities[city - 1].node_type == 0 or
                self.problem.cities[city - 1].related in pickups_done
            ]
            next_city = min(candidates, key=lambda c: self.problem.cost(route[-1], c)) # closest candidate

            route.append(next_city)
            unvisited.remove(next_city)
            
            if self.problem.cities[next_city - 1].node_type == 0:
                pickups_done.add(next_city)
        route.append(1)
        return Solution(route, self.problem.evaluate(route))

    def __explore__(self, current_solution):
        size = self.problem.size
        best_neighbor = None
        best_cost = float('inf')

        pos = {city_id: idx for idx, city_id in enumerate(current_solution.value)}
        for _ in range(self.max_att):
            i, j = random.sample(range(1, size-1), 2) # exclude depot

            if self.problem.is_swap_valid(current_solution.value, i, j, pos):
                neighbor_cost = current_solution.cost + self.problem.swap_cost(current_solution.value, i, j)
                if neighbor_cost < best_cost:
                    neighbor_value = current_solution.value.copy()
                    neighbor_value[i], neighbor_value[j] = neighbor_value[j], neighbor_value[i]
                    best_cost = neighbor_cost
                    best_neighbor = Solution(neighbor_value, neighbor_cost)

        if best_neighbor:
            return best_neighbor
        return current_solution

    def run(self):
        current_solution = self.__create__()
        best_solution = current_solution
        temperature = self.t0

        for iteration in range(self.max_iter):
            if temperature < self.min_temp:
                break

            neighbor_solution = self.__explore__(current_solution)
            delta = neighbor_solution.cost - current_solution.cost

            if delta < 0 or random.random() < math.exp(-delta / temperature):
                current_solution = neighbor_solution
                if current_solution.cost < best_solution.cost:
                    best_solution = current_solution

            if self.verbose:
                print(f"Iter {iteration}: T={temperature:.3f}, Cost={current_solution.cost}, Best={best_solution.cost}")

            temperature *= self.alpha # cooling step

        return best_solution
