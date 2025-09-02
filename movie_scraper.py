import requests
import random
import json
import google.generativeai as genai
import re
import os
from dotenv import load_dotenv

# Load e    prompt = f"""Rewrite this movie plot with a creative twist. Keep it short and family-friendly.vironment variables
load_dotenv()

# =========================
# CONFIG
# =========================
OMDB_API_KEY = os.getenv("OMDB_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configure Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    GEMINI_MODEL = "gemini-1.5-flash"  # Using Gemini 1.5 Flash for fast responses
else:
    print("Warning: GEMINI_API_KEY not found in environment variables")

MIN_RATING = 7.5  # Minimum IMDb rating for quality movies
MIN_VOTES = 10000  # Minimum number of votes for quality movies

# =========================
# FUNCTIONS
# =========================

def create_plot_summary_with_gemini(original_plot, movie_title):
    """
    Use Gemini to create a concise 2-sentence plot summary.
    """
    prompt = f"""Create a very brief 2-sentence summary of this movie plot. 
    Make it concise but informative, without revealing the movie title.
    
    Original plot: {original_plot}
    
    Summary:"""

    try:
        # Initialize Gemini model with safety settings
        safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_ONLY_HIGH"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_ONLY_HIGH"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_ONLY_HIGH"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_ONLY_HIGH"
            }
        ]

        model = genai.GenerativeModel(
            GEMINI_MODEL,
            safety_settings=safety_settings
        )

        # Configure generation parameters
        generation_config = genai.types.GenerationConfig(
            temperature=0.3,  # Lower temperature for more focused summary
            max_output_tokens=150,
            top_p=0.8
        )

        # Generate response
        response = model.generate_content(
            prompt,
            generation_config=generation_config
        )

        if response.candidates and response.candidates[0].finish_reason == 1:
            summary = response.text.strip()
            
            # Clean up formatting markers
            cleanup_patterns = ["Summary:", "SUMMARY:", "Plot summary:", "Brief summary:"]
            for pattern in cleanup_patterns:
                if pattern in summary:
                    summary = summary.split(pattern)[-1].strip()
            
            # Filter out movie title
            summary = smart_filter_movie_name(summary, movie_title)
            
            return summary
        else:
            # Fallback to simple summary
            sentences = original_plot.split('.')[:2]
            return '. '.join(sentences).strip() + '.'

    except Exception as e:
        print(f"⚠️ Gemini summary error: {e}")
        # Fallback to first two sentences
        sentences = original_plot.split('.')[:2]
        return '. '.join(sentences).strip() + '.'

def twist_plot_with_gemini(original_plot, movie_title, twist_type="random"):
    """
    Use Gemini to create a twisted version of the movie plot.
    """
    if twist_type == "random":
        twist_type = random.choice(["dramatic", "thriller", "mystery"])

    prompt = f"""Create a surprising and family-friendly {twist_type} twist for the following movie plot.
Original plot: {original_plot}
Twisted plot:"""

    try:
        # Initialize Gemini model with safety settings
        safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_ONLY_HIGH"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_ONLY_HIGH"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_ONLY_HIGH"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_ONLY_HIGH"
            }
        ]

        model = genai.GenerativeModel(
            GEMINI_MODEL,
            safety_settings=safety_settings
        )

        # Configure generation parameters
        generation_config = genai.types.GenerationConfig(
            temperature=0.8,
            max_output_tokens=500,
            top_p=0.9
        )

        # Generate response
        response = model.generate_content(
            prompt,
            generation_config=generation_config
        )

        if response.candidates and response.candidates[0].finish_reason == 1:
            twisted_plot = response.text.strip()
            print("[SUCCESS] Gemini generated plot twist successfully!")
        else:
            print(f"[GEMINI] No valid response from Gemini, using fallback. Finish reason: {response.candidates[0].finish_reason if response.candidates else 'N/A'}")
            twisted_plot = f"An unexpected twist reveals hidden connections that change the entire story's meaning."

        # Clean up formatting markers
        cleanup_patterns = ["Twisted plot:", "TWISTED PLOT:", "Plot:", "Story:", "Twisted version:"]
        for pattern in cleanup_patterns:
            if pattern in twisted_plot:
                twisted_plot = twisted_plot.split(pattern)[-1].strip()

        # Ensure we have meaningful content
        if len(twisted_plot.strip()) < 20:
            twisted_plot = f"In this dramatic twist, the protagonist faces an unexpected challenge that changes everything about their journey."

        # Smart filtering: Only remove movie title if it's not likely a character name
        twisted_plot = smart_filter_movie_name(twisted_plot, movie_title)

        return twisted_plot, twist_type

    except Exception as e:
        print(f"⚠️ Gemini error: {e}")
        # Fallback to a simple twist
        fallback_twists = [
            f"Plot twist: The main character discovers they are living in a simulation.",
            f"Surprise: The entire story was a dream, and the protagonist wakes up to a completely different reality.",
            f"Unexpected: The villain of the story is actually a long-lost sibling of the hero.",
            f"Reveal: The narrator of the story is an unreliable source, and the events were not as they seemed."
        ]
        return random.choice(fallback_twists), "fallback"

