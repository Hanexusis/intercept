from enum import Enum

def intercept(roads, stations, start, friendStart):
    """
    Function description: Determines the cheapest path to intercept via roads, a friend going through a 
    train station loop at the exact time, based on cost and then time.

    Approach: 
    Because it is possible for you to loop back around to the same location, with the train being in a 
    different location compared to the beginning, it is necessary to account for all of the possible 
    combinations of you being in the same location with the train being in a different position, as you can 
    determine if you can continue the search if the train is in a different position, or abort if both you 
    and the train are back at the respective starting locations as no progress is made. 
    
    The solution to this takes heavy inspiration from Applied 6 Problem 3. Since all travel times are based 
    on discrete minutes, this means that if the train travels for t minutes, the number of possible 
    locations the train can be in is also t, as the location of the train in the loop is directly related 
    to how many minutes it is in for its current loop. This is important as we can infer where the train is 
    at any moment just based off how many minutes has passed in its latest loop. This means that if we 
    create t copies for every location, we can create a space-time vertex to represent every possible 
    UNIQUE combination of where you are and how many minutes are you into the current train loop. 
    
    We can then model the roads, by connecting each space-time vertex, to the next space-time vertex 
    representing the next location and the time in the loop you'd arrive at (by moduloing the time you'd 
    arrive by the minutes the loop takes, to account for the train entering a new loop). The weights for 
    the edges will still be both the cost and time taken to get from one location to another. In the code, 
    since the vertices only need to be inferred from the edge tuples, all of this is done during the 
    creation of the edge tuples. This creates a massive graph modelling every space-time state in the 
    graph, with edges connecting them based on roads to allow moving from one space-time state to the next.
    
    Now that the massive space-time graph model is complete, we can then use Djikstra to derive the 
    cheapest path to reach every space-time vertex, which we'll then filter out for valid space-time 
    DESTINATIONS later. Every time a cheaper path to a space-time vertex is found, the vertex will be 
    updated with the cost, time, and previous vertex of the path. Since each of these vertices are 
    representing a unique combination, if we ever discover a space-time vertex we've already visited, 
    Djikstra will ignore it, which is necessary because going back to the same space-time vertex would mean 
    going back to a previous state and making no progress. By the end, this would mean we have now obtained 
    the cheapest path to reach each space-time state, and can also figure out the path there via previous 
    vertex backtracking.

    Now that we have the cheapest path to each state, we can then figure out which space-time states would 
    actually lead to you being in the right station location at the same time the train is also there. To 
    do this, all that's needed is to begin from the station the friend is starting from with a time of 0, 
    and for each subsequent station add up the time that's needed to get to said station. This leaves us 
    with a list of valid space-time destination states for each station for where and when we need to be to 
    intercept the train. Since we already have a list of the cheapest path to each space-time state, all 
    that's left is to just sort all of the destination states, get the state that is cheapest to get to, 
    and perform previous vertex backtracking to obtain the path. We can then return the cost, time (both of 
    which were already stored in the vertex after Djikstra), and path.

    :Input:
        roads: List of all roads in the tuple format ({from}, {to}, {cost}, {time})
        stations: List of all stations in the tuple format ({station}, {time to next station})
        start: ID of your starting location
        friendStart: ID of your friend's starting location
    :Output, return or postcondition: Tuple containing the cost, time, and list of locations needed for the 
    cheapest path to intercept via roads

    :Time complexity: O(R log L), where R is the number of roads, and L is the number of locations
    :Time complexity analysis: 
    Iterating through each station is O(L), as stations are still locations. 
    
    Initialising and appending the space-time edge tuples take O(R) each, because although it technically 
    takes O(t * R), where t is the number of discrete minutes it takes the train to complete a loop, 
    because we know that there are a maximum of 20 stations, each taking 5 minutes, it means that there can 
    only be a maximum of 100 minutes due to the unique bounds of this problem, meaning O(100 * R) + O(100 * 
    R) = O(R) + O(R) = O(R). From this point on, all instances of t will directly be replaced with 100.

    The creation of the graph then takes O(100R + 100L) = O(R + L) = O(R), since R is about L^2 when the 
    graph is dense. Performing Djikstra then takes O(100R log 100V) = (R log L).

    Getting possible destination vertices takes O(100L) = O(L), as we'll have to cycle through up to 100L 
    stations, but obtaining the vertex is O(1) since this MinHeap has a separate array keeping track of the 
    index of each Vertex, meaning O(100L * 1) = O(L). Sorting to get the cheapest destination vertex costs O
    (L log L), as brought up on Ed: https://edstem.org/au/courses/22504/discussion/2558183. Finally, 
    backtracking from the chosen destination vertex is O(L), as we'll have
    to cycle backwards through up to potentially all space-time vertices.

    Ultimately, this means the complexity will be O(L) + O(R) + O(R) + (R log L) + O(L) + O(L log L) + O(L) = O(R log L) + O(L log L) = O(R log L) since R is about L^2 when the graph is dense. 

    :Space complexity: O(L + R), where R is the number of roads, and L is the number of locations
    :Space complexity analysis:
    Iterating through the list to get the number of copies is O(1). Creating the edge tuple of every 
    space-time edge is O(100R) = O(R), because we know that there are a maximum of 20 stations, each taking 
    5 minutes, it means that there can only be a maximum of 100 minutes due to the unique bounds of this 
    problem, meaning O(100 * R) = O(R). From this point on, all instances of t will directly be replaced 
    with 100.

    Creating the graph where every space-time vertex and edge needs to be created then takes O(100L + 100R) 
    = O(L + R). Performing Djikstra then takes up O(L) space.

    Getting all of the possible space-time destinations takes O(L), because every location could be a 
    station, and every station has one space-time destination to be stored. Sorting the collection of 
    space-time destinations is then O(1), since Python's sorting function takes O(1) complexity as it's 
    in-place, as documented here: https://docs.python.org/3/library/stdtypes.html#list.sort. Finally, 
    backtracking for the chosen space-time vertex takes O(100L) = O(L), as you might need to traverse 
    through and store every space-time vertex to reach the beginning.

    Ultimately, all of this culminates in a complexity of O(1) + O(R) + O(L + R) + O(L) + O(L) + O(1) + O
    (L) = O(L + R).
    """

    # Calculate time taken for train to complete a loop, 
    # will serve as a bound and for how many time copies are needed
    copies = 0
    for station in stations:
        time_station = station[1]
        copies += time_station

    # Form list containing every edge from each space-time state to another
    edges = [] * (len(roads) * copies)
    for road in roads:
        start_road, end_road, cost_road, time_road = road[0], road[1], road[2], road[3]
        start_id_base = start_road * copies
        end_id_base = end_road * copies

        for i in range(copies):
            tuple = (start_id_base + i, end_id_base + ((i + time_road) % copies), cost_road, time_road)
            edges.append(tuple)

    # Create graph and perform Djikstra
    graph = Graph(edges, True)
    start_id = start * copies
    graph.djikstra(start * copies)
    
    # Calculate possible outcomes
    possible_outcomes = []
    index_shift = -1
    for i in range (len(stations)):
        if stations[i][0] == friendStart:
            index_shift = i
            break

    # Get all possible time-space destinations where we arrive at the same spot at the same time as the train
    time_counter = 0
    for i in range (len(stations)):
        curr_index = (i + index_shift) % len(stations)
        id = stations[curr_index][0] * copies + time_counter
        outcome = graph.vertices[id]
        possible_outcomes.append(outcome)

        time_counter += stations[curr_index][1]

    # Find best destination
    if len(possible_outcomes) < 0:
        return None
    possible_outcomes.sort()
    best_outcome = possible_outcomes[0]

    # Backtrack to find path to get to best outcome
    if best_outcome.cost < 0:
        return None
    path = best_outcome.backtrack(graph.size)
    for i in range (len(path)):
        path[i] = path[i].id // copies
    
    result = (best_outcome.cost, best_outcome.time, path)
    return (result)


