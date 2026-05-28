def load_jd(path="../data/jd.txt"):
    with open(path, "r", encoding="utf-8") as f:
        full_text = f.read()
    return [full_text]