def smart_filter_movie_name(twisted_plot, movie_title):
    """
    Intelligently filter movie names, but keep them if they're likely character names.
    """
    # Filter out the movie title
    twisted_plot = re.sub(re.escape(movie_title), "[MOVIE_TITLE]", twisted_plot, flags=re.IGNORECASE)
    return twisted_plot

def get_random_movie(language, min_rating=MIN_RATING, used_movies=None):
    """
    Fetch a random movie dynamically using OMDb API search.
    Avoid movies in used_movies set.
    """
    if used_movies is None:
        used_movies = set()
    
    # Use language-specific search terms for better results
    search_terms = get_search_terms_for_language(language)
    
    all_movies = []
    attempts = 0
    max_attempts = 5  # Try multiple search terms
    
    # Shuffle search terms for variety
    shuffled_search_terms = search_terms.copy()
    random.shuffle(shuffled_search_terms)
    
    for search_term in shuffled_search_terms[:max_attempts]:
        try:
            # Search for movies with this term
            url = f"http://www.omdbapi.com/?apikey={OMDB_API_KEY}&s={search_term}&type=movie"
            response = requests.get(url, timeout=10)
            search_results = response.json()
            
            if "Search" in search_results and search_results["Search"]:
                # Shuffle the search results for variety
                movies_found = search_results["Search"]
                random.shuffle(movies_found)
                
                # Get details for each movie found
                for movie in movies_found[:10]:  # Limit to 10 movies per search
                    try:
                        details_url = f"http://www.omdbapi.com/?apikey={OMDB_API_KEY}&i={movie['imdbID']}"
                        details_response = requests.get(details_url, timeout=10)
                        details = details_response.json()
                        
                        if details.get("Response") == "True":
                            title = details.get("Title", "")
                            plot = details.get("Plot", "")
                            movie_language = details.get("Language", "").lower()
                            imdb_rating = details.get("imdbRating", "N/A")
                            imdb_votes = details.get("imdbVotes", "0").replace(",", "")
                            cast = details.get("Actors", "N/A")
                            director = details.get("Director", "N/A")
                            year = details.get("Year", "N/A")
                            
                            # Check if this movie is already used
                            title_already_used = False
                            if title:
                                for used_movie in used_movies:
                                    if (title.lower() == used_movie.lower() or 
                                        title.lower() in used_movie.lower() or 
                                        used_movie.lower() in title.lower()):
                                        title_already_used = True
                                        break
                            
                            if title_already_used:
                                continue
                            
                            # Check language match
                            language_match = (
                                language.lower() in movie_language or 
                                any(lang in movie_language for lang in get_language_variants(language))
                            )
                            
                            # Check rating and plot quality
                            rating_ok = True
                            if imdb_rating != "N/A":
                                try:
                                    rating_float = float(imdb_rating)
                                    votes_int = int(imdb_votes) if imdb_votes.isdigit() else 0
                                    rating_ok = rating_float >= min_rating and votes_int >= MIN_VOTES
                                except (ValueError, TypeError):
                                    rating_ok = False
                            
                            # Ensure we have a good plot
                            plot_ok = plot and len(plot) > 50 and plot != "N/A"
                            
                            if language_match and rating_ok and plot_ok:
                                all_movies.append({
                                    'title': title,
                                    'plot': plot,
                                    'rating': imdb_rating,
                                    'cast': cast,
                                    'director': director,
                                    'year': year
                                })
                                
                    except Exception as e:
                        continue
                        
        except Exception as e:
            continue
    
    if not all_movies:
        # Fallback with relaxed criteria
        return get_random_movie_fallback(language, used_movies)
    
    # Return a random movie from our collection
    return random.choice(all_movies)