class NodeState(Enum):
    UNKNOWN = 0
    DISCOVERED = 1
    VISITED = 2

class Graph:
    def __init__(self, edge_tuples, directedBool):
        """
        Function description: Produces a Graph object
        :Input:
            edge_tuples: List of edge_tuples with the following format: ({To}, {From}, {Cost(optional)}, {Time(optional)})
            directedBool: True if this is a directed graph
        :Output, return or postcondition: Graph is initialised with all vertices and edges
        :Time complexity: O(n), where n is the number of tuples
        :Time complexity analysis: Each tuple must be iterated across once to get the size, and another
        time to create all the edges, so O(n) + O(n) = O(2n) = O(n)
        :Space complexity: O(V + E), where V and E are the number of vertices and edges in the graph respectively
        :Space complexity analysis: All the individual vertices and edges in the graph must be created and stored,
        and each Vertex and Edge takes up constant space, so O(V * 1) + O(E * 1) = O(V + E)
        """
        self.size = Graph.count_vertices(edge_tuples)
        self.vertices = [None] * self.size

        for i in range (self.size):
            self.vertices[i] = Vertex(i)
        
        # Create edge for each tuple
        for edge_tuple in edge_tuples:
            start_id = edge_tuple[0]
            end_id = edge_tuple[1]
            cost = 1
            time = 1

            if len(edge_tuple) >= 3:
                cost = edge_tuple[2]

            if len(edge_tuple) >= 4:
                time = edge_tuple[3]

            edgeTo = Edge(self.vertices[start_id], self.vertices[end_id], cost, time)
            self.vertices[start_id].edges.append(edgeTo)

            # Create edge back if graph is undirected
            if (not directedBool):
                edgeBack = Edge(self.vertices[end_id], self.vertices[start_id], cost, time)
                self.vertices[end_id].edges.append(edgeBack)

    def count_vertices(edge_tuples):
        """
        Function description: Counts the number of vertices in graph based on given edge_tuples
        :Input:
            edge_tuples: List of edge_tuples with the first value being the vertex ID.
        :Output, return or postcondition:  Returns number of vertices in graph based on edge_tuples
        :Time complexity: O(n), where n is the number of tuples in edge_tuples
        :Time complexity analysis: n tuples need to be checked, each taking constant time, so O(n * 1) = O(n)
        :Space complexity: O(1)
        :Space complexity analysis: Only the highest value among the edge tuples is stored, making it constant
        """
        highest = 0
        
        for edge_tuple in edge_tuples:
            if edge_tuple[0] > highest:
                highest = edge_tuple[0]

            if edge_tuple[1] > highest:
                highest = edge_tuple[1]

        return highest + 1 # Indices begin from 0, so 1 must be added
    
    def djikstra(self, source_id):
        """
        Function description: Performs Djikstra's algorithm on the graph based on the ID of the source Vertex.
        :Input:
            source_id: ID corresponding to the source Vertex
        :Output, return or postcondition: All Vertex objects now have the shortest route and the previous Vertex
        needed to take that route updated inside, based on cost and then time.
        :Time complexity: O(E log V), where V and E are the number of vertices and edges in the graph respectively.

        :Time complexity analysis: Creation of the MinHeap is O(V), and O(V) loops will be performed each
        serving at O(log V) time and comparing against up to O(V) other edges, and updating nodes with O(log V) time.
        This means a complexity of O(V) + O(V) * (O(log V) + O(V) * O(log V)) = O(V^2 log V) time, which is equivalent
        to O(E log V) in a dense graph.

        :Space complexity: O(V), where V is the number of edges in the graph
        :Space complexity analysis: The MinHeap takes up O(V) space, and all subsequent MinHeap operations only
        take up constant space as they are swaps and updates.
        """
        for vertex in self.vertices:
            vertex.reset()

        discovered = MinHeap(self.size)

        source = self.vertices[source_id]
        source.cost = 0
        source.time = 0
        discovered.put(source)

        # Cycle through cheapest vertex at the moment and perform search
        while not discovered.empty():
            curr = discovered.serve()
            curr.state = NodeState.VISITED

            # Check if edge to reach connecting vertices is cheaper, and update connecting vertices if yes
            for edge in curr.edges:
                end = edge.end

                if end.state == NodeState.UNKNOWN:
                    end.state = NodeState.DISCOVERED

                    new_cost = curr.cost + edge.cost
                    new_time = curr.time + edge.time
                    end.update_val(new_cost, new_time, curr)

                    discovered.put(end)

                elif end.state == NodeState.DISCOVERED:
                    new_cost = curr.cost + edge.cost
                    new_time = curr.time + edge.time

                    # Dummy vertex with new values for comparison
                    comp = Vertex(-1, new_cost, new_time)

                    if comp < end:
                        end.update_val(new_cost, new_time, curr)
                        discovered.update_rise(end)


