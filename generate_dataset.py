"""Generates a realistic random friendship dataset (edge list CSV).
Users are split into communities (like colleges/cities) so most friendships
are inside a community and a few cross over - this makes friend
suggestions and degrees of separation interesting."""
import random

random.seed(42)  # same dataset every run; remove for a new one
N_USERS = 3000
N_COMMUNITIES = 30
IN_COMMUNITY_FRIENDS = 6    # avg friends inside own community
CROSS_FRIENDS = 1           # avg friends outside own community

first = ["Aman","Riya","Karan","Simran","Rahul","Neha","Arjun","Pooja","Vikas","Anjali",
         "Harpreet","Manav","Gurpreet","Isha","Tanvi","Rohan","Priya","Kunal","Sneha","Dev",
         "Jaspreet","Ananya","Nikhil","Divya","Sahil","Meera","Aditya","Kritika","Yash","Mansi"]
last = ["Sharma","Singh","Kaur","Verma","Gill","Mehta","Bansal","Chopra","Sethi","Arora",
        "Dhillon","Sidhu","Gupta","Kapoor","Malhotra","Bhatia","Joshi","Khanna","Saini","Walia"]

names = set()
while len(names) < N_USERS:
    names.add(f"{random.choice(first)} {random.choice(last)}{random.randint(1, 99)}")
users = list(names)
random.shuffle(users)

groups = [users[i::N_COMMUNITIES] for i in range(N_COMMUNITIES)]
edges = set()
def add(a, b):
    if a != b and (b, a) not in edges:
        edges.add((a, b))

for g in groups:
    for u in g:
        for _ in range(IN_COMMUNITY_FRIENDS):
            add(u, random.choice(g))
for u in users:
    for _ in range(CROSS_FRIENDS):
        add(u, random.choice(users))

with open("friends_dataset.csv", "w", encoding="utf-8") as f:
    f.write("source,target\n")
    for a, b in sorted(edges):
        f.write(f"{a},{b}\n")
print(f"Wrote {len(users)} users and {len(edges)} friendships")
