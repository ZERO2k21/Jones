import google.generativeai as genai
import os
import logging

class GeminiWrapper:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            logging.warning("No Gemini API Key found. LLM features will be disabled.")
            self.model = None
        else:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('models/gemini-flash-latest')

    def generate_summary(self, features):
        """
        Generates a cognitive state summary based on features.
        Features: [Entropy, Jitter, Noise_dB, Time_Since_Break, (Optional) Active_Window, (Optional) Posture]
        """
        if not self.model:
            return "LLM Disabled (No API Key)"

        entropy, jitter, noise, time_since = features[:4]
        active_window = features[4] if len(features) > 4 else "Unknown"
        posture = features[5] if len(features) > 5 else "Unknown"
        
        prompt = (
            f"Analyze the following user behavioral data and provide a 1-sentence cognitive state assessment:\n"
            f"- Keystroke Entropy: {entropy:.2f} (High = erratic/stress, Low = stable)\n"
            f"- Cursor Jitter: {jitter:.2f} (High = fatigue/restless)\n"
            f"- Ambient Noise: {noise:.2f} dB\n"
            f"- Time Working: {time_since:.1f} minutes\n"
            f"- Active App: {active_window}\n"
            f"- Posture: {posture}\n\n"
            f"Assessment:"
        )
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logging.error(f"Gemini API Error: {e}")
            return "Error generating summary."
