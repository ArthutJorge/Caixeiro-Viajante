import math

class City:
    def __init__(self, id, x, y, node_type, related):
        self.id = int(id)
        self.x = int(x)
        self.y = int(y)
        self.node_type = int(node_type) # 0 = pickup, 1 = delivery, -1 = depot
        self.related = int(related) # -1 = None

    def distance_to(self, other):
        dx = self.x - other.x
        dy = self.y - other.y
        return math.ceil(math.sqrt(dx*dx + dy*dy))


class TSP:
    def __init__(self, cities):
        self.cities = cities
        self.n_cities = len(cities)
        self.distances = [[cities[i].distance_to(cities[j]) if i != j else 0 for j in range(self.n_cities)] for i in range(self.n_cities)]

    @property
    def size(self):
        return self.n_cities

    def cost(self, a, b):
        return self.distances[a-1][b-1]
    
    def evaluate(self, route):
        return sum(self.cost(route[i], route[i+1]) for i in range(len(route) - 1))
    
    def is_swap_valid(self, route, i, j, pos):
        a, b = route[i], route[j]
        pos[a], pos[b] = j, i  # simulate swap

        for id in (a, b): # pickup must come before its delivery
            if (self.cities[id-1].node_type == 0 and pos[id] > pos[self.cities[id-1].related]) or \
                (self.cities[id-1].node_type == 1 and pos[self.cities[id-1].related] > pos[id]):
                pos[a], pos[b] = i, j  # reverts state
                return False

        pos[a], pos[b] = i, j  # reverts state
        return True

    def swap_cost(self, route, i, j):
        if i > j:
            i, j = j, i

        delta = 0
        # check edges connected to the swapped positions
        for index in (i, j):
            swapped_city = route[j] if index == i else route[i]
            previous_city = route[index - 1]  
            next_city = route[index + 1]

            # remove old edge cost and add new edge cost from prev to swapped city
            delta += self.cost(previous_city, swapped_city) - self.cost(previous_city, route[index])

            # add cost for edge from swapped city to next city if next city is not swapped
            if next_city not in (route[i], route[j]):
                delta += self.cost(swapped_city, next_city) - self.cost(route[index], next_city)
                
        # if swapped cities are adjacent, add the reversed edge cost
        if j == i + 1:
            delta += self.cost(route[j], route[i])

        return delta

    @staticmethod
    def read_cities(filename):
        cities = []
        with open(filename) as file:
            num_cities = int(file.readline().strip())
            line = file.readline().strip().split()
            city_id, x, y = int(line[0]), int(float(line[1])), int(float(line[2]))
            cities.append(City(city_id, x, y, node_type=-1, related=-1))

            for _ in range(num_cities - 1):
                line = file.readline().strip().split()
                city_id, x, y, node_type, related = int(line[0]), int(float(line[1])), int(float(line[2])), int(line[3]), int(line[4])
                cities.append(City(city_id, x, y, node_type, related))

        return cities