def load_policy(path="../data/policy.txt"):
    with open(path, "r", encoding="utf-8") as f:
        full_text = f.read()
    return [full_text]
