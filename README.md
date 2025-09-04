# Poddy - Podcast Study Buddy 🎧📚

Transform any podcast transcript into a comprehensive study guide using Google's Gemini AI. Perfect for medical students, science enthusiasts, and lifelong learners who want to extract maximum value from educational podcasts.

## Features

- **AI-Powered Analysis**: Uses Google Gemini to analyze podcast transcripts
- **YouTube Integration**: Automatically extract transcripts from YouTube videos
- **Structured Study Guides**: Generates organized study materials with:
  - Top 5 Key Takeaways
  - Glossary of Technical Terms
  - Main Concepts Explained
  - Questions for Further Thought
  - Actionable Insights
- **Beautiful UI**: Modern, responsive interface built with Bootstrap
- **Easy to Use**: Simply paste a YouTube URL or transcript and get instant results

## Perfect For

- Medical students studying from "The Drive" by Peter Attia
- Science enthusiasts following "Huberman Lab"
- Health professionals staying updated
- Students and researchers
- Anyone who wants to maximize learning from podcasts

## Quick Start

### 1. Get Your Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the key for later use

### 2. Local Development

```bash
# Clone or download the project
cd poddy

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp env.example .env

# Edit .env file and add your Gemini API key
# GEMINI_API_KEY=your_actual_api_key_here

# Run the application
python app.py
```

3. Open your browser and go to `http://localhost:5000`

### 3. EC2 Deployment

1. **Launch an EC2 instance** (Ubuntu 20.04 or later recommended)
2. **Configure Security Group** to allow HTTP (port 80) and SSH (port 22)
3. **Connect to your instance** via SSH
4. **Upload your project files** to the instance
5. **Run the deployment script**:

```bash
# Make the script executable
chmod +x deploy.sh

# Run the deployment
./deploy.sh
```

6. **Update configuration**:
   - Edit `/var/www/poddy/.env` with your actual Gemini API key
   - Update nginx configuration with your domain/IP
   - Restart services: `sudo systemctl restart poddy nginx`

## Usage

### Option 1: YouTube URL
1. **Find a YouTube video** with educational content (podcasts, lectures, etc.)
2. **Copy the YouTube URL**
3. **Paste it into Poddy**
4. **Click "Generate Study Guide"**
5. **Review your personalized study materials**

### Option 2: Manual Transcript
1. **Find a podcast transcript** (many educational podcasts provide these)
2. **Copy the entire transcript text**
3. **Paste it into Poddy**
4. **Click "Generate Study Guide"**
5. **Review your personalized study materials**

## Example Podcasts

- **The Drive** by Peter Attia (health, longevity, medicine)
- **Huberman Lab** by Andrew Huberman (neuroscience, health)
- **Found My Fitness** by Rhonda Patrick (health, nutrition)
- **The Tim Ferriss Show** (productivity, health, business)

## Technical Details

- **Backend**: Flask (Python)
- **AI**: Google Gemini Pro
- **Frontend**: Bootstrap 5, HTML5, CSS3
- **Deployment**: Gunicorn + Nginx on EC2
- **Environment**: Python 3.8+

## Environment Variables

```bash
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_secret_key_here
FLASK_ENV=development  # or production
PORT=5000
```

## API Endpoints

- `GET /` - Main application interface
- `POST /generate` - Generate study guide from transcript
- `GET /health` - Health check endpoint

## Contributing

Feel free to submit issues and enhancement requests!

## License

MIT License - feel free to use this project for learning and personal use.

---

**Happy Learning! 🎓✨**
