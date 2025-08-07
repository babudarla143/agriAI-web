🌿 AgriAdvisor AI
AgriAdvisor AI is a user-friendly web application that provides personalized agricultural advice using AI. Users can select their crop, stage, and location to get smart recommendations. The app also displays a static weather box and supports clipboard copying of advice.

📁 Project Structure
agri-advisor-ai/
│
├── backend/
│   ├── index.js               # Express backend server
│   └── routes/advice.js       # API route for AI advice generation
│
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── App.jsx            # Main React app component
│   │   ├── index.js
│   │   ├── styles.css         # Global CSS styling
│   │   └── components/
│   │       ├── CropForm.jsx   # Form to input crop info
│   │       ├── AdviceBox.jsx  # AI advice display
│   │       ├── WeatherBox.jsx # Static weather UI
│   │       └── api/
│   │           └── adviceApi.js # API call logic
│
├── package.json               # Root or backend dependencies
└── README.md                  # This file
🚀 Features
🧠 AI-generated crop advice based on crop, stage, and location
🌤️ Static weather UI with 8 essential metrics
📋 One-click copy to clipboard for advice
💅 Clean UI and fully responsive layout with plain CSS
🛠 Technologies Used
Frontend: React (JavaScript), CSS
Backend: Node.js + Express
Optional AI: Mock logic in /routes/advice.js (can be replaced with real AI)
🔧 Setup Instructions
🖥 Backend
cd backend
npm install
node index.js
Server runs at: http://localhost:5000

Sample mock API in routes/advice.js:

app.post('/api/advice', (req, res) => {
  const { crop, stage, location } = req.body;
  res.json({ advice: `Mock advice for ${crop} at ${stage} stage in ${location}.` });
});
💻 Frontend
cd frontend
npm install
npm start
App runs at: http://localhost:3000

📂 Key Components Overview
📄 CropForm.jsx
A form to select crop, stage, and location. Submits data to backend and stores advice in localStorage.

📄 AdviceBox.jsx
Displays the AI-generated advice. Includes a clipboard copy button.

📄 WeatherBox.jsx
Static weather UI showing UV index, wind, humidity, and other details.

🎨 Global Styling (styles.css)
body {
  background-color: #fefce8;
  font-family: sans-serif;
  margin: 0;
  padding: 0;
}

.container {
  max-width: 1100px;
  margin: auto;
  padding: 20px;
}

.card {
  background: white;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
  margin-bottom: 20px;
}

h1 {
  text-align: center;
  color: #14532d;
}

.............................?
}

input,
select {
  padding: 10px;
  width: 100%;
  margin-bottom: 12px;
  border: 1px solid
📤 API Interface
POST /api/advice
Request:

{
  "crop": "Rice",
  "stage": "Maturity",
  "location": "USA"
}
Response:

{
  "advice": "Apply nitrogen fertilizer moderately during maturity."
}
🧪 Testing the Flow
Select a crop (e.g., Rice)
Choose a growth stage (e.g., Growth)
Enter your location (e.g., Odisha)
Click 🍃 Get AI Advice
View the AI response below and click 📋 to copy it
📈 Future Improvements
🔄 Live weather API integration
🌐 Multilingual language support
📍 Auto-detect user location
🤖 Integration with real AI model (e.g., LLM, fine-tuned BERT)
📄 License
MIT License. Free to use and modify.

🌾 AgriAdvisor AI – Backend
This is the backend service of the AgriAdvisor AI system, which powers personalized agricultural recommendations. It handles AI query generation, weather data integration, semantic search using Qdrant, and database-driven location lookup.

Backend Directory Structure
backend/ │ ├── controllers/ │ └── advice_controller.py # Main logic to handle query, advice generation, Qdrant search │ ├── routes/ │ ├── advice_routes.py # API route for generating advice │ └── location_routes.py # API routes for states, districts, villages, etc. │ ├── database.py # DB session and engine setup ├── crud.py # SQLAlchemy CRUD functions for locations ├── schemas.py # Pydantic schemas for API validation ├── query_generation.py # Query generation and NLP response logic ├── requirements.txt # Required Python packages └── main.py # FastAPI app entry point

🚀 Key Features ✅ Dynamic AI-based advice generation

📍 Location resolution using hierarchical IDs

🧠 Semantic vector search using Qdrant and Sentence Transformers

🌦️ Weather-aware recommendations

🔍 Query & answer generation via NLP model

⚡ FastAPI-based REST endpoints

🧼 Efficient GPU memory management for inference

Technologies Used
FastAPI – Lightweight and fast Python web framework

SQLAlchemy – ORM for database access

SentenceTransformers – For semantic encoding of queries

Qdrant – Vector DB for semantic search

PostgreSQL – Location data storage

Torch – For encoding and AI inference

Uvicorn – ASGI server to run FastAPI

Setup Instructions
Prerequisites
Python 3.9+

PostgreSQL running with required tables

Qdrant vector database running at http://localhost:6333

Installation
cd backend python -m venv venv source venv/bin/activate pip install -r requirements.txt

Run the Server
uvicorn main:app --reload Server will be available at: http://localhost:8000

API Endpoints
POST /get_advice
Returns personalized advice based on input crop, stage, location, and date.

Request JSON:

json Copy Edit { "crop": "Rice", "stage": "Maturity", "location": "28,422,1051", "date": "2025-08-07" } Response JSON:

json Copy Edit { "generated_questions": [...], "weather_data": {...}, "village_name": "Bhawanipatna", "advice_list": [ { "question": "What should farmers do in rice maturity stage?", "advice": "Apply potassium fertilizers moderately..." } ] }

Location APIs
GET /states → List all states

GET /districts/{state_id} → Get districts for state

GET /subdistricts/{district_id} → Get subdistricts for district

GET /villages/{subdistrict_id} → Get villages for subdistrict

GET /village-latlon/{village_name} → Get lat/lon for village

Advice Flow (Simplified)
Frontend sends crop, stage, location, and date

Location is parsed to get village code and name from DB

Weather is retrieved for the given location and date

Query questions are generated via generate_query()

Each query is:

Searched semantically in Qdrant

If not found, answered by LLM with weather context

Final list of question + advice pairs returned

🧪 Testing Use Postman or CURL:

curl -X POST http://localhost:8000/get_advice
-H "Content-Type: application/json"
-d '{"crop":"Maize","stage":"Vegetative","location":"23,211,514","date":"2025-08-07"}'

Requirements Sample (requirements.txt)
fastapi uvicorn sqlalchemy psycopg2 torch sentence-transformers qdrant-client

Future Enhancements
Async DB operations for faster API
🌍 Auto-location using IP geolocation

🔐 Token-based user authentication

🔄 Real-time weather API (e.g., Niruthi integration)

🤖 Replace mock logic with fine-tuned LLM

📄 License MIT License – Free to use, share, and modify.

👨‍💻 Author Developed with ❤️ by D HariBabu