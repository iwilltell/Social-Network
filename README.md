---

````markdown
# 🌐 Mini Social Network: Friend Suggestion System

**Course:** CSM228 Data Structures - Individual Project  
**Language:** Python 3  
**Interface:** Tkinter (GUI)

## 📖 Overview

This project is a fully functional, graph-based social network application built from scratch. It does not rely on external graph libraries (like NetworkX); instead, it implements core Data Structures and Algorithms to manage a network of 3,000 simulated users and over 19,000 friendships.

The application features a dark-mode, interactive graphical interface that visualizes connections, calculates degrees of separation, and provides algorithmic friend suggestions.

## ✨ Key Features

- **Interactive Ego-Network Visualization:** View a user's direct friends (green) and algorithmic friend suggestions (orange), complete with dashed lines illustrating mutual connections.
- **Friend Suggestions ("People You May Know"):** Ranks non-friends based on the number of mutual connections using BFS and a Max-Heap.
- **Degrees of Separation:** Finds the absolute shortest path between any two users in the network using Breadth-First Search (BFS).
- **Network Analytics:** Instantly calculates network stats, including the most popular users (degree centrality) and the number of isolated groups (connected components).

## 🧠 Data Structures & Algorithms Used

| Feature                | Data Structure / Algorithm                           | Time Complexity          |
| :--------------------- | :--------------------------------------------------- | :----------------------- |
| **Graph Storage**      | Adjacency List (`dict` of `set`)                     | O(1) lookup, add, remove |
| **Mutual Friends**     | Set Intersection (`&`)                               | O(min(len(A), len(B)))   |
| **Shortest Path**      | Breadth-First Search (BFS) using `collections.deque` | O(V + E)                 |
| **Friend Suggestions** | Level-2 BFS + Max-Heap (`heapq.nlargest`)            | O(V log K)               |
| **Top Popular Users**  | Max-Heap (`heapq.nlargest`)                          | O(V log K)               |

_Why Sets?_ Sets are used for the adjacency list because they guarantee O(1) average time complexity for checking friendships and allow instantaneous mutual friend calculation via native set intersection.

## 📁 File Structure

```text
DSA/
├── friends_dataset.csv    # The generated network data (3,000 users, 19k+ edges)
├── generate_dataset.py    # Script to generate a realistic random graph dataset
├── social_network.py      # Core DSA logic (Graph class, BFS, Heaps)
├── social_network_gui.py  # Tkinter frontend & canvas visualization
└── README.md              # Project documentation
```
````

## 🚀 How to Run

**1. Prerequisites**
This project uses only Python's standard library. No `pip install` is required.
_Python 3.8 or higher is recommended._

**2. Generate the Dataset (Optional)**
If you want to regenerate the CSV file, run:

```bash
python generate_dataset.py
```

**3. Launch the Application**
Run the GUI file:

```bash
python social_network_gui.py
```

_(Note: The application will automatically load `friends_dataset.csv` on startup. If you want to start fresh, you can use the "Clear" button and generate a new network directly inside the app)._

## 🎮 How to Use the App

- **Click** any green or orange node on the canvas to instantly center the graph on that user.
- **User A & User B:** Use the search dropdowns on the left to select two users.
- **Mutual Friends:** Highlights the common connections between User A and User B.
- **Degrees of Separation:** Triggers the BFS algorithm and draws the shortest path between the two users across the screen.
- **Suggestions Tab:** Double-click a suggested user in the right panel to instantly befriend them.

## 👨‍💻 Author

**[Your Name Here]**  
_Computer Science / Engineering Student_

```

```