class Vertex:
    INFINITY_PLACEHOLDER = -1

    def __init__(self, id, cost = INFINITY_PLACEHOLDER, time = INFINITY_PLACEHOLDER):
        """
        Function description: Produces an initialised Vertex
        :Input:
            id: ID of the vertex
            cost: Cost taken to get to the Vertex 
            time: Time taken to get to the Vertex
        :Output, return or postcondition: Vertex is produced and initialised
        :Time complexity: O(1)
        :Time complexity analysis: LinkedList creation and variable assignments are constant time
        :Space complexity: O(1)
        :Space complexity analysis: An empty LinkedList occupies constant space, and 
        number of variables and items stored in memory is constant
        """
        self.id = id
        self.edges = LinkedList()
        self.state = NodeState.UNKNOWN
        self.cost = cost
        self.time = time
        self.previous = None
    
    def reset(self):
        """
        Function description: Resets the values of the Vertex to their default
        :Output, return or postcondition: The values of the Vertex are reset
        :Time complexity: O(1)
        :Time complexity analysis: Updating variables and order of operations are constant time
        :Space complexity: O(1)
        :Space complexity analysis: Number of variables and items stored in memory is constant
        """
        self.state = NodeState.UNKNOWN
        self.cost = Vertex.INFINITY_PLACEHOLDER
        self.time = Vertex.INFINITY_PLACEHOLDER
        self.previous = None

    def update_val(self, cost, time, previous):
        """
        Function description: Updates the values of the Vertex
        :Input:
            cost: Newest cost it takes to get to the Vertex
            time: Newest time it takes to get to the Vertex
            previous: Previous node that needs to be taken to get to this Vertex
        :Output, return or postcondition: The values of the Vertex are updated
        :Time complexity: O(1)
        :Time complexity analysis: Updating variables and order of operations are constant time
        :Space complexity: O(1)
        :Space complexity analysis: Number of variables and items stored in memory is constant
        """
        self.cost = cost
        self.time = time
        self.previous = previous

    def backtrack(self, size = 10):
        """
        Function description: Returns the sequence of Vertex objects that leads to the current Vertex, inclusive
        :Input:
            size: Number of Vertex objects in graph
        :Output, return or postcondition: Sequence of Vertex objects that leads to the current Vertex, inclusive
        :Time complexity: O(n), where n is the size of the graph
        :Time complexity analysis: Initialising the array, traversing backwards through each Vertex, 
            initialising the result array, and transferring Vertex objects into result each take O(n) time.
        :Space complexity: O(n), where n is the size of the graph
        :Space complexity analysis: The array and result array occupy O(n) space, one for each possible Vertex.
        """
        array_counter = 0
        array = [None] * size
        current = self

        # Traverse backwards through Vertex objects to the beginning
        while current != None:
            array[array_counter] = current
            current = current.previous
            array_counter += 1

        # Reverse array and return result with properly sized array
        result = [None] * array_counter
        for i in range(array_counter):
            result[i] = array[array_counter - 1 - i]

        return result


    def __gt__(self, other):
        """
        Function description: Greater than comparison operator between two Vertex classes,
        cost takes priority over time
        :Input:
            other: Other Vertex to be compared against
        :Output, return or postcondition: True if self is greater than other
        :Time complexity: O(1)
        :Time complexity analysis: Comparisons and number of operations are constant time
        :Space complexity: O(1)
        :Space complexity analysis: Number of variables and items stored in memory is constant
        """
        # Infinity case handling for cost
        if (self.cost != Vertex.INFINITY_PLACEHOLDER and other.cost == Vertex.INFINITY_PLACEHOLDER):
            return False
        if (self.cost == Vertex.INFINITY_PLACEHOLDER and other.cost != Vertex.INFINITY_PLACEHOLDER):
            return True
        if (self.cost == Vertex.INFINITY_PLACEHOLDER and other.cost == Vertex.INFINITY_PLACEHOLDER):
            return False

        if (self.cost > other.cost):
            return True
        elif (self.cost < other.cost):
            return False
        else:
            # Infinity case handling for time
            if (self.time != Vertex.INFINITY_PLACEHOLDER and other.time == Vertex.INFINITY_PLACEHOLDER):
                return False
            if (self.time == Vertex.INFINITY_PLACEHOLDER and other.time != Vertex.INFINITY_PLACEHOLDER):
                return True
            if (self.time == Vertex.INFINITY_PLACEHOLDER and other.time == Vertex.INFINITY_PLACEHOLDER):
                return False

            if (self.time > other.time):
                return True
            else:
                return False
            
    def __eq__(self, other):
        """
        Function description: Equal comparison operator for Vertex classes
        :Input:
            other: Other Vertex to be compared against
        :Output, return or postcondition: True if self is equal to other
        :Time complexity: O(1)
        :Time complexity analysis: Comparisons and number of operations are constant time
        :Space complexity: O(1)
        :Space complexity analysis: Number of variables and items stored in memory is constant
        """
        if other == None:
            return False
        if (self.cost == other.cost) and (self.time == other.time):
            return True
        return False

