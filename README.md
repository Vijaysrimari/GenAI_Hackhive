# 🎙️ EchoVerse - AI-Powered Narration Experiments

EchoVerse is a Streamlit web application that allows users to experiment with multiple narrations of the same content using different tone and voice combinations. Each output is saved under "Past Narrations" within the session, enabling users to compare previous results, replay them, or download preferred versions—supporting creative iteration without the need to re-upload or re-enter text.

## ✨ Features

- **Multiple Narration Generation**: Create various narrations with different tone and voice combinations
- **IBM Granite Model Integration**: Leverages IBM's Granite model with two configurable parameters:
  - **Creativity Level** (0.0-1.0): Controls creative interpretation of text
  - **Emphasis Strength** (0.0-1.0): Controls vocal emphasis and intonation
- **Session-Based Storage**: All narrations are saved in "Past Narrations" during your session
- **Compare & Replay**: Select multiple narrations to compare side-by-side and replay them
- **Download Functionality**: Download your preferred narrations as audio files
- **Text Input Options**: Type text directly or upload text files
- **Session Management**: Export and import your narration sessions
- **Beautiful UI**: Modern, responsive interface with intuitive controls

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- IBM Cloud account (optional - app works in mock mode without credentials)

### Installation

1. **Clone or download the project**:
   ```bash
   cd EchoVerse
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   streamlit run app.py
   ```

4. **Open your browser** and navigate to `http://localhost:8501`

## 🔧 IBM Granite Model Setup

For full functionality with IBM Granite model, follow the detailed setup guide in [`IBM_GRANITE_SETUP.md`](IBM_GRANITE_SETUP.md).

### Quick Setup (Optional)

1. Create a `.env` file in the project directory:
   ```bash
   IBM_GRANITE_API_KEY=your_api_key_here
   IBM_GRANITE_PROJECT_ID=your_project_id_here
   ```

2. The app will automatically use these credentials when available.

**Note**: The app works perfectly in mock mode without IBM credentials for testing and development.

## 📖 How to Use

### 1. Input Your Text
- **Type Text**: Enter your text directly in the text area
- **Upload File**: Upload a `.txt` or `.md` file

### 2. Configure Narration Settings
- **Select Tones**: Choose from Professional, Casual, Dramatic, Cheerful, Serious, Mysterious, Energetic, Calm
- **Select Voices**: Choose from Male Deep, Female Warm, Male Young, Female Professional, Neutral, Child-like, Elderly, Robotic
- **Adjust IBM Granite Parameters**:
  - **Creativity Level**: How creatively the AI interprets your text (0.0 = conservative, 1.0 = highly creative)
  - **Emphasis Strength**: How much vocal emphasis to apply (0.0 = flat, 1.0 = dramatic)

### 3. Generate Narrations
- Click "🎯 Generate Narrations" to create all combinations
- Watch the progress bar as narrations are generated
- All results are automatically saved to "Past Narrations"

### 4. Manage Your Narrations
- **Play**: Listen to any narration with the play button
- **Compare**: Select multiple narrations to compare side-by-side
- **Download**: Save your favorite narrations as audio files
- **Filter & Sort**: Organize narrations by tone, voice, or date

### 5. Session Management
- **Export Session**: Save all your narrations to a file
- **Import Session**: Load previously saved narrations
- **Clear All**: Start fresh with a clean slate

## 🏗️ Project Structure

```
EchoVerse/
├── app.py                    # Main Streamlit application
├── ibm_granite_client.py     # IBM Granite model integration
├── narration_engine.py       # Narration processing engine
├── audio_utils.py           # Audio processing utilities
├── requirements.txt         # Python dependencies
├── IBM_GRANITE_SETUP.md     # Detailed IBM setup guide
└── README.md               # This file
```

## 🎛️ IBM Granite Parameters Explained

### Creativity Level (0.0 - 1.0)
- **0.0-0.3**: Conservative enhancement, stays close to original text
- **0.4-0.6**: Moderate creativity, balanced enhancement
- **0.7-1.0**: High creativity, significant interpretation and enhancement

### Emphasis Strength (0.0 - 1.0)
- **0.0-0.2**: Minimal emphasis, flat delivery
- **0.3-0.5**: Moderate emphasis, natural intonation
- **0.6-0.8**: Strong emphasis on key concepts
- **0.9-1.0**: Dramatic emphasis with significant vocal variation

## 🎨 Available Tones & Voices

### Tones
- **Professional**: Formal, business-appropriate delivery
- **Casual**: Relaxed, conversational style
- **Dramatic**: Theatrical, emotionally engaging
- **Cheerful**: Upbeat, positive energy
- **Serious**: Grave, authoritative tone
- **Mysterious**: Intriguing, suspenseful delivery
- **Energetic**: High-energy, enthusiastic
- **Calm**: Soothing, peaceful narration

### Voices
- **Male Deep**: Rich, resonant male voice
- **Female Warm**: Friendly, approachable female voice
- **Male Young**: Youthful, energetic male voice
- **Female Professional**: Authoritative female voice
- **Neutral**: Balanced, gender-neutral voice
- **Child-like**: Playful, innocent voice
- **Elderly**: Wise, experienced voice
- **Robotic**: Mechanical, synthesized voice

## 🔧 Development Mode

The application includes a comprehensive mock mode for development and testing:

- **Mock Audio Generation**: Creates realistic audio waveforms for testing
- **Enhanced Text Processing**: Simulates IBM Granite model responses
- **Full Feature Testing**: All features work without external dependencies

## 📊 Technical Features

- **Session State Management**: Persistent data during browser session
- **Audio Processing**: WAV file generation and manipulation
- **Base64 Encoding**: Efficient audio data handling
- **Responsive Design**: Works on desktop and mobile devices
- **Error Handling**: Graceful fallbacks and user-friendly error messages

## 🛠️ Customization

### Adding New Tones
Edit the `tones` list in `app.py`:
```python
tones = ["Professional", "Casual", "Your New Tone"]
```

### Adding New Voices
Edit the `voices` list in `app.py`:
```python
voices = ["Male Deep", "Female Warm", "Your New Voice"]
```

### Modifying Audio Settings
Adjust parameters in `audio_utils.py`:
```python
self.sample_rate = 44100  # Audio quality
self.channels = 1         # Mono/Stereo
```

## 🚀 Deployment

### Local Development
```bash
streamlit run app.py
```

### Streamlit Cloud
1. Push your code to GitHub
2. Connect your repository to [Streamlit Cloud](https://streamlit.io/cloud)
3. Add environment variables in Streamlit Cloud settings

### Docker (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is open source and available under the MIT License.

## 🆘 Support

- **IBM Granite Issues**: See [`IBM_GRANITE_SETUP.md`](IBM_GRANITE_SETUP.md)
- **General Issues**: Check the troubleshooting section in the setup guide
- **Feature Requests**: Open an issue with your suggestions

## 🎯 Use Cases

- **Content Creation**: Experiment with different narration styles for videos
- **Audiobook Production**: Test various voice and tone combinations
- **Educational Content**: Create engaging narrations for learning materials
- **Marketing**: Develop compelling voice-overs for advertisements
- **Accessibility**: Generate audio versions of text content
- **Creative Writing**: Bring stories to life with different character voices

## 🔮 Future Enhancements

- Real-time audio streaming
- Voice cloning capabilities
- Multi-language support
- Advanced audio effects
- Batch processing for large texts
- API integration for external services
- Custom voice training

---

**EchoVerse** - Where your words come alive through AI-powered narration! 🎙️✨
