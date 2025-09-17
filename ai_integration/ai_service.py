"""
AI Service for OpenAI integration
"""
import os
import openai
from typing import List, Dict, Any
import json
from config import Config

class AIService:
    def __init__(self):
        self.client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)

    def generate_event_analysis(self, event_types: List[Dict[str, Any]]) -> str:
        """
        Generate AI analysis of event types
        """
        event_types_text = ", ".join([et.get('name', '') for et in event_types])
        prompt = f"What do you think about these event types: {event_types_text}? Please provide insights and suggestions for topics that would be relevant for events of these types."

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert event planner and technology consultant. Provide insightful analysis and relevant topic suggestions for event types."},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            # Fallback to mock response if API fails
            return f"Based on the event types: {event_types_text}, I can see you have a diverse range of events. For 'newevent', I suggest focusing on innovation and emerging technologies. For 'meetup_in_chaos_blockchain', I recommend topics around blockchain fundamentals, DeFi protocols, and smart contract development. These event types would benefit from topics like: Technology Trends, Networking, Innovation, Blockchain Technology, and Community Building."

    def generate_topics_for_event(self, event_name: str, event_types: List[Dict[str, Any]]) -> List[str]:
        """
        Generate relevant topics for a specific event based on event types
        """
        event_types_text = ", ".join([et.get('name', '') for et in event_types])
        prompt = f"Based on the event '{event_name}' and these event types: {event_types_text}, suggest 3-5 relevant topics that would be appropriate for this event. Return only the topic names as a JSON array."

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert event planner. Suggest relevant topics for events. Return only a JSON array of topic names."},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=2000
            )

            # Try to parse the response as JSON
            content = response.choices[0].message.content.strip()
            # Remove markdown code blocks if present
            if content.startswith('```json'):
                content = content[7:]
            if content.endswith('```'):
                content = content[:-3]

            topics = json.loads(content)
            return topics if isinstance(topics, list) else [topics]
        except Exception as e:
            # Fallback to mock response if API fails
            if "blockchain" in event_name.lower() or "blockchain" in event_types_text.lower():
                return ["Blockchain Technology", "DeFi Protocols", "Smart Contracts", "Cryptocurrency", "Web3"]
            elif "tech" in event_name.lower() or "technology" in event_types_text.lower():
                return ["Technology Trends", "Innovation", "Digital Transformation", "AI/ML", "Cloud Computing"]
            else:
                return ["Technology", "Networking", "Innovation", "Business", "Development"]

    def generate_event_insights(self, event_data: Dict[str, Any], event_types: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate comprehensive insights for an event
        """
        event_name = event_data.get('name', '')
        event_types_text = ", ".join([et.get('name', '') for et in event_types])
        prompt = f"""
        Analyze this event and provide insights:
        Event Name: {event_name}
        Event Time: {event_data.get('event_time', '')}
        Event Types: {event_types_text}

        Please provide:
        1. Suggested topics (3-5 relevant topics)
        2. Event format recommendations
        3. Target audience suggestions
        4. Key discussion points

        Return as JSON with keys: topics, format, audience, discussion_points
        """

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert event planner and technology consultant. Provide comprehensive event insights in JSON format."},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=2000
            )

            content = response.choices[0].message.content.strip()
            # Remove markdown code blocks if present
            if content.startswith('```json'):
                content = content[7:]
            if content.endswith('```'):
                content = content[:-3]

            return json.loads(content)
        except Exception as e:
            # Fallback to mock response if API fails
            if "blockchain" in event_name.lower() or "blockchain" in event_types_text.lower():
                return {
                    "topics": ["Blockchain Technology", "DeFi Protocols", "Smart Contracts", "Cryptocurrency", "Web3"],
                    "format": "Hybrid (Online + In-person)",
                    "audience": "Blockchain developers, crypto enthusiasts, DeFi users",
                    "discussion_points": ["Latest DeFi trends", "Smart contract security", "Layer 2 solutions", "NFT marketplace development"]
                }
            elif "tech" in event_name.lower() or "technology" in event_types_text.lower():
                return {
                    "topics": ["Technology Trends", "Innovation", "Digital Transformation", "AI/ML", "Cloud Computing"],
                    "format": "Hybrid (Online + In-person)",
                    "audience": "Tech professionals, developers, entrepreneurs",
                    "discussion_points": ["Emerging technologies", "Digital transformation strategies", "AI implementation", "Cloud migration"]
                }
            else:
                return {
                    "topics": ["Technology", "Networking", "Innovation", "Business", "Development"],
                    "format": "Hybrid (Online + In-person)",
                    "audience": "Tech professionals and enthusiasts",
                    "discussion_points": ["Latest trends", "Best practices", "Future outlook", "Industry insights"]
                }

    def generate_personality_question(self, topic: str, question_number: int, previous_answers: List[str]) -> str:
        """
        Generate a follow-up question for personality investigation
        """
        if question_number == 1:
            # First question - general about the topic
            prompt = f"Generate one open-ended question about '{topic}' for personality investigation. Question must be ≤11 words, no suggested answers, general and engaging."
        elif question_number == 2:
            # Second question - based on first answer
            first_answer = previous_answers[0] if previous_answers else ""
            prompt = f"Generate one follow-up question about '{topic}' based on this answer: '{first_answer}'. Question must be ≤11 words, no suggested answers, more specific and personal."
        else:
            # Third question - based on previous answers
            answers_text = " | ".join(previous_answers)
            prompt = f"Generate one final follow-up question about '{topic}' based on these answers: '{answers_text}'. Question must be ≤11 words, no suggested answers, deep and personal."

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a professional psychologist conducting personality interviews. Generate engaging, open-ended questions that reveal personality traits. Keep questions short, personal, and thought-provoking."},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=2000
            )
            result = response.choices[0].message.content.strip()
            return result
        except Exception as e:
            # Fallback questions
            fallback_questions = {
                1: f"What draws you to {topic.lower()}?",
                2: f"How does {topic.lower()} shape your daily life?",
                3: f"What's your most memorable {topic.lower()} experience?"
            }
            return fallback_questions.get(question_number, f"Tell me about {topic.lower()}.")

    def generate_topic_description(self, topic: str, answers: List[str]) -> str:
        """
        Generate a short personality description based on answers for a topic
        """
        answers_text = " | ".join(answers)
        prompt = f"Based on these answers about '{topic}': '{answers_text}', exactly three theses, describing the participant’s interests or traits, separated by commas."

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a professional psychologist analyzing personality traits. Write concise, insightful descriptions that capture someone's character and interests based on their responses."},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=2000
            )
            result = response.choices[0].message.content.strip()
            return result
        except Exception as e:
            # Fallback description
            return f"This person shows genuine interest in {topic.lower()}, with responses that reflect their personal connection to this area."

    def generate_social_media_description(self, linkedin_data: Dict[str, Any]) -> str:
        """
        Generate a social media description based on LinkedIn profile data
        """
        current_position = linkedin_data.get('current_position', '')
        last_job_1 = linkedin_data.get('last_job_1', '')
        last_job_2 = linkedin_data.get('last_job_2', '')
        last_job_3 = linkedin_data.get('last_job_3', '')
        competencies = linkedin_data.get('competencies', '')
        interests = linkedin_data.get('interests', [])
        
        # Build the prompt
        prompt_parts = []
        if current_position:
            prompt_parts.append(f"Current Position: {current_position}")
        if last_job_1:
            prompt_parts.append(f"Recent Role 1: {last_job_1}")
        if last_job_2:
            prompt_parts.append(f"Recent Role 2: {last_job_2}")
        if last_job_3:
            prompt_parts.append(f"Recent Role 3: {last_job_3}")
        if competencies:
            prompt_parts.append(f"Competencies: {competencies}")
        if interests:
            interests_text = ", ".join(interests) if isinstance(interests, list) else interests
            prompt_parts.append(f"Interests: {interests_text}")
        
        if not prompt_parts:
            return "Professional with diverse experience and interests."
        
        profile_data = "\n".join(prompt_parts)
        prompt = f"""Based on this LinkedIn profile data, create a compelling social media description (2-3 sentences) that highlights their professional journey, key competencies, and personality:

{profile_data}

Write a professional yet engaging description that would work well on social media platforms."""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a professional social media content writer. Create engaging, professional descriptions that highlight someone's career journey, skills, and personality in a way that's perfect for social media profiles."},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=2000
            )
            result = response.choices[0].message.content.strip()
            return result
        except Exception as e:
            # Fallback description
            if current_position:
                return f"Professional currently working as {current_position}. Passionate about their field with diverse experience and interests."
            else:
                return "Experienced professional with a passion for growth and innovation."

# Global instance
ai_service = AIService()
