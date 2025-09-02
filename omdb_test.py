import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API key
OMDB_API_KEY = os.getenv("OMDB_API_KEY")

def get_language_search_terms(language):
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

def search_movies_by_language_and_rating(language, min_rating=7.5, min_votes=10000):
    """
    Search for movies by language and rating using OMDb API.
    """
    if not OMDB_API_KEY:
        print("❌ Error: OMDB_API_KEY not found in environment variables")
        return []
    
    search_terms = get_language_search_terms(language)
    all_movies = []
    seen_movies = set()  # To avoid duplicates
    
    print(f"🔍 Searching for {language.title()} movies with rating {min_rating}+ and {min_votes}+ votes...")
    print(f"📝 Using search terms: {', '.join(search_terms[:5])}{'...' if len(search_terms) > 5 else ''}")
    print()
    
    for i, search_term in enumerate(search_terms, 1):
        print(f"[{i}/{len(search_terms)}] Searching: '{search_term}'...")
        
        try:
            # Search for movies with this term
            url = f"http://www.omdbapi.com/?apikey={OMDB_API_KEY}&s={search_term}&type=movie"
            response = requests.get(url, timeout=10)
            search_results = response.json()
            
            if "Search" in search_results and search_results["Search"]:
                print(f"    Found {len(search_results['Search'])} results")
                
                # Get details for each movie found
                for movie in search_results["Search"][:20]:  # Limit to 20 movies per search
                    try:
                        details_url = f"http://www.omdbapi.com/?apikey={OMDB_API_KEY}&i={movie['imdbID']}"
                        details_response = requests.get(details_url, timeout=10)
                        details = details_response.json()
                        
                        if details.get("Response") == "True":
                            title = details.get("Title", "")
                            movie_language = details.get("Language", "").lower()
                            imdb_rating = details.get("imdbRating", "N/A")
                            imdb_votes = details.get("imdbVotes", "0").replace(",", "")
                            year = details.get("Year", "N/A")
                            
                            # Skip if we've already seen this movie
                            if title.lower() in seen_movies:
                                continue
                            
                            # Check language match
                            language_match = (
                                language.lower() in movie_language or 
                                any(lang in movie_language for lang in get_language_variants(language)) or
                                # More flexible language matching
                                (language.lower() == "hindi" and ("hindi" in movie_language or "india" in movie_language)) or
                                (language.lower() == "tamil" and ("tamil" in movie_language or "india" in movie_language)) or
                                (language.lower() == "telugu" and ("telugu" in movie_language or "india" in movie_language)) or
                                (language.lower() == "english" and ("english" in movie_language or "usa" in movie_language or "uk" in movie_language))
                            )
                            
                            # Debug: show movie details for debugging
                            if language.lower() in ["telugu", "tamil", "hindi"] and title:
                                print(f"    📽️  {title} ({year}) - Lang: {movie_language} - Rating: {imdb_rating} - Votes: {imdb_votes}")
                            
                            # Check rating and votes
                            rating_ok = False
                            if imdb_rating != "N/A":
                                try:
                                    rating_float = float(imdb_rating)
                                    votes_int = int(imdb_votes) if imdb_votes.isdigit() else 0
                                    rating_ok = rating_float >= min_rating and votes_int >= min_votes
                                    if language.lower() in ["telugu", "tamil", "hindi"] and title:
                                        status = "✅ MATCH" if (language_match and rating_ok) else "❌ SKIP"
                                        print(f"         {status} - Lang Match: {language_match}, Rating OK: {rating_ok}")
                                except (ValueError, TypeError):
                                    pass
                            
                            if language_match and rating_ok:
                                all_movies.append({
                                    'title': title,
                                    'year': year,
                                    'rating': imdb_rating,
                                    'votes': imdb_votes
                                })
                                seen_movies.add(title.lower())
                                
                    except Exception as e:
                        continue
            else:
                print(f"    No results found")
                        
        except Exception as e:
            print(f"    Error searching: {e}")
            continue
        
        print()
    
    return all_movies

def main():
    print("🎬 OMDb Movie Search by Language and Rating")
    print("=" * 50)
    
    # Available languages
    languages = {
        "1": "english",
        "2": "hindi", 
        "3": "tamil",
        "4": "telugu",
        "5": "spanish",
        "6": "french",
        "7": "german",
        "8": "japanese",
        "9": "korean"
    }
    
    print("📽️ Available languages:")
    print("=" * 25)
    for key, lang in languages.items():
        print(f"{key}. {lang.title()}")
    print("=" * 25)
    
    # Get language choice
    while True:
        choice = input("\n🎯 Enter your choice (1-9): ").strip()
        if choice in languages:
            selected_language = languages[choice]
            break
        else:
            print("❌ Invalid choice! Please enter a number from 1-9")
    
    # Get rating preference
    try:
        min_rating = float(input(f"\n⭐ Enter minimum IMDb rating (default 7.5): ").strip() or "7.5")
    except ValueError:
        min_rating = 7.5
    
    # Get votes preference  
    try:
        min_votes = int(input(f"🗳️  Enter minimum number of votes (default 10000): ").strip() or "10000")
    except ValueError:
        min_votes = 10000
    
    print(f"\n🔍 Searching for {selected_language.title()} movies...")
    print(f"📊 Criteria: Rating ≥ {min_rating}, Votes ≥ {min_votes}")
    print("=" * 50)
    
    # Search for movies
    movies = search_movies_by_language_and_rating(selected_language, min_rating, min_votes)
    
    # Display results
    if movies:
        print(f"\n✅ Found {len(movies)} {selected_language.title()} movies:")
        print("=" * 60)
        
        # Sort by rating (descending)
        movies.sort(key=lambda x: float(x['rating']) if x['rating'] != 'N/A' else 0, reverse=True)
        
        for i, movie in enumerate(movies, 1):
            votes_formatted = f"{int(movie['votes']):,}" if movie['votes'].isdigit() else movie['votes']
            print(f"{i:2d}. {movie['title']} ({movie['year']}) - ⭐{movie['rating']} ({votes_formatted} votes)")
    else:
        print(f"\n❌ No {selected_language.title()} movies found with rating ≥ {min_rating} and votes ≥ {min_votes}")
        print("💡 Try lowering the rating or vote requirements")

if __name__ == "__main__":
    main()
