import os
import re
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify, flash
from dotenv import load_dotenv
from youtube_transcript_api import YouTubeTranscriptApi
import markdown
import logging

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-here')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Gemini API
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    logger.error("GEMINI_API_KEY not found in environment variables")
    raise ValueError("GEMINI_API_KEY environment variable is required")

genai.configure(api_key=GEMINI_API_KEY)

def format_study_guide(text):
    """
    Format the study guide text for better readability
    """
    # Clean up the text first
    text = text.strip()
    
    # Ensure proper line breaks
    text = re.sub(r'\n\s*\n', '\n\n', text)
    
    # Convert to HTML using Markdown
    md = markdown.Markdown(extensions=['extra', 'codehilite', 'toc'])
    html_content = md.convert(text)
    
    return html_content

def extract_youtube_id(url):
    """
    Extract YouTube video ID from various YouTube URL formats
    """
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([^&\n?#]+)',
        r'youtube\.com\/watch\?.*v=([^&\n?#]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def get_youtube_transcript(video_id):
    """
    Extract transcript from YouTube video
    """
    try:
        # Use the correct API method for version 1.2.2
        api = YouTubeTranscriptApi()
        transcript_list = api.list(video_id)
        
        # Try to get English transcript first
        try:
            transcript = transcript_list.find_generated_transcript(['en'])
            transcript_data = transcript.fetch()
            full_transcript = ' '.join([segment.text for segment in transcript_data])
            return full_transcript, None
        except:
            # If English fails, try to get any available transcript
            transcript = transcript_list.find_manually_created_transcript(['en'])
            transcript_data = transcript.fetch()
            full_transcript = ' '.join([segment.text for segment in transcript_data])
            return full_transcript, None
            
    except Exception as e:
        logger.error(f"Error extracting YouTube transcript: {str(e)}")
        return None, f"Could not extract transcript: {str(e)}"

def generate_study_guide(transcript):
    """
    Generate a comprehensive study guide from podcast transcript using Gemini
    """
    prompt = """
Act as an expert science communicator and medical student tasked with creating a study guide from a podcast transcript. Your goal is to distill complex health and science information into a clear, concise, and easy-to-digest format.

IMPORTANT: Format your response using proper Markdown syntax with clear headings, bullet points, and emphasis. Use **bold** for important terms and *italics* for emphasis.

Based on the podcast transcript provided below, please generate the following sections, formatted clearly with Markdown headings:

## 🔑 Top 5 Key Takeaways
A bulleted list of the five most important, actionable, or surprising conclusions from the episode. Use bullet points (-) for each takeaway.

## 📚 Glossary of Key Terms
Identify all technical or complex terms mentioned (e.g., 'autophagy,' 'mTOR,' 'glycolysis') and provide a simple, one-sentence explanation for each. Format as:
- **Term**: Definition
- **Another Term**: Definition

## 🧠 Main Concepts Explained
A few short paragraphs summarizing the core scientific or medical concepts discussed in the episode. Explain them as you would to a curious beginner. Use **bold** for key concepts.

## 🤔 Questions for Further Thought
Generate 3 open-ended questions that the podcast raises, encouraging deeper reflection on the topics. Number them (1., 2., 3.).

## 💡 Actionable Insights
List 2-3 practical takeaways or recommendations that listeners can implement in their daily lives. Use bullet points (-) for each insight.

---

Podcast Transcript:
{transcript}
""".format(transcript=transcript)

    # Try different model names in case of API changes
    model_names = ['gemini-1.5-flash', 'gemini-1.5-pro', 'gemini-pro']
    
    for model_name in model_names:
        try:
            logger.info(f"Trying model: {model_name}")
            current_model = genai.GenerativeModel(model_name)
            response = current_model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.warning(f"Model {model_name} failed: {str(e)}")
            if model_name == model_names[-1]:  # Last model failed
                logger.error(f"All models failed. Last error: {str(e)}")
                raise Exception(f"Failed to generate study guide with any available model: {str(e)}")
            continue

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    try:
        youtube_url = request.form.get('youtube_url', '').strip()
        transcript = request.form.get('transcript', '').strip()
        
        # Check if YouTube URL is provided
        if youtube_url:
            # Extract video ID from YouTube URL
            video_id = extract_youtube_id(youtube_url)
            if not video_id:
                flash('Invalid YouTube URL. Please check the URL format.', 'error')
                return render_template('index.html')
            
            # Get transcript from YouTube
            transcript, error = get_youtube_transcript(video_id)
            if error:
                flash(f'Error extracting YouTube transcript: {error}', 'error')
                return render_template('index.html')
            
            if not transcript:
                flash('No transcript available for this YouTube video.', 'error')
                return render_template('index.html')
        
        # If no YouTube URL, use provided transcript
        elif not transcript:
            flash('Please provide either a YouTube URL or paste a transcript.', 'error')
            return render_template('index.html')
        
        if len(transcript) < 100:
            flash('Transcript seems too short. Please provide a more substantial transcript or YouTube video.', 'error')
            return render_template('index.html')
        
        # Generate study guide
        study_guide_raw = generate_study_guide(transcript)
        
        # Format the study guide for better display
        study_guide_formatted = format_study_guide(study_guide_raw)
        
        return render_template('result.html', 
                             study_guide=study_guide_formatted, 
                             transcript_length=len(transcript),
                             youtube_url=youtube_url if youtube_url else None)
    
    except Exception as e:
        logger.error(f"Error in generate route: {str(e)}")
        flash(f'Error generating study guide: {str(e)}', 'error')
        return render_template('index.html')

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'Poddy'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
