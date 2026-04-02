"""
NLP Preprocessing Module
Handles text cleaning, tokenization, lemmatization
using NLTK and SpaCy
"""

import re
import string
import nltk
import spacy
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# ─── Download required NLTK data ──────────────────────────────────────────────
def download_nltk_resources():
    """Download required NLTK resources if not already downloaded."""
    resources = ['punkt', 'stopwords', 'wordnet', 'punkt_tab']
    for resource in resources:
        try:
            nltk.download(resource, quiet=True)
        except Exception as e:
            print(f"Warning: Could not download {resource}: {e}")

download_nltk_resources()

# ─── Initialize NLP tools ─────────────────────────────────────────────────────
lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))

# Load SpaCy model
try:
    nlp = spacy.load('en_core_web_sm')
    SPACY_AVAILABLE = True
except OSError:
    SPACY_AVAILABLE = False
    print("SpaCy model not found. Using NLTK fallback.")


# ─── NLTK-based preprocessing ─────────────────────────────────────────────────
def clean_text_nltk(text: str) -> str:
    """
    Clean and preprocess text using NLTK.
    
    Steps:
    1. Lowercase
    2. Remove punctuation & special characters
    3. Tokenize
    4. Remove stopwords
    5. Lemmatize
    
    Args:
        text (str): Raw input text
    
    Returns:
        str: Cleaned, preprocessed text
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Step 1: Lowercase
    text = text.lower()
    
    # Step 2: Remove URLs
    text = re.sub(r'http\S+|www\S+', '', text)
    
    # Step 3: Remove special characters but keep spaces
    text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
    
    # Step 4: Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Step 5: Tokenize
    tokens = word_tokenize(text)
    
    # Step 6: Remove stopwords and short tokens
    tokens = [
        token for token in tokens
        if token not in stop_words and len(token) > 2
    ]
    
    # Step 7: Lemmatize
    tokens = [lemmatizer.lemmatize(token) for token in tokens]
    
    return ' '.join(tokens)


# ─── SpaCy-based preprocessing ────────────────────────────────────────────────
def clean_text_spacy(text: str) -> str:
    """
    Clean and preprocess text using SpaCy.
    
    More accurate lemmatization and entity recognition.
    Falls back to NLTK if SpaCy unavailable.
    
    Args:
        text (str): Raw input text
    
    Returns:
        str: Cleaned, preprocessed text
    """
    if not SPACY_AVAILABLE:
        return clean_text_nltk(text)
    
    if not text or not isinstance(text, str):
        return ""
    
    # Lowercase and clean
    text = text.lower()
    text = re.sub(r'http\S+|www\S+', '', text)
    text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
    
    # SpaCy processing
    doc = nlp(text)
    
    tokens = [
        token.lemma_
        for token in doc
        if not token.is_stop       # Remove stopwords
        and not token.is_punct     # Remove punctuation
        and not token.is_space     # Remove spaces
        and len(token.text) > 2   # Remove very short tokens
        and token.is_alpha         # Keep only alphabetic tokens
    ]
    
    return ' '.join(tokens)


# ─── Main preprocessing function ─────────────────────────────────────────────
def preprocess(text: str, method: str = 'spacy') -> str:
    """
    Main preprocessing function. Chooses between SpaCy and NLTK.
    
    Args:
        text (str): Input text
        method (str): 'spacy' or 'nltk'
    
    Returns:
        str: Preprocessed text
    """
    if method == 'spacy' and SPACY_AVAILABLE:
        return clean_text_spacy(text)
    return clean_text_nltk(text)


def extract_keywords(text: str) -> list:
    """
    Extract important keywords from text.
    
    Args:
        text (str): Input text
    
    Returns:
        list: List of keyword strings
    """
    if SPACY_AVAILABLE:
        doc = nlp(text.lower())
        keywords = [
            token.lemma_ for token in doc
            if not token.is_stop and token.is_alpha and len(token.text) > 2
        ]
    else:
        tokens = word_tokenize(text.lower())
        keywords = [
            lemmatizer.lemmatize(t) for t in tokens
            if t not in stop_words and len(t) > 2 and t.isalpha()
        ]
    return keywords


# ─── Test the module ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    test_sentences = [
        "How do I reset my password?",
        "What payment methods are accepted?",
        "I want to track my shipping order",
        "Can I get a refund for my purchase?",
    ]
    
    print("=" * 60)
    print("NLP PREPROCESSING TEST")
    print("=" * 60)
    
    for sentence in test_sentences:
        processed = preprocess(sentence)
        keywords = extract_keywords(sentence)
        print(f"\nOriginal : {sentence}")
        print(f"Processed: {processed}")
        print(f"Keywords : {keywords}")
