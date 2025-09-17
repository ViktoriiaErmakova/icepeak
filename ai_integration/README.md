# AI Integration Module

This directory contains the OpenAI integration code for future use.

## Files

- `ai_service.py` - Main AI service class with OpenAI integration
- `example_routes.py` - Example of how to integrate AI endpoints (commented out)

## Usage

To use the AI integration in your Flask app:

1. Import the AI service:
```python
from ai_integration.ai_service import ai_service
```

2. Use the service methods:
```python
# Analyze event types
analysis = ai_service.generate_event_analysis(event_types_data)

# Generate topics for an event
topics = ai_service.generate_topics_for_event(event_name, event_types_data)

# Get comprehensive insights
insights = ai_service.generate_event_insights(event_data, event_types_data)
```

## Configuration

The AI service uses the OpenAI API key from `config.py`:
```python
OPENAI_API_KEY = "your-api-key-here"
```

## Features

- ✅ OpenAI GPT-5 integration
- ✅ Fallback mock responses when API fails
- ✅ Token usage tracking
- ✅ Error handling
- ✅ JSON response parsing
- ✅ Database integration ready

## Dependencies

- `openai==1.51.0`
- `requests==2.32.5`

## Example Integration

See `example_routes.py` for complete examples of how to create AI-powered endpoints.
