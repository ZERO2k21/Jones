# Micro-Break Recommendation System

A research-grade, privacy-focused AI system that detects cognitive fatigue and suggests personalized micro-breaks.

## Features

- **Multi-Modal Monitoring**:
  - **Keystroke Dynamics**: Measures typing entropy and rhythm stability.
  - **Cursor Jitter**: Detects erratic mouse movements indicating fatigue.
  - **Posture Tracking**: Uses **MediaPipe** (webcam) to detect slouching.
  - **Ambient Context**: Monitors noise levels and active window titles.
- **Intelligent Agent**:
  - **Reinforcement Learning**: Uses Q-Learning to adapt to your preferences over time.
  - **Scientific Heuristics**: "Warm starts" with ergonomic rules (20-20-20 rule, hydration intervals).
- **AI Explanations**: Uses **Gemini Flash** to explain *why* a break is suggested based on your real-time data.
- **Privacy First**: All sensor data (video, keystrokes) is processed locally in memory. Only anonymized feature vectors are used for the agent.

## Installation

1.  **Clone the repository**:
    ```bash
    git clone <repo_url>
    cd Jones
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configuration**:
    Create a `.env` file in the root directory:
    ```env
    GEMINI_API_KEY=your_api_key_here
    ```

## Usage

Run the main application:
```bash
python src/main.py
```

- The app runs in the system tray.
- Notifications will appear when fatigue is detected or a scheduled break is due.
- Provide feedback ("Helpful" / "Dismiss") to train the agent.

## Project Structure

- `src/monitors/`: Sensors for Input, Ambient, Window, and Posture.
- `src/features/`: Feature extraction logic (Entropy, Jitter).
- `src/agent/`: RL Agent with Q-Learning and Heuristics.
- `src/llm/`: Gemini API wrapper.
- `src/ui/`: System Tray application.

## Research & Metrics

This system is designed for data collection and analysis suitable for IEEE publications. It calculates:
- **Shannon Entropy** of keystroke flight times.
- **Mean Squared Displacement (MSD)** of cursor movement.
- **Slouch Score** from pose landmarks.
