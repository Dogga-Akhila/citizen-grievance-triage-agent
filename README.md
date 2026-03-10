# GHMC Grievance Portal 🏛️

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://cgta-ghmc.streamlit.app)

**Live Demo:** [https://cgta---ghmc-ecttps6u4qbwzpwdnrfpyc.streamlit.app](https://cgta---ghmc-ecttps6u4qbwzpwdnrfpyc.streamlit.app)

An AI-powered Integrated Grievance Redressal System for the Greater Hyderabad Municipal Corporation.

## 🔗 Live Demo / Access

**Local Access:**
You can access the running application directly via your browser at:
👉 **[http://localhost:8504](http://localhost:8504)**

*(Note: The application must be running locally for this link to work.)*

## 🌟 Features

*   **Citizen & Admin Panels**: Role-based access control.
*   **Dual-Mode Location Detection**: 
    *   **Auto-GPS**: Strict one-click live location.
    *   **Manual Search**: Search by area name (e.g., "Charminar") using Geocoding.
*   **Voice Complaint**: Record grievances in any language; AI transcribes and translates to English.
*   **AI Analysis (Gemini)**:
    *   Auto-classification of category (Sanitation, Electrical, etc.).
    *   Urgency detection.
    *   Department assignment suggestions.
    *   Image analysis to auto-describe issues.
*   **Interactive Maps**: 
    *   Citizens can pin/refine their location.
    *   Admins view clustered grievance maps with ward boundaries.
*   **Multi-Language**: Supports English, Telugu, and Hindi (with AI Translation for Admins).

## 🛠️ Tech Stack

*   **Frontend**: Streamlit
*   **Backend/AI**: Python, Google Gemini (via `google-generativeai`)
*   **Database**: SQLite
*   **Mapping**: Folium, Streamlit-Folium, Geopy

## 🚀 Installation

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd gh-grievance-portal
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Environment Setup**:
    *   Create a `.env` file in the root directory.
    *   Add your Google Gemini API Key:
        ```
        GEMINI_API_KEY=your_api_key_here
        ```

4.  **Run the App**:
    ```bash
    python -m streamlit run main.py
    ```

## 📂 Project Structure

*   `main.py`: Entry point and navigation.
*   `auth.py`: User authentication and registration.
*   `citizen_panel.py`: Citizen dashboard (Form, Map, Voice).
*   `admin_panel.py`: Admin dashboard (Analytics, Status Updates).
*   `complaint_handler.py`: Core logic for AI and database interactions.
*   `utils.py`: Helper functions and translations.

## 📝 License

This project is for educational/demonstration purposes.
