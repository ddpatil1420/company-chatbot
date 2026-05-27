def load_policy(path="../data/policy.txt"):
    with open(path, "r") as f:
        return [c.strip() for c in f.read().split("\n\n") if c.strip()]
