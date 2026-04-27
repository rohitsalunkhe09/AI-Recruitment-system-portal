from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def match_resume_to_job(resume, job_desc):
    tfidf = TfidfVectorizer(stop_words="english")

    vectors = tfidf.fit_transform([resume, job_desc])

    score = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]

    return round(score * 100, 2)