"""
Mini Social Network - Friend Suggestion System
CSM228 Data Structures - Individual Project

Data structures used:
  - Graph (adjacency list) -> dict of sets: user -> set of friends
  - Queue (collections.deque) -> BFS traversal
  - Hash table (dict / set)   -> O(1) average lookup, add, remove
  - Heap / sorting            -> ranking suggestions and top users
"""

import random
import heapq
from collections import deque


class SocialNetwork:
    def __init__(self):
        # Adjacency list: user -> set of friends (undirected graph)
        self.graph = {}

    # ---------- basic operations ----------
    def add_user(self, name):
        if name in self.graph:
            return False
        self.graph[name] = set()
        return True

    def remove_user(self, name):
        if name not in self.graph:
            return False
        for friend in self.graph[name]:
            self.graph[friend].discard(name)
        del self.graph[name]
        return True

    def add_friend(self, a, b):
        if a not in self.graph or b not in self.graph or a == b:
            return False
        self.graph[a].add(b)
        self.graph[b].add(a)
        return True

    def remove_friend(self, a, b):
        if a not in self.graph or b not in self.graph:
            return False
        self.graph[a].discard(b)
        self.graph[b].discard(a)
        return True

    def friends_of(self, name):
        return sorted(self.graph.get(name, []))

    # ---------- graph algorithms ----------
    def mutual_friends(self, a, b):
        """Set intersection of the two friend sets."""
        if a not in self.graph or b not in self.graph:
            return None
        return sorted(self.graph[a] & self.graph[b])

    def suggest_friends(self, name, top_k=5):
        """
        'People you may know': BFS to depth 2 (friends of friends).
        Rank candidates by number of mutual friends using a max-heap.
        """
        if name not in self.graph:
            return None
        direct = self.graph[name]
        counts = {}
        for friend in direct:                       # level 1
            for fof in self.graph[friend]:          # level 2
                if fof != name and fof not in direct:
                    counts[fof] = counts.get(fof, 0) + 1
        # heapq.nlargest uses a heap internally
        best = heapq.nlargest(top_k, counts.items(), key=lambda x: (x[1], x[0]))
        return best  # list of (user, mutual_count)

    def shortest_path(self, start, goal):
        """BFS using a queue. Returns the path as a list, or None."""
        if start not in self.graph or goal not in self.graph:
            return None
        if start == goal:
            return [start]
        visited = {start}
        parent = {start: None}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            for neighbour in self.graph[current]:
                if neighbour not in visited:
                    visited.add(neighbour)
                    parent[neighbour] = current
                    if neighbour == goal:
                        path = []
                        node = goal
                        while node is not None:
                            path.append(node)
                            node = parent[node]
                        return path[::-1]
                    queue.append(neighbour)
        return None  # not connected

    def connected_components(self):
        """BFS to count separate groups in the network."""
        visited = set()
        components = 0
        for user in self.graph:
            if user not in visited:
                components += 1
                queue = deque([user])
                visited.add(user)
                while queue:
                    cur = queue.popleft()
                    for nb in self.graph[cur]:
                        if nb not in visited:
                            visited.add(nb)
                            queue.append(nb)
        return components

    def most_popular(self, k=5):
        return heapq.nlargest(k, self.graph.items(), key=lambda x: len(x[1]))

    def stats(self):
        v = len(self.graph)
        e = sum(len(f) for f in self.graph.values()) // 2
        avg = (2 * e / v) if v else 0
        return v, e, avg, self.connected_components()

    # ---------- data loading ----------
    def generate_sample(self, n=100, avg_friends=5):
        first = ["Aman", "Riya", "Karan", "Simran", "Rahul", "Neha",
                 "Arjun", "Pooja", "Vikas", "Anjali", "Harpreet", "Manav"]
        last = ["Sharma", "Singh", "Kaur", "Verma", "Gill", "Mehta",
                "Bansal", "Chopra", "Sethi", "Arora", "Dhillon", "Sidhu"]
        users = []
        attempts = 0
        while len(users) < n and attempts < n * 50:
            attempts += 1
            name = f"{random.choice(first)} {random.choice(last)}{random.randint(1, 99)}"
            if self.add_user(name):
                users.append(name)
        for u in users:
            for _ in range(avg_friends):
                self.add_friend(u, random.choice(users))
        return len(users)

    def load_from_file(self, filename):
        """
        One friendship per line. Accepts comma, space or tab separated
        (Name1,Name2 or 123 456). Skips blank lines, # comments and the
        first line if it looks like a header (e.g. 'source,target').
        Only the first two columns are used.
        """
        count = 0
        with open(filename, encoding="utf-8-sig") as f:
            for i, line in enumerate(f):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "," in line:
                    parts = [p.strip() for p in line.split(",")]
                else:
                    parts = line.replace("\t", " ").split()
                if len(parts) < 2:
                    continue
                a, b = parts[0], parts[1]
                if i == 0 and a.lower() in ("source", "from", "user", "user1", "id1", "src", "node1"):
                    continue  # header row
                self.add_user(a)
                self.add_user(b)
                if self.add_friend(a, b):
                    count += 1
        return count

    def save_to_file(self, filename):
        seen = set()
        with open(filename, "w") as f:
            for a, friends in self.graph.items():
                for b in friends:
                    if (b, a) not in seen:
                        f.write(f"{a},{b}\n")
                        seen.add((a, b))


