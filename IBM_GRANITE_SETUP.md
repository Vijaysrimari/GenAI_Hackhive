# IBM Granite Model Integration Guide

This guide explains how to integrate IBM Granite model with the EchoVerse narration experiment application.

## Overview

The EchoVerse application uses IBM's Granite model to enhance text for narration with two key parameters:
- **Creativity Level** (0.0-1.0): Controls how creatively the model interprets and enhances the text
- **Emphasis Strength** (0.0-1.0): Controls emphasis on key words and vocal variation

## Prerequisites

1. **IBM Cloud Account**: You need an active IBM Cloud account
2. **Watson Machine Learning Service**: Access to IBM Watson Machine Learning
3. **API Credentials**: IBM Cloud API key and project ID

## Step-by-Step Setup

### 1. Create IBM Cloud Account
- Go to [IBM Cloud](https://cloud.ibm.com/)
- Sign up for a free account or log in to existing account

### 2. Set Up Watson Machine Learning Service
1. Navigate to the IBM Cloud catalog
2. Search for "Watson Machine Learning"
3. Create a new Watson Machine Learning service instance
4. Choose the appropriate plan (Lite plan available for free)

### 3. Get Your API Credentials
1. Go to your Watson Machine Learning service instance
2. Click on "Service credentials" in the left sidebar
3. Create new credentials if none exist
4. Note down your **API Key**

### 4. Create a Project
1. Go to [IBM Watson Studio](https://dataplatform.cloud.ibm.com/)
2. Create a new project
3. Note down your **Project ID** (found in project settings)

### 5. Configure Environment Variables

Create a `.env` file in your EchoVerse project directory:

```bash
# IBM Granite API Configuration
IBM_GRANITE_API_KEY=your_api_key_here
IBM_GRANITE_PROJECT_ID=your_project_id_here
IBM_GRANITE_BASE_URL=https://us-south.ml.cloud.ibm.com
```

### 6. Install Required Dependencies

```bash
pip install -r requirements.txt
```

### 7. Test the Connection

Run this Python script to test your connection:

```python
from ibm_granite_client import IBMGraniteClient

# Initialize client
client = IBMGraniteClient()

# Test connection
result = client.test_connection()
print(f"Status: {result['status']}")
print(f"Message: {result['message']}")
```

## Configuration Options

### Model Parameters

The IBM Granite client supports these configuration options:

```python
client = IBMGraniteClient(
    api_key="your_api_key",  # Optional if set in environment
    base_url="https://us-south.ml.cloud.ibm.com"  # Optional, defaults to US South
)
```

### Two Key Parameters Explained

#### 1. Creativity Level (0.0 - 1.0)
- **0.0-0.3**: Conservative enhancement, minimal changes to original text
- **0.4-0.6**: Moderate creativity, balanced enhancement
- **0.7-1.0**: High creativity, significant text interpretation and enhancement

**Technical Implementation:**
- Controls the `temperature` parameter in the Granite model
- Influences `decoding_method` (greedy vs. sample)
- Affects how much the model deviates from the original text

#### 2. Emphasis Strength (0.0 - 1.0)
- **0.0-0.2**: Minimal emphasis, flat delivery
- **0.3-0.5**: Moderate emphasis, natural intonation
- **0.6-0.8**: Strong emphasis on key concepts
- **0.9-1.0**: Dramatic emphasis with significant vocal variation

**Technical Implementation:**
- Influences prompt instructions for emphasis markers
- Affects audio generation amplitude variation
- Controls vocal cue placement in enhanced text

## Usage in EchoVerse

### Basic Usage
```python
from ibm_granite_client import IBMGraniteClient

client = IBMGraniteClient()

result = client.generate_narration(
    text="Your text here",
    tone="Professional",
    voice="Female Warm",
    creativity_level=0.7,  # Parameter 1: High creativity
    emphasis_strength=0.5  # Parameter 2: Moderate emphasis
)

print(result['enhanced_text'])
# Play result['audio_data']
```

### Advanced Configuration
```python
# Custom model settings
result = client.generate_narration(
    text="Complex technical documentation requires careful narration.",
    tone="Professional",
    voice="Male Deep",
    creativity_level=0.3,  # Lower creativity for technical content
    emphasis_strength=0.8  # Higher emphasis for clarity
)
```

## Troubleshooting

### Common Issues

1. **Authentication Errors**
   - Verify your API key is correct
   - Check that your IBM Cloud account is active
   - Ensure Watson ML service is properly set up

2. **Project ID Issues**
   - Confirm project ID is correct
   - Verify project has Watson ML service associated

3. **Rate Limiting**
   - IBM Cloud has rate limits on API calls
   - Consider implementing retry logic for production use

4. **Mock Mode**
   - If credentials are missing, the app runs in mock mode
   - Mock mode generates sample audio for testing

### Development Mode

For development and testing without IBM Cloud credentials:

```python
# The client automatically falls back to mock mode
client = IBMGraniteClient()  # No credentials needed for testing

# Mock mode will generate sample narrations
result = client.generate_narration(
    text="Test text",
    tone="Casual",
    voice="Female Warm",
    creativity_level=0.5,
    emphasis_strength=0.6
)
```

## Production Considerations

### Security
- Never hardcode API keys in your source code
- Use environment variables or secure credential management
- Rotate API keys regularly

### Performance
- Cache frequently used narrations
- Implement request queuing for high volume
- Monitor API usage and costs

### Scaling
- Consider using IBM Watson Text-to-Speech for audio generation
- Implement batch processing for multiple narrations
- Use async processing for better user experience

## API Limits and Pricing

- **Lite Plan**: Limited requests per month (free)
- **Standard Plan**: Pay-per-use pricing
- **Enterprise**: Custom pricing and limits

Check [IBM Cloud Pricing](https://cloud.ibm.com/catalog/services/watson-machine-learning) for current rates.

## Support and Resources

- [IBM Watson Machine Learning Documentation](https://cloud.ibm.com/docs/watson-ml)
- [IBM Granite Model Documentation](https://www.ibm.com/products/watsonx-ai/foundation-models)
- [IBM Cloud Support](https://cloud.ibm.com/unifiedsupport/supportcenter)

## Example Integration

Here's a complete example of integrating IBM Granite with custom parameters:

```python
import os
from ibm_granite_client import IBMGraniteClient

# Set up environment
os.environ['IBM_GRANITE_API_KEY'] = 'your_key_here'
os.environ['IBM_GRANITE_PROJECT_ID'] = 'your_project_id'

# Initialize client
granite_client = IBMGraniteClient()

# Test different parameter combinations
test_cases = [
    {"creativity": 0.2, "emphasis": 0.3, "description": "Conservative, subtle"},
    {"creativity": 0.5, "emphasis": 0.5, "description": "Balanced, natural"},
    {"creativity": 0.8, "emphasis": 0.7, "description": "Creative, expressive"},
    {"creativity": 0.9, "emphasis": 0.9, "description": "Highly creative, dramatic"}
]

text = "Welcome to EchoVerse, where your words come alive through AI-powered narration."

for case in test_cases:
    print(f"\nTesting: {case['description']}")
    result = granite_client.generate_narration(
        text=text,
        tone="Professional",
        voice="Female Professional",
        creativity_level=case['creativity'],
        emphasis_strength=case['emphasis']
    )
    
    print(f"Enhanced text: {result['enhanced_text'][:100]}...")
    print(f"Duration: {result['duration']:.2f} seconds")
```

This integration allows EchoVerse to leverage IBM's powerful Granite model for sophisticated narration generation with fine-tuned control over creativity and emphasis.