def get_random_movie_fallback(language, used_movies=None):
    """
    Fallback function to get movies with relaxed rating criteria.
    """
    if used_movies is None:
        used_movies = set()
        
    # Use language-specific search terms for better results
    search_terms = get_search_terms_for_language(language)
    
    all_movies = []
    
    for search_term in search_terms:
        url = f"http://www.omdbapi.com/?apikey={OMDB_API_KEY}&s={search_term}&type=movie"
        try:
            res = requests.get(url, timeout=10).json()
            
            if "Search" in res and res["Search"]:
                # Get details for each movie found
                for movie in res["Search"][:5]:  # Limit to 5 movies per search to avoid too many API calls
                    details_url = f"http://www.omdbapi.com/?apikey={OMDB_API_KEY}&i={movie['imdbID']}"
                    details = requests.get(details_url, timeout=10).json()
                    
                    if details.get("Response") == "True":
                        movie_language = details.get("Language", "").lower()
                        title = details.get("Title", "")
                        plot = details.get("Plot", "")
                        cast = details.get("Actors", "N/A")
                        director = details.get("Director", "N/A")
                        year = details.get("Year", "N/A")
                        
                        # Check if this movie is already used
                        title_already_used = False
                        if title:
                            for used_movie in used_movies:
                                if (title.lower() == used_movie.lower() or 
                                    title.lower() in used_movie.lower() or 
                                    used_movie.lower() in title.lower()):
                                    title_already_used = True
                                    break
                        
                        if title_already_used:
                            continue
                        
                        # Check if language matches (no rating filter for fallback)
                        if (language.lower() in movie_language or 
                            any(lang in movie_language for lang in get_language_variants(language))):
                            if plot and len(plot) > 20:  # Ensure we have a meaningful plot
                                all_movies.append({
                                    'title': title,
                                    'plot': plot,
                                    'rating': 'N/A',
                                    'cast': cast,
                                    'director': director,
                                    'year': year
                                })
                                
        except Exception as e:
            continue
    
    if not all_movies:
        return None
    
    return random.choice(all_movies)

def get_search_terms_for_language(language):
    """
    Get search terms for different languages to find movies.
    """
    language_terms = {
        "english": [
            "action", "drama", "comedy", "thriller", "romance", "sci-fi", "horror", "adventure",
            "crime", "mystery", "fantasy", "animation", "superhero", "war", "western", "biopic"
        ],
        "hindi": [
            "bollywood", "hindi movie", "indian movie", "mumbai", "delhi", "love story", 
            "family drama", "action hindi", "comedy hindi", "romance hindi"
        ],
        "tamil": [
            "tamil movie", "kollywood", "tamil cinema", "chennai", "love tamil", 
            "action tamil", "drama tamil", "family tamil", "comedy tamil"
        ],
        "telugu": [
            "telugu movie", "tollywood", "telugu cinema", "hyderabad", "love telugu",
            "action telugu", "drama telugu", "family telugu", "comedy telugu"
        ],
        "spanish": [
            "spanish movie", "español", "película", "madrid", "barcelona", "amor", 
            "drama español", "comedia española"
        ],
        "french": [
            "french movie", "français", "film français", "paris", "amour", 
            "comédie française", "drame français"
        ],
        "german": [
            "german movie", "deutsch", "deutscher film", "berlin", "liebe",
            "deutsche komödie", "deutsches drama"
        ],
        "japanese": [
            "japanese movie", "anime", "japan", "tokyo", "samurai", "love japan",
            "drama japanese", "action japanese"
        ],
        "korean": [
            "korean movie", "k-drama", "korea", "seoul", "love korean", 
            "drama korean", "thriller korean", "action korean"
        ]
    }
    
    return language_terms.get(language.lower(), [language, f"{language} movie", f"{language} film"])

def get_language_variants(language):
    """
    Get language variants for better matching.
    """
    variants = {
        "english": ["english", "en"],
        "hindi": ["hindi", "hi", "hindustani"],
        "tamil": ["tamil", "ta"],
        "telugu": ["telugu", "te"],
        "spanish": ["spanish", "es", "español"],
        "french": ["french", "fr", "français"],
        "german": ["german", "de", "deutsch"],
        "japanese": ["japanese", "ja", "japan"],
        "korean": ["korean", "ko", "korea"]
    }
    
    return variants.get(language.lower(), [language])

def get_movie_plot_from_omdb(movie_name):
    """
    Fetch plot summary from OMDB API.
    """
    try:
        url = f"http://www.omdbapi.com/?apikey={OMDB_API_KEY}&t={movie_name}"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if data.get("Response") == "True":
            plot = data.get("Plot", "")
            if plot and plot != "N/A":
                return plot
            else:
                return f"No plot available for '{movie_name}'"
        else:
            return f"Movie '{movie_name}' not found"
            
    except Exception as e:
        return f"Error fetching plot: {e}"
