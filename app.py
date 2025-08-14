import streamlit as st
import json
import base64
from datetime import datetime
import os
from typing import Dict, List, Any
import uuid

# Import custom modules
from narration_engine import NarrationEngine
from ibm_granite_client import IBMGraniteClient
from audio_utils import AudioUtils

# Page configuration
st.set_page_config(
    page_title="EchoVerse - Narration Experiments",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .narration-card {
        border: 1px solid #ddd;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        background-color: #f9f9f9;
    }
    .tone-badge {
        background-color: #e1f5fe;
        color: #0277bd;
        padding: 0.2rem 0.5rem;
        border-radius: 15px;
        font-size: 0.8rem;
        margin-right: 0.5rem;
    }
    .voice-badge {
        background-color: #f3e5f5;
        color: #7b1fa2;
        padding: 0.2rem 0.5rem;
        border-radius: 15px;
        font-size: 0.8rem;
    }
</style>
""", unsafe_allow_html=True)

class EchoVerseApp:
    def __init__(self):
        self.initialize_session_state()
        self.narration_engine = NarrationEngine()
        self.granite_client = IBMGraniteClient()
        self.audio_utils = AudioUtils()
    
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'past_narrations' not in st.session_state:
            st.session_state.past_narrations = []
        if 'current_text' not in st.session_state:
            st.session_state.current_text = ""
        if 'selected_narrations' not in st.session_state:
            st.session_state.selected_narrations = []
    
    def render_header(self):
        """Render the main header"""
        st.markdown('<h1 class="main-header">🎙️ EchoVerse</h1>', unsafe_allow_html=True)
        st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">Experiment with Multiple Narrations using AI</p>', unsafe_allow_html=True)
        st.divider()
    
    def render_input_section(self):
        """Render the text input section"""
        st.header("📝 Input Text")
        
        # Text input options
        input_method = st.radio("Choose input method:", ["Type Text", "Upload File"], horizontal=True)
        
        if input_method == "Type Text":
            text_input = st.text_area(
                "Enter your text for narration:",
                value=st.session_state.current_text,
                height=150,
                placeholder="Enter the text you want to convert to different narrations..."
            )
            if text_input != st.session_state.current_text:
                st.session_state.current_text = text_input
        
        else:  # Upload File
            uploaded_file = st.file_uploader("Upload a text file", type=['txt', 'md'])
            if uploaded_file is not None:
                text_content = str(uploaded_file.read(), "utf-8")
                st.session_state.current_text = text_content
                st.text_area("Uploaded text:", value=text_content, height=150, disabled=True)
    
    def render_narration_controls(self):
        """Render narration generation controls"""
        st.header("🎭 Narration Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Tone Selection")
            tones = ["Professional", "Casual", "Dramatic", "Cheerful", "Serious", "Mysterious", "Energetic", "Calm"]
            selected_tones = st.multiselect("Select tones:", tones, default=["Professional", "Casual"])
        
        with col2:
            st.subheader("Voice Selection")
            voices = ["Male Deep", "Female Warm", "Male Young", "Female Professional", "Neutral", "Child-like", "Elderly", "Robotic"]
            selected_voices = st.multiselect("Select voices:", voices, default=["Male Deep", "Female Warm"])
        
        # IBM Granite Model Parameters
        st.subheader("🤖 IBM Granite Model Parameters")
        col3, col4 = st.columns(2)
        
        with col3:
            creativity_level = st.slider("Creativity Level", 0.0, 1.0, 0.7, 0.1, 
                                       help="Controls how creative the narration style should be")
        
        with col4:
            emphasis_strength = st.slider("Emphasis Strength", 0.0, 1.0, 0.5, 0.1,
                                        help="Controls how much emphasis to put on key words")
        
        # Generate button
        if st.button("🎯 Generate Narrations", type="primary", use_container_width=True):
            if st.session_state.current_text.strip():
                self.generate_narrations(selected_tones, selected_voices, creativity_level, emphasis_strength)
            else:
                st.error("Please enter some text first!")
        
        return selected_tones, selected_voices, creativity_level, emphasis_strength
    
    def generate_narrations(self, tones: List[str], voices: List[str], creativity: float, emphasis: float):
        """Generate narrations with different combinations"""
        with st.spinner("Generating narrations..."):
            progress_bar = st.progress(0)
            total_combinations = len(tones) * len(voices)
            current_progress = 0
            
            for tone in tones:
                for voice in voices:
                    # Generate narration using IBM Granite model
                    narration_data = self.granite_client.generate_narration(
                        text=st.session_state.current_text,
                        tone=tone,
                        voice=voice,
                        creativity_level=creativity,
                        emphasis_strength=emphasis
                    )
                    
                    # Create narration record
                    narration_record = {
                        'id': str(uuid.uuid4()),
                        'text': st.session_state.current_text,
                        'tone': tone,
                        'voice': voice,
                        'creativity_level': creativity,
                        'emphasis_strength': emphasis,
                        'generated_audio': narration_data.get('audio_data'),
                        'generated_text': narration_data.get('enhanced_text'),
                        'timestamp': datetime.now().isoformat(),
                        'duration': narration_data.get('duration', 0)
                    }
                    
                    # Add to past narrations
                    st.session_state.past_narrations.append(narration_record)
                    
                    current_progress += 1
                    progress_bar.progress(current_progress / total_combinations)
            
            st.success(f"Generated {total_combinations} narrations successfully!")
            st.rerun()
    
    def render_past_narrations(self):
        """Render the past narrations section"""
        st.header("📚 Past Narrations")
        
        if not st.session_state.past_narrations:
            st.info("No narrations generated yet. Create some narrations to see them here!")
            return
        
        # Filter and sort options
        col1, col2, col3 = st.columns(3)
        
        with col1:
            sort_by = st.selectbox("Sort by:", ["Newest First", "Oldest First", "Tone", "Voice"])
        
        with col2:
            filter_tone = st.selectbox("Filter by Tone:", ["All"] + list(set([n['tone'] for n in st.session_state.past_narrations])))
        
        with col3:
            filter_voice = st.selectbox("Filter by Voice:", ["All"] + list(set([n['voice'] for n in st.session_state.past_narrations])))
        
        # Filter narrations
        filtered_narrations = self.filter_narrations(filter_tone, filter_voice)
        
        # Sort narrations
        sorted_narrations = self.sort_narrations(filtered_narrations, sort_by)
        
        # Display narrations
        for i, narration in enumerate(sorted_narrations):
            self.render_narration_card(narration, i)
    
    def filter_narrations(self, tone_filter: str, voice_filter: str) -> List[Dict]:
        """Filter narrations based on tone and voice"""
        filtered = st.session_state.past_narrations
        
        if tone_filter != "All":
            filtered = [n for n in filtered if n['tone'] == tone_filter]
        
        if voice_filter != "All":
            filtered = [n for n in filtered if n['voice'] == voice_filter]
        
        return filtered
    
    def sort_narrations(self, narrations: List[Dict], sort_by: str) -> List[Dict]:
        """Sort narrations based on selected criteria"""
        if sort_by == "Newest First":
            return sorted(narrations, key=lambda x: x['timestamp'], reverse=True)
        elif sort_by == "Oldest First":
            return sorted(narrations, key=lambda x: x['timestamp'])
        elif sort_by == "Tone":
            return sorted(narrations, key=lambda x: x['tone'])
        elif sort_by == "Voice":
            return sorted(narrations, key=lambda x: x['voice'])
        return narrations
    
    def render_narration_card(self, narration: Dict, index: int):
        """Render individual narration card"""
        with st.container():
            st.markdown('<div class="narration-card">', unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.markdown(f"**Generated:** {datetime.fromisoformat(narration['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}")
                st.markdown(f'<span class="tone-badge">{narration["tone"]}</span><span class="voice-badge">{narration["voice"]}</span>', unsafe_allow_html=True)
                
                # Show text preview
                text_preview = narration['text'][:100] + "..." if len(narration['text']) > 100 else narration['text']
                st.markdown(f"**Text:** {text_preview}")
                
                # Show parameters
                st.markdown(f"**Creativity:** {narration['creativity_level']:.1f} | **Emphasis:** {narration['emphasis_strength']:.1f}")
            
            with col2:
                # Play button
                if st.button("▶️ Play", key=f"play_{narration['id']}"):
                    self.play_narration(narration)
                
                # Select for comparison
                is_selected = narration['id'] in st.session_state.selected_narrations
                if st.checkbox("Compare", key=f"select_{narration['id']}", value=is_selected):
                    if narration['id'] not in st.session_state.selected_narrations:
                        st.session_state.selected_narrations.append(narration['id'])
                else:
                    if narration['id'] in st.session_state.selected_narrations:
                        st.session_state.selected_narrations.remove(narration['id'])
            
            with col3:
                # Download button
                if st.button("⬇️ Download", key=f"download_{narration['id']}"):
                    self.download_narration(narration)
                
                # Delete button
                if st.button("🗑️ Delete", key=f"delete_{narration['id']}"):
                    self.delete_narration(narration['id'])
            
            st.markdown('</div>', unsafe_allow_html=True)
            st.divider()
    
    def play_narration(self, narration: Dict):
        """Play the selected narration"""
        if narration.get('generated_audio'):
            st.audio(narration['generated_audio'], format='audio/wav')
        else:
            st.error("Audio data not available for this narration.")
    
    def download_narration(self, narration: Dict):
        """Download the selected narration"""
        if narration.get('generated_audio'):
            # Create download link
            b64_audio = base64.b64encode(narration['generated_audio']).decode()
            filename = f"narration_{narration['tone']}_{narration['voice']}_{narration['timestamp'][:10]}.wav"
            
            href = f'<a href="data:audio/wav;base64,{b64_audio}" download="{filename}">Download {filename}</a>'
            st.markdown(href, unsafe_allow_html=True)
        else:
            st.error("Audio data not available for download.")
    
    def delete_narration(self, narration_id: str):
        """Delete a narration from past narrations"""
        st.session_state.past_narrations = [n for n in st.session_state.past_narrations if n['id'] != narration_id]
        if narration_id in st.session_state.selected_narrations:
            st.session_state.selected_narrations.remove(narration_id)
        st.rerun()
    
    def render_comparison_section(self):
        """Render the comparison section for selected narrations"""
        if not st.session_state.selected_narrations:
            return
        
        st.header("🔍 Compare Selected Narrations")
        
        selected_narrations = [n for n in st.session_state.past_narrations if n['id'] in st.session_state.selected_narrations]
        
        if len(selected_narrations) < 2:
            st.info("Select at least 2 narrations to compare.")
            return
        
        # Create comparison table
        comparison_data = []
        for narration in selected_narrations:
            comparison_data.append({
                'Tone': narration['tone'],
                'Voice': narration['voice'],
                'Creativity': narration['creativity_level'],
                'Emphasis': narration['emphasis_strength'],
                'Duration': f"{narration.get('duration', 0):.1f}s",
                'Generated': datetime.fromisoformat(narration['timestamp']).strftime('%m/%d %H:%M')
            })
        
        st.dataframe(comparison_data, use_container_width=True)
        
        # Play all selected narrations
        if st.button("🎵 Play All Selected", use_container_width=True):
            for narration in selected_narrations:
                st.markdown(f"**{narration['tone']} - {narration['voice']}**")
                self.play_narration(narration)
        
        # Clear selection
        if st.button("🗑️ Clear Selection"):
            st.session_state.selected_narrations = []
            st.rerun()
    
    def render_sidebar(self):
        """Render the sidebar with additional options"""
        with st.sidebar:
            st.header("⚙️ Settings")
            
            # Session management
            st.subheader("Session Management")
            
            if st.button("💾 Export Session"):
                self.export_session()
            
            uploaded_session = st.file_uploader("📁 Import Session", type=['json'])
            if uploaded_session is not None:
                self.import_session(uploaded_session)
            
            if st.button("🗑️ Clear All Narrations"):
                if st.confirm("Are you sure you want to clear all narrations?"):
                    st.session_state.past_narrations = []
                    st.session_state.selected_narrations = []
                    st.rerun()
            
            # Statistics
            st.subheader("📊 Statistics")
            total_narrations = len(st.session_state.past_narrations)
            st.metric("Total Narrations", total_narrations)
            
            if total_narrations > 0:
                unique_tones = len(set([n['tone'] for n in st.session_state.past_narrations]))
                unique_voices = len(set([n['voice'] for n in st.session_state.past_narrations]))
                st.metric("Unique Tones", unique_tones)
                st.metric("Unique Voices", unique_voices)
    
    def export_session(self):
        """Export current session data"""
        session_data = {
            'past_narrations': st.session_state.past_narrations,
            'current_text': st.session_state.current_text,
            'export_timestamp': datetime.now().isoformat()
        }
        
        json_data = json.dumps(session_data, indent=2)
        b64_data = base64.b64encode(json_data.encode()).decode()
        
        filename = f"echoverse_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        href = f'<a href="data:application/json;base64,{b64_data}" download="{filename}">Download {filename}</a>'
        st.markdown(href, unsafe_allow_html=True)
    
    def import_session(self, uploaded_file):
        """Import session data from file"""
        try:
            session_data = json.loads(str(uploaded_file.read(), "utf-8"))
            st.session_state.past_narrations = session_data.get('past_narrations', [])
            st.session_state.current_text = session_data.get('current_text', '')
            st.success("Session imported successfully!")
            st.rerun()
        except Exception as e:
            st.error(f"Error importing session: {str(e)}")
    
    def run(self):
        """Main application runner"""
        self.render_header()
        self.render_sidebar()
        
        # Main content tabs
        tab1, tab2, tab3 = st.tabs(["🎯 Generate", "📚 Past Narrations", "🔍 Compare"])
        
        with tab1:
            self.render_input_section()
            st.divider()
            self.render_narration_controls()
        
        with tab2:
            self.render_past_narrations()
        
        with tab3:
            self.render_comparison_section()

# Run the application
if __name__ == "__main__":
    app = EchoVerseApp()
    app.run()
