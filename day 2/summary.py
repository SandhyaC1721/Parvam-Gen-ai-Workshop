import re
import string
from collections import Counter

# Simple list of stop words
STOP_WORDS = set([
    'the', 'a', 'an', 'and', 'or', 'but', 'if', 'while', 'at', 'by', 'for', 'with', 'about', 'against', 'between', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 'can', 'will', 'just', 'don', 'should', 'now'
])

def get_keywords(text, top_n=10):
    # Remove punctuation and convert to lowercase
    text = text.translate(str.maketrans('', '', string.punctuation)).lower()
    words = text.split()
    # Filter out stop words
    filtered_words = [word for word in words if word not in STOP_WORDS]
    # Count frequencies
    word_counts = Counter(filtered_words)
    # Return top N most common words
    return [word for word, count in word_counts.most_common(top_n)]

def split_into_sentences(text):
    # Simple sentence splitter using regex
    sentences = re.split(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?)\s', text)
    return [s.strip() for s in sentences if s.strip()]

def score_sentence(sentence, keywords):
    # Convert sentence to lowercase and split into words
    words = sentence.lower().translate(str.maketrans('', '', string.punctuation)).split()
    # Count how many keywords appear in the sentence
    return sum(1 for word in words if word in keywords)

def summarize_text(text):
    # Get keywords from the entire text
    keywords = get_keywords(text)
    # Split text into sentences
    sentences = split_into_sentences(text)
    if not sentences:
        return ""
    # Score each sentence
    sentence_scores = [(sentence, score_sentence(sentence, keywords)) for sentence in sentences]
    # Find the sentence with the highest score
    best_sentence = max(sentence_scores, key=lambda x: x[1])
    return best_sentence[0]

# Example usage
if __name__ == "__main__":
    sample_text = """
    Natural language processing (NLP) is a subfield of linguistics, computer science, and artificial intelligence concerned with the interactions between computers and human language, in particular how to program computers to process and analyze large amounts of natural language data. Challenges in natural language processing frequently involve speech recognition, natural language understanding, and natural language generation. NLP is used in many applications such as machine translation, sentiment analysis, and text summarization.
    """

    summary = summarize_text(sample_text)
    print("Summary:", summary)