# ---------- command line menu ----------
def ask_user(net, prompt):
    name = input(prompt).strip()
    if name not in net.graph:
        print(f"  '{name}' not found.")
        return None
    return name


def load_demo(net):
    """Small hand-made network, ideal for the start of a demo."""
    for a, b in [("Aman", "Riya"), ("Aman", "Karan"), ("Riya", "Simran"),
                 ("Karan", "Simran"), ("Simran", "Rahul"), ("Rahul", "Neha"),
                 ("Karan", "Arjun"), ("Arjun", "Pooja"), ("Neha", "Pooja")]:
        net.add_user(a)
        net.add_user(b)
        net.add_friend(a, b)


def menu():
    net = SocialNetwork()
    while True:
        print("\n===== MINI SOCIAL NETWORK =====")
        print(" 1. Add user               2. Remove user")
        print(" 3. Add friendship         4. Remove friendship")
        print(" 5. Show friends           6. Mutual friends")
        print(" 7. People you may know    8. Degrees of separation")
        print(" 9. Network statistics    10. Most popular users")
        print("11. Load small demo       12. Generate random network")
        print("13. Load from file        14. Save to file")
        print("15. List all users         0. Exit")
        choice = input("Choose: ").strip()

        if choice == "1":
            name = input("Name: ").strip()
            print("  Added." if name and net.add_user(name) else "  Invalid or already exists.")
        elif choice == "2":
            name = ask_user(net, "Name to remove: ")
            if name:
                net.remove_user(name)
                print("  Removed.")
        elif choice == "3":
            a = input("First user: ").strip()
            b = input("Second user: ").strip()
            print("  Now friends." if net.add_friend(a, b) else "  Failed (check names).")
        elif choice == "4":
            a = input("First user: ").strip()
            b = input("Second user: ").strip()
            print("  Removed." if net.remove_friend(a, b) else "  Failed (check names).")
        elif choice == "5":
            name = ask_user(net, "User: ")
            if name:
                f = net.friends_of(name)
                print(f"  {name} has {len(f)} friends: {', '.join(f) if f else 'none'}")
        elif choice == "6":
            a = input("First user: ").strip()
            b = input("Second user: ").strip()
            m = net.mutual_friends(a, b)
            if m is None:
                print("  User not found.")
            else:
                print(f"  {len(m)} mutual: {', '.join(m) if m else 'none'}")
        elif choice == "7":
            name = ask_user(net, "User: ")
            if name:
                s = net.suggest_friends(name)
                if not s:
                    print("  No suggestions available.")
                for user, c in s:
                    print(f"  {user}  ({c} mutual friend{'s' if c > 1 else ''})")
        elif choice == "8":
            a = input("From: ").strip()
            b = input("To: ").strip()
            path = net.shortest_path(a, b)
            if path is None:
                print("  No connection found (or user missing).")
            else:
                print(f"  Degrees of separation: {len(path) - 1}")
                print("  Path: " + " -> ".join(path))
        elif choice == "9":
            v, e, avg, comp = net.stats()
            print(f"  Users: {v} | Friendships: {e} | Avg friends: {avg:.1f} | Groups: {comp}")
        elif choice == "10":
            for user, f in net.most_popular():
                print(f"  {user}: {len(f)} friends")
        elif choice == "11":
            load_demo(net)
            print("  Demo network loaded (Aman, Riya, Karan, Simran, Rahul, Neha, Arjun, Pooja).")
        elif choice == "12":
            try:
                n = int(input("How many users? (e.g. 1000): "))
            except ValueError:
                print("  Enter a number.")
                continue
            print(f"  Generated {net.generate_sample(n)} users.")
        elif choice == "13":
            fname = input("Filename: ").strip()
            try:
                print(f"  Loaded {net.load_from_file(fname)} friendships.")
            except FileNotFoundError:
                print("  File not found.")
        elif choice == "14":
            net.save_to_file(input("Filename: ").strip() or "friends.txt")
            print("  Saved.")
        elif choice == "15":
            print("  " + ", ".join(sorted(net.graph)) if net.graph else "  Empty network.")
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("  Invalid choice.")


if __name__ == "__main__":
    menu()