class Edge:
    def __init__(self, start_vertex, end_vertex, cost = 1, time = 1):
        """
        Function description: Returns an initialised Edge
        :Input:
            start_vertex: Vertex at start of edge
            end_vertex: Vertex at end of edge
            cost: Cost taken to traverse edge
            time: Time taken to traverse edge
        :Output, return or postcondition: Edge is initialised and returned
        :Time complexity: O(1)
        :Time complexity analysis: Variable assignment is constant time
        :Space complexity: O(1)
        :Space complexity analysis: Number of variables and items stored in memory is constant
        """
        self.start = start_vertex
        self.end = end_vertex
        self.cost = cost
        self.time = time

class LinkedList:
    def __init__(self):
        """
        Function description: Creates a LinkedList data structure
        :Output, return or postcondition: Returns a LinkedList data structure
        :Time complexity: O(1)
        :Time complexity analysis: Variable assignment is constant time
        :Space complexity: O(1)
        :Space complexity analysis: Number of variables and items stored in memory is constant
        """
        self.size = 0
        self.head = None
        self.rear = None

    def append(self, value):
        """
        Function description: Stores a value in the LinkedList
        :Input:
            Arg1: Value to be stored in the LinkedList
        :Output, return or postcondition: Item is appended to the LinkedList
        :Time complexity: O(1)
        :Time complexity analysis: LinkedNode creation is constant time, and the LinkedNode can be directly attached
        to the end of the list because the rear of the list is stored
        :Space complexity: O(1)
        :Space complexity analysis: Creation of the LinkedNode and appending it to the LinkedList takes constant space
        """
        node = LinkedNode(value)

        if (self.size == 0):
            self.head = node
        else:
            self.rear.next = node

        self.rear = node
        self.size += 1

    def __iter__(self):
        """
        Function description: Returns an iterator to traverse through the LinkedList
        :Output, return or postcondition: An iterator to traverse through the LinkedList, from the start
        :Time complexity: O(1) for creation, O(n) for complete traversal, where n is the number of items in the list
        :Time complexity analysis: Value assignment is constant time, and traversing through each item will take n times
        :Space complexity: O(1)
        :Space complexity analysis: Number of variables and items stored in memory is constant
        """
        self.curr = self.head
        return self
    
    def __next__(self):
        """
        Function description: Function to iterate through the LinkedList with an iterator
        :Output, return or postcondition: Value at the current location on the iterator, 
        or a StopIteration error once list is fully traversed
        :Time complexity: O(1)
        :Time complexity analysis: Comparison and variable assignment is constant time
        :Space complexity: O(1)
        :Space complexity analysis: Number of variables and items stored in memory is constant
        """
        if (self.curr != None):
            value = self.curr.value
            self.curr = self.curr.next
            return value
        else:
            raise StopIteration

