class ConversationState:
    def __init__(self):
        self.questions = []
        self.answers = []
        self.idx = 0

    def initialize(self, questions):
        """Resets the state completely with a new list of questions."""
        self.questions = questions
        self.answers = []
        self.idx = 0

    def get_current_question(self):
        """Returns the question the user is currently looking at/answering."""
        if 0 <= self.idx < len(self.questions):
            return self.questions[self.idx]
        return None

    def save_answer(self, ans):
        """Saves the answer for the current question."""
        self.answers.append({
            "question": self.get_current_question(),
            "answer": ans
        })
        self.idx += 1

    def next_question(self):
        """Fetches the next question in line without altering pointers prematurely."""
        if self.idx < len(self.questions):
            return self.questions[self.idx]
        return None

    def inject_next_question(self, question_text: str):
        """
        Dynamically inserts a follow-up question (like Joining Date)
        right after the current question index.
        """
        insert_position = self.idx
        self.questions.insert(insert_position, question_text)
