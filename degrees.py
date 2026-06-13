import csv
import sys

from util import Node, StackFrontier, QueueFrontier

# Maps names to a set of corresponding person_ids
names = {}

# Maps person_ids to a dictionary of: name, birth, movies (a set of movie_ids)
people = {}

# Maps movie_ids to a dictionary of: title, year, stars (a set of person_ids)
movies = {}


def load_data(directory):
    """
    Load data from CSV files into memory.
    """
    # Load people
    with open(f"{directory}/people.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            people[row["id"]] = {
                "name": row["name"],
                "birth": row["birth"],
                "movies": set()
            }
            if row["name"].lower() not in names:
                names[row["name"].lower()] = {row["id"]}
            else:
                names[row["name"].lower()].add(row["id"])

    # Load movies
    with open(f"{directory}/movies.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            movies[row["id"]] = {
                "title": row["title"],
                "year": row["year"],
                "stars": set()
            }

    # Load stars
    with open(f"{directory}/stars.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                people[row["person_id"]]["movies"].add(row["movie_id"])
                movies[row["movie_id"]]["stars"].add(row["person_id"])
            except KeyError:
                pass


def main():
    if len(sys.argv) > 2:
        sys.exit("Usage: python degrees.py [directory]")
    directory = sys.argv[1] if len(sys.argv) == 2 else "large"

    # Load data from files into memory
    print("Loading data...")
    load_data(directory)
    print("Data loaded.")

    source = person_id_for_name(input("Name: "))
    if source is None:
        sys.exit("Person not found.")
    target = person_id_for_name(input("Name: "))
    if target is None:
        sys.exit("Person not found.")

    path = shortest_path(source, target)

    if path is None:
        print("Not connected.")
    else:
        degrees = len(path)
        print(f"{degrees} degrees of separation.")
        path = [(None, source)] + path
        for i in range(degrees):
            person1 = people[path[i][1]]["name"]
            person2 = people[path[i + 1][1]]["name"]
            movie = movies[path[i + 1][0]]["title"]
            print(f"{i + 1}: {person1} and {person2} starred in {movie}")


def shortest_path(source, target):
    """
    Returns the shortest list of (movie_id, person_id) pairs
    that connect the source to the target.

    If no possible path, returns None.
    """
    # Edge case: if source and target are the same person
    if source == target:
        return []

    # Initialize the frontier with the starting node (source actor)
    # The starting node has no parent and no action leading to it
    start_node = Node(state=source, parent=None, action=None)
    frontier = QueueFrontier()
    frontier.add(start_node)

    # Initialize an empty set to keep track of already explored actors
    explored = set()

    # Loop until a path is found or the frontier is empty
    while not frontier.empty():
        # Remove the oldest node from the frontier (FIFO behavior for BFS)
        current_node = frontier.remove()

        # Mark the current person as explored
        explored.add(current_node.state)

        # Check all neighbors (movies and co-stars) for the current person
        for movie_id, person_id in neighbors_for_person(current_node.state):
            
            # Only process if this person hasn't been explored or isn't already in the frontier
            if not frontier.contains_state(person_id) and person_id not in explored:
                child_node = Node(state=person_id, parent=current_node, action=movie_id)

                # Goal test: Check if this child node is our target actor
                if child_node.state == target:
                    path = []
                    
                    # Backtrack through parent pointers to reconstruct the path
                    while child_node.parent is not None:
                        path.append((child_node.action, child_node.state))
                        child_node = child_node.parent
                    
                    # Reverse the path to get it in order from source to target
                    path.reverse()
                    return path

                # Add the child node to the frontier to explore its neighbors later
                frontier.add(child_node)

    # If the frontier is empty and no connection was found, return None
    return None