class LinkedNode:
    def __init__(self, value):
        """
        Function description: Creates a LinkedNode for the linked list
        :Input:
            Arg1: Value to be stored inside the LinkedNode
        :Output, return or postcondition: A LinkedNode will be created containing the value
        :Time complexity: O(1)
        :Time complexity analysis: Variable assignment is O(1) time
        :Space complexity: O(1)
        :Space complexity analysis: Number of variables and items stored in memory is constant
        """
        self.value = value
        self.next = None
    
class MinHeap:
    start_index = 1

    def get_index_id(self, item):
        """
        Function description: Returns the ID of an item, be it a Vertex or int passed into it. 
        For int the Id is just the value.
        :Input:
            item: Vertex or int to extract ID from
        :Output, return or postcondition: Numerical ID of item
        :Time complexity: O(1)
        :Time complexity analysis: Comparison and item ID can be accessed in constant time
        :Space complexity: O(1)
        :Space complexity analysis: Comparison and element access take up a constant amount of space
        """
        if type(item) == Vertex:
            return item.id
        return item

    def __init__(self, max = 20):
        """
        Function description: Initialises the MinHeap
        :Input:
            Max: Maximum size of array
        :Output, return or postcondition: MinHeap is produced with initialised values
        :Time complexity: O(n), where n is the value of max
        :Time complexity analysis: Initialising the array, indices, and setting the index values all take O(n)
        :Space complexity: O(n), where n is the value of max
        :Space complexity analysis: Both the array and index take O(n) space
        """
        self.max = max
        self.size = 0
        self.array = [None] * (max + 1)
        self.indices = [None] * max

        for i in range(max):
            self.indices[i] = -1

    def rise(self, index):
        """
        Function description: Rises an item up the heap based on the item's index in the array
        :Input:
            Arg1: Item's index in the array
        :Output, return or postcondition: Item is risen up to the correct position in the heap,
        and the corresponding index map of moved items are also updated
        :Time complexity: O(log n), where n is the number of items in the array
        :Time complexity analysis: The heap is split into binary branches, so navigating from a lower to upper
        branch means only going through log2(n) items
        :Space complexity: O(1)
        :Space complexity analysis: All variables are individual values and not a collection, so space required is constant
        """
        if (index > MinHeap.start_index):
            parent_index = index // 2
            parent = self.array[parent_index]
            curr = self.array[index]

            if curr < parent:
                # Perform swap
                self.array[parent_index] = curr
                self.array[index] = parent

                # Update index
                self.indices[self.get_index_id(curr)] = parent_index
                self.indices[self.get_index_id(parent)] = index

                self.rise(parent_index)

    def sink(self, index):
        """
        Function description: Sinks an item down the heap based on the item's index in the array
        :Input:
            Arg1: Item's index in the array
        :Output, return or postcondition: Item is risen up to the correct position in the heap, 
        and the corresponding index map of moved items are also updated
        :Time complexity: O(log n), where n is the number of items in the array
        :Time complexity analysis: The heap is split into binary branches, so navigating from an upper to lower
        branch means only going through log2(n) items
        :Space complexity: O(1)
        :Space complexity analysis: Items in heap are being swapped, and calculation variable numbers are set, 
        so space required is constant
        """
        children_index = index * 2

        if (children_index) <= self.max and self.array[children_index] != None: # TODO: Max could be odd
            # Obtain smaller child
            smaller_index = children_index
            smaller_child = self.array[smaller_index]

            if (children_index + 1) <= self.max and self.array[children_index + 1] != None:
                next_index = children_index + 1
                next_child = self.array[next_index]


                if (next_child < smaller_child):
                    smaller_index = next_index
                    smaller_child = next_child

            # Smaller child obtained, check if sink is necessary
            curr = self.array[index]
            if curr > smaller_child:

                # Perform swap
                self.array[smaller_index] = curr
                self.array[index] = smaller_child

                self.indices[self.get_index_id(smaller_child)] = index
                self.indices[self.get_index_id(curr)] = smaller_index

                self.sink(smaller_index)

    def put(self, item):
        """
        Function description: Adds an item into the heap
        :Input:
            Arg1: Item to be added to the heap
        :Output, return or postcondition: Item is added to the heap, and an index mapping is assigned to it
        :Time complexity: O(log n), where n is the number of items in the array
        :Time complexity analysis: The rise has a complexity of O(log n), 
        while updating the array and indices, and getting the index id is only constant time
        :Space complexity: O(1)
        :Space complexity analysis: Number of variables and items stored in memory is constant
        """
        if (self.size < self.max):
            self.size += 1
            self.array[self.size] = item
            self.indices[self.get_index_id(item)] = self.size
            self.rise(self.size)

    def serve(self):
        """
        Function description: Removes the item at the top of the heap and returns it
        :Output, return or postcondition: Item at the top of the heap is removed and returned,
        its index mapping is removed, and the heap is reorganised
        :Time complexity: O(log n), where n is the number of items in the array
        :Time complexity analysis: The sink has a complexity of O(log n), which overshadows the
        wapping, comparison, and getting index operations as they are all constant time
        :Space complexity: O(1)
        :Space complexity analysis: Amount of items added to heap, as well as the
        number of variables and items stored in memory is constant
        """
        top = None

        if (self.size >= MinHeap.start_index):
            # Swap both elements
            top = self.array[MinHeap.start_index]
            bottom = self.array[self.size]
            
            self.array[MinHeap.start_index] = bottom
            self.array[self.size] = None

            # Update index
            self.indices[self.get_index_id(bottom)] = MinHeap.start_index
            self.indices[self.get_index_id(top)] = None

            self.sink(MinHeap.start_index)

        self.size -= 1

        return top
    
    def empty(self):
        """
        Function description: Checks whether the heap is empty
        :Output, return or postcondition: Boolean on whether the heap is empty
        :Time complexity: O(1)
        :Time complexity analysis: Single comparison operation
        :Space complexity: O(1)
        :Space complexity analysis: Single comparison operation
        """
        return self.size < MinHeap.start_index
    
    def update_rise(self, item):
        """
        Function description: Performs a rise operation on an item in the heap to account for its value being updated.
        :Input:
            item: Reference to item to perform rise operation on
        :Output, return or postcondition: Heap is now properly ordered with item in the correct location, with the
        item index mapping updated as well
        :Time complexity: O(log n), where n is the number of items in the array
        :Time complexity analysis: The rise is O(log n), which overshadows getting the index ID which is constant time
        :Space complexity: O(1)
        :Space complexity analysis: Number of variables and items stored in memory is constant
        """
        index_index = self.get_index_id(item)
        self.rise(self.indices[index_index])

    def obtain_item(self, id):
        """
        Function description: Gets an item from the heap based on the item's ID
        :Input:
            id: ID of the item
        :Output, return or postcondition: Item from the heap is returned, but item is still in heap
        :Time complexity: O(1)
        :Time complexity analysis: Array access is constant time
        :Space complexity: O(1)
        :Space complexity analysis: Number of variables and items stored in memory is constant
        """
        index = self.indices[id]
        item = self.array[index]

        return item