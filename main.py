

import argparse 
import csv
import os
from datetime import datetime
from movie_scraper import get_random_movie, twist_plot_with_gemini, create_plot_summary_with_gemini

# CSV file to track used movies
USED_MOVIES_CSV = "used_movies.csv"

def load_used_movies():
    """Load previously used movies from CSV file."""
    used_movies = set()
    if os.path.exists(USED_MOVIES_CSV):
        try:
            with open(USED_MOVIES_CSV, 'r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    title = row['title']
                    used_movies.add(title)
                    # Also add simplified version for better matching
                    # e.g., "Baahubali: The Beginning" -> "Baahubali"
                    if ':' in title:
                        simplified_title = title.split(':')[0].strip()
                        used_movies.add(simplified_title)
            print(f"[CSV] Loaded {len(used_movies)} previously used movies from {USED_MOVIES_CSV}")
        except Exception as e:
            print(f"[CSV] Warning: Could not load used movies file: {e}")
    else:
        print(f"[CSV] Creating new used movies tracking file: {USED_MOVIES_CSV}")
        # Create the CSV file with headers
        create_used_movies_csv()
    
    return used_movies

def create_used_movies_csv():
    """Create a new CSV file with headers."""
    try:
        with open(USED_MOVIES_CSV, 'w', newline='', encoding='utf-8') as file:
            fieldnames = ['title', 'language', 'date_used', 'twist_type', 'rating', 'year']
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
        print(f"[CSV] Created new tracking file: {USED_MOVIES_CSV}")
    except Exception as e:
        print(f"[CSV] Error creating CSV file: {e}")

def save_used_movie(title, language, twist_type, rating, year):
    """Save a used movie to the CSV file."""
    try:
        # Check if file exists, if not create it
        if not os.path.exists(USED_MOVIES_CSV):
            create_used_movies_csv()
        
        with open(USED_MOVIES_CSV, 'a', newline='', encoding='utf-8') as file:
            fieldnames = ['title', 'language', 'date_used', 'twist_type', 'rating', 'year']
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            
            writer.writerow({
                'title': title,
                'language': language,
                'date_used': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'twist_type': twist_type,
                'rating': rating,
                'year': year
            })
        print(f"[CSV] Saved '{title}' to used movies tracking file")
    except Exception as e:
        print(f"[CSV] Error saving movie to CSV: {e}")

def clear_used_movies():
    """Clear the used movies CSV file."""
    try:
        if os.path.exists(USED_MOVIES_CSV):
            os.remove(USED_MOVIES_CSV)
            print(f"[CSV] Cleared used movies history")
            create_used_movies_csv()
        else:
            print(f"[CSV] No used movies file to clear")
    except Exception as e:
        print(f"[CSV] Error clearing used movies: {e}")

def show_used_movies_stats():
    """Show statistics about used movies."""
    if not os.path.exists(USED_MOVIES_CSV):
        print("[CSV] No used movies data available")
        return
    
    try:
        with open(USED_MOVIES_CSV, 'r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            movies = list(reader)
            
        if not movies:
            print("[CSV] No movies have been used yet")
            return
        
        print(f"\n[CSV] USED MOVIES STATISTICS:")
        print("=" * 40)
        print(f"Total movies used: {len(movies)}")
        
        # Group by language
        languages = {}
        for movie in movies:
            lang = movie['language']
            if lang not in languages:
                languages[lang] = 0
            languages[lang] += 1
        
        print("\nMovies by language:")
        for lang, count in languages.items():
            print(f"  {lang}: {count} movies")
        
        # Show recent movies
        print("\nLast 5 movies used:")
        recent_movies = movies[-5:] if len(movies) >= 5 else movies
        for movie in reversed(recent_movies):
            print(f"  {movie['date_used']}: {movie['title']} ({movie['language']})")
        
        print("=" * 40)
    except Exception as e:
        print(f"[CSV] Error reading used movies stats: {e}")

def select_language():
    """
    Interactive language selection for the user.
    """
    print("\n🎬 GUESS THE MOVIE - TWISTED EDITION 🎬")
    print("=" * 50)
    print("Welcome! I'll give you a twisted movie plot and you try to guess the original movie!")
    print()
    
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
    
    print("📽️ Select a language for movies:")
    print("=" * 30)
    for key, lang in languages.items():
        print(f"{key}. {lang.title()}")
    print("=" * 30)
    
    while True:
        choice = input("\n🎯 Enter your choice (1-9): ").strip()
        if choice in languages:
            selected_language = languages[choice]
            print(f"\n✅ Great! You selected: {selected_language.title()} movies")
            return selected_language
        else:
            print("❌ Invalid choice! Please enter a number from 1-9")

def interactive_movie_game(language, min_rating=7.5):
    """
    Interactive movie guessing game that waits for user responses.
    """
    # Load used movies from CSV
    used_movies = load_used_movies()
    
    print(f"\n🔍 Searching for a {language.title()} movie...")
    print(f"📊 Excluding {len(used_movies)} previously used movies...")
    result = get_random_movie(language, min_rating, used_movies)
    
    if not result:
        print("❌ No movie found for that language.")
        print("💡 Try a different language or clear the used movies history")
        return False
    
    title = result['title']
    original_plot = result['plot']
    cast = result['cast']
    director = result['director']
    year = result['year']
    rating = result['rating']
    
    print(f"\n🎭 Creating a twisted plot...")
    twisted_plot, actual_twist_type = twist_plot_with_gemini(original_plot, title, "dramatic")
    
    print(f"\n🎬 HERE'S YOUR TWISTED PLOT:")
    print("=" * 40)
    print(twisted_plot)
    print("=" * 40)
    
    print(f"\n🎯 Can you guess the original movie?")
    print("💡 Commands:")
    print("   - Type your guess")
    print("   - Type 'hint' for cast details") 
    print("   - Type 'summary' for a 2-sentence plot summary")
    print("   - Type 'give up' to see the answer")
    
    hint_used = False
    summary_used = False
    
    while True:
        user_input = input("\n👤 Your response: ").strip()
        
        if not user_input:
            print("⚠️ Please enter something!")
            continue
            
        user_input_lower = user_input.lower()
        
        # Check if user wants to give up
        if user_input_lower in ['give up', 'giveup', 'quit', 'exit']:
            print("\n😔 No worries! Here's the answer:")
            break
            
        # Check if user wants a hint
        elif user_input_lower == 'hint':
            if hint_used:
                print("🔄 You already used the hint! Here it is again:")
            else:
                hint_used = True
                print("\n💡 HINT - CAST DETAILS:")
            
            print("=" * 25)
            print(f"🎭 Main actors: {cast}")
            if director != "N/A":
                print(f"🎬 Director: {director}")
            if year != "N/A":
                print(f"📅 Year: {year}")
            if rating != "N/A":
                print(f"⭐ IMDb Rating: {rating}/10")
            print("=" * 25)
            continue
            
        # Check if user wants plot summary
        elif user_input_lower == 'summary':
            if summary_used:
                print("🔄 You already used the summary! Here it is again:")
            else:
                summary_used = True
                print("\n📝 PLOT SUMMARY:")
            
            print("=" * 25)
            # Create a brief 2-sentence summary using Gemini
            try:
                summary = create_plot_summary_with_gemini(original_plot, title)
                print(f"📖 {summary}")
            except:
                # Fallback to simple summary if Gemini fails
                summary_sentences = original_plot.split('.')[:2]
                summary = '. '.join(summary_sentences).strip()
                if summary and not summary.endswith('.'):
                    summary += '.'
                print(f"📖 {summary}")
            print("=" * 25)
            continue
            
        # Check if the guess is correct
        elif (user_input_lower == title.lower() or 
              title.lower() in user_input_lower or 
              any(word in title.lower().split() for word in user_input_lower.split() if len(word) > 3)):
            print(f"\n🎉 CONGRATULATIONS! YOU GOT IT RIGHT! 🎉")
            print(f"✅ The movie was: {title}")
            break
            
        # Wrong guess
        else:
            print(f"❌ Sorry, that's not correct!")
            print(f"🔄 Try again, or type 'hint', 'summary', or 'give up'")
            continue
    
    # Save the used movie to CSV
    save_used_movie(title, language, actual_twist_type, rating, year)
    
    # Show the complete answer
    print(f"\n🎬 COMPLETE MOVIE DETAILS:")
    print("=" * 40)
    print(f"🎭 Movie: {title}")
    print(f"📅 Year: {year}")
    print(f"⭐ Rating: {rating}/10")
    print(f"🎬 Director: {director}")
    print(f"🎭 Cast: {cast}")
    print(f"\n📜 Original Plot:")
    print(f"{original_plot}")
    print("=" * 40)
    
    return True

def play_guess_the_movie(language=None, twist_type="dramatic", play_again=False, min_rating=7.5):
    """
    Main game function - now fully interactive.
    """
    # If no language provided, let user select
    if not language:
        language = select_language()
    
    # Start the interactive game
    game_completed = interactive_movie_game(language, min_rating)
    
    if game_completed:
        # Ask if user wants to play again
        while True:
            play_again_input = input("\n🎮 Want to play again? (y/n): ").strip().lower()
            if play_again_input in ['y', 'yes']:
                print("\n" + "="*50)
                language = select_language()  # Let them choose language again
                interactive_movie_game(language, min_rating)
            elif play_again_input in ['n', 'no']:
                print("\n🎬 Thanks for playing! Hope you enjoyed the twisted plots! �")
                break
            else:
                print("⚠️ Please enter 'y' for yes or 'n' for no")

def get_movie_genre_hint(plot):
    """
    Generate a simple genre hint based on plot keywords.
    """
    plot_lower = plot.lower()
    
    if any(word in plot_lower for word in ['action', 'fight', 'battle', 'war', 'hero']):
        return "action movie"
    elif any(word in plot_lower for word in ['love', 'romance', 'relationship', 'couple']):
        return "romance movie"
    elif any(word in plot_lower for word in ['comedy', 'funny', 'humor', 'joke']):
        return "comedy movie"
    elif any(word in plot_lower for word in ['horror', 'scary', 'fear', 'monster', 'ghost']):
        return "horror movie"
    elif any(word in plot_lower for word in ['sci-fi', 'space', 'alien', 'future', 'robot']):
        return "sci-fi movie"
    elif any(word in plot_lower for word in ['drama', 'emotional', 'serious', 'tragic']):
        return "drama movie"
    else:
        return "movie"

def main():
    parser = argparse.ArgumentParser(description="Interactive guess the movie game with CSV tracking.")
    parser.add_argument("--language", type=str, default=None, help="The language of the movie (optional - will prompt if not provided).")
    parser.add_argument("--twist-type", type=str, default="dramatic", help="The type of twist to apply to the plot.")
    parser.add_argument("--min-rating", type=float, default=7.5, help="Minimum IMDb rating for movie selection (default: 7.5).")
    parser.add_argument("--clear-history", action="store_true", help="Clear the used movies history from CSV file.")
    parser.add_argument("--show-stats", action="store_true", help="Show statistics about used movies.")
    args = parser.parse_args()

    # Handle CSV management commands
    if args.clear_history:
        clear_used_movies()
        return
    
    if args.show_stats:
        show_used_movies_stats()
        return

    try:
        # Test Gemini API keys
        print("🔧 Testing API connections...")
        from dotenv import load_dotenv
        load_dotenv()
        
        if not os.getenv("GEMINI_API_KEY"):
            raise Exception("GEMINI_API_KEY not found in .env file")
        if not os.getenv("OMDB_API_KEY"):
            raise Exception("OMDB_API_KEY not found in .env file")
            
        print("✅ API keys loaded successfully!")
        
        # Start the interactive game
        play_guess_the_movie(args.language, args.twist_type, False, args.min_rating)
        
    except Exception as e:
        print(f"❌ API error: {e}")
        print("💡 Make sure your API keys are configured:")
        print("   1. Copy your OMDb API key to .env file")
        print("   2. Get Gemini API key from https://makersuite.google.com/app/apikey")
        print("   3. Add GEMINI_API_KEY to .env file")
        
        # Even without API keys, let user select language and try fallback mode
        if not args.language:
            language = select_language()
        else:
            language = args.language
        
        # Fallback to simple mode
        print("\n🔄 Falling back to simple mode...")
        print("🎬 Random Movie Finder")
        print("=" * 30)
        
        print(f"📊 Using Top 250 quality movies (min rating: {args.min_rating}/10)")
        
        # Load used movies for fallback too
        used_movies = load_used_movies()
        result = get_random_movie(language, args.min_rating, used_movies)
        
        if result:
            title = result['title'] if isinstance(result, dict) else result[0]
            plot = result['plot'] if isinstance(result, dict) else result[1]
            print(f"\n🎬 Random Movie: {title}")
            print(f"\n📜 Plot:\n{plot}")
        else:
            print("❌ No movie found for that language.")
            print("💡 Try: english, hindi, tamil, telugu, spanish, french, german, japanese, korean")

if __name__ == "__main__":
    main()
