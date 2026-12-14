USER_PROFILE = {
    "name": "Selim Sarıkaya",
    "degree": "B.Sc. in Computer Engineering (3rd Year, MEF University)",
    "citizenship": "Hungarian & Turkish Citizen (EU Passport)",

    # Target internship roles
    "target_roles": [
        "Machine Learning Intern", "AI Engineer Intern", "Audio AI Intern",
        "NLP Intern", "Python Developer Intern", "Data Science Intern"
    ],

    # Core technical competencies extracted from CV
    "skills": [
        "python", "pytorch", "sql", "linux", "bash",
        "librosa", "whisper", "speech recognition", "dsp", "stft", "mel-spectrogram", "ffmpeg",
        "deep learning", "machine learning", "cnn", "nlp", "nlg",
        "large language models", "llm", "knowledge graphs", "neo4j", "sparql", "wikidata",
        "scikit-learn", "numpy", "pandas", "docker", "git"
    ],

    # Languages rejected unless Python is explicitly present
    "unpreferred_languages": ["c#", ".net", "golang", "ruby", "rust", "c++", "c", "java", "php"],

    # Title keywords indicating relevant B.Sc. internship or engineering roles
    "mandatory_title_keywords": [
        "intern", "internship", "praktikum", "trainee", "student",
        "machine learning", "ml", "ai", "data", "software", "python", "backend", "research"
    ],

    # Strict blacklist keywords (unambiguous disqualifiers rejected before LLM scoring)
    "blacklist_keywords": [
        # Irrelevant / non-engineering roles
        "customer success", "office assistant", "freelance writer", "sales", "marketing",
        "trainer", "annotation", "data entry", "support", "customer service", "abteilungsleiter", "assistenz",
        # Mandatory non-English language requirements
        "dutch speaker", "german speaker", "fluent german", "fluent dutch", "french",
        # Local part-time student contracts, thesis-only roles, and senior positions
        "werkstudent", "working student", "studentische hilfskraft",
        "graduation project", "afstudeerstage", "abschlussarbeit", "senior", "lead", "principal"
    ],

    "summer_boost_keywords": ["summer", "summer 2027", "late may", "june", "july", "august", "september"],
    "allowed_locations": ["remote", "europe", "germany", "netherlands", "eu", "worldwide"]
}

# Standard browser headers for HTTP requests
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate"
}
