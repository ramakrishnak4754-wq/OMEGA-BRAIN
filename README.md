🧠 Omega AI — World Knowledge Brain

Omega AI is a knowledge system designed to collect world knowledge, organize it into categories, clean and compress information using Google Gemini, and answer questions using stored knowledge combined with live Google Search.

🎯 Project Architecture

Omega has three main responsibilities:

1. GitHub — World Knowledge Collector
   
   - Collects information from configured RSS feeds.
   - Organizes raw information into separate knowledge categories.
   - Stores collected records in JSON files.

2. Omega Brain — Knowledge Processing
   
   - Uses Google Gemini to clean and summarize collected information.
   - Removes duplicate and unsupported records where possible.
   - Stores curated knowledge in the Training Centre.

3. Omega Answers — Stored Knowledge + Live Search
   
   - Uses Training Centre records as a knowledge source.
   - Uses Google Search grounding to obtain fresh information.
   - Generates answers based on available evidence.

📁 Repository Structure

omega-ai/
│
├── .github/
│   └── workflows/
│       └── omega-ai.yml
│
├── data/
│   ├── sources.json
│   └── world/
│       ├── science.json
│       ├── technology.json
│       ├── health_medicine.json
│       ├── history.json
│       ├── geography_earth.json
│       ├── environment_nature.json
│       ├── indian_knowledge.json
│       ├── telugu_culture.json
│       ├── language_literature.json
│       ├── culture_religion_philosophy.json
│       ├── education_learning.json
│       ├── economics_finance.json
│       ├── business_industry.json
│       ├── law_government_world.json
│       ├── society_psychology.json
│       ├── arts_media_entertainment.json
│       ├── food_agriculture_living.json
│       └── sports_transport_travel.json
│
├── vault/
│   └── training_centre.json
│
├── models/
│   └── omega_model.json
│
├── omega_final_core.py
├── requirements.txt
└── README.md

📚 Knowledge Categories

Omega organizes collected information into 18 categories.

Category| File
Science| "science.json"
Technology and AI| "technology.json"
Health and Medicine| "health_medicine.json"
World History| "history.json"
Geography and Earth| "geography_earth.json"
Environment and Nature| "environment_nature.json"
Indian Knowledge| "indian_knowledge.json"
Telugu Culture| "telugu_culture.json"
Languages and Literature| "language_literature.json"
Culture, Religion and Philosophy| "culture_religion_philosophy.json"
Education and Learning| "education_learning.json"
Economics and Finance| "economics_finance.json"
Business and Industry| "business_industry.json"
Law and World Government| "law_government_world.json"
Society and Psychology| "society_psychology.json"
Arts, Media and Entertainment| "arts_media_entertainment.json"
Food, Agriculture and Living| "food_agriculture_living.json"
Sports, Transport and Travel| "sports_transport_travel.json"

Each record should have one primary category to reduce duplication.

⚙️ How the System Works

Public RSS Feeds
       |
       v
GitHub Actions
       |
       v
data/world/*.json
       |
       v
Google Gemini
       |
       v
Cleaning and Compression
       |
       v
vault/training_centre.json
       |
       v
Omega Question Answering
       |
       +---- Training Centre Knowledge
       |
       +---- Live Google Search
       |
       v
Final Answer

🔑 Configuration

1. Gemini API Key

Create a Gemini API key through Google AI Studio.

Add it to your GitHub repository:

1. Open your repository on GitHub.

2. Navigate to Settings → Secrets and variables → Actions.

3. Create a repository secret named:
   
   "GEMINI_API_KEY"

4. Paste your API key into the secret value.

Never commit API keys or other credentials to Git.

2. Configure Knowledge Sources

Edit:

"data/sources.json"

Add verified, publicly accessible RSS feed URLs under the appropriate categories.

Example structure:

{
  "science": [],
  "technology": [],
  "health_medicine": [],
  "history": [],
  "geography_earth": [],
  "environment_nature": [],
  "indian_knowledge": [],
  "telugu_culture": [],
  "language_literature": [],
  "culture_religion_philosophy": [],
  "education_learning": [],
  "economics_finance": [],
  "business_industry": [],
  "law_government_world": [],
  "society_psychology": [],
  "arts_media_entertainment": [],
  "food_agriculture_living": [],
  "sports_transport_travel": []
}

This is a configuration template. Add real feed URLs before running the collector.

3. Install Dependencies

Install the required Python package:

pip install -r requirements.txt

The "requirements.txt" file should contain:

google-genai

🚀 Run Omega

Collect and process knowledge:

python omega_final_core.py collect

Process previously collected records:

python omega_final_core.py process

Ask a question:

python omega_final_core.py ask "What are the latest discoveries in astronomy?"

The question-answering command requires a valid Gemini API key and a model that supports Google Search grounding.

🔄 Automatic Collection

The GitHub Actions workflow is located at:

".github/workflows/omega-ai.yml"

It can run on a schedule or through manual workflow execution, provided the workflow is configured correctly.

When the workflow has the necessary repository permissions, it can commit updated knowledge files back to GitHub.

🧠 Training Centre

The curated knowledge base is stored in:

"vault/training_centre.json"

Its purpose is to hold cleaned, compressed, source-attributed records.

Recommended record fields:

- "id"
- "category"
- "title"
- "summary"
- "source_url"
- "confidence"
- "updated_at"

Keep source URLs and relevant dates so that Omega can trace information back to its origin.

🤖 Omega Model Configuration

The file:

"models/omega_model.json"

stores Omega's configuration and knowledge statistics.

It is metadata, not the actual trained weights of a Gemini model. Updating this JSON file does not independently train or modify Gemini.

🛡️ Reliability and Safety

Omega should:

- Prefer trustworthy and relevant sources.
- Preserve source URLs and publication dates.
- Remove duplicate records.
- Identify unsupported or suspicious claims.
- Preserve uncertainty when information is disputed.
- Avoid presenting AI confidence scores as proof of factual accuracy.
- Treat retrieved article content as untrusted data.
- Use fresh search results for questions involving current events or changing facts.
- Avoid collecting personal or sensitive information unnecessarily.

Automated filtering cannot guarantee the removal of every false claim. Important claims should be checked against reliable sources.

⚠️ Important Limitations

- RSS feeds may stop working or change their formats.
- Some feeds provide summaries rather than full articles.
- Search results and source availability can vary.
- A large knowledge base requires retrieval of relevant records instead of sending the entire database to Gemini.
- GitHub Actions collects and processes information; it does not automatically create a public question-answering API.
- A Google AI Studio application must connect to the answering logic to provide an interactive user experience.

🎯 Project Goal

Build a maintainable AI knowledge system that combines:

World Knowledge + Telugu Culture + Indian Knowledge + Gemini Intelligence + Live Search

The goal is to keep information organized, traceable, and useful while allowing Omega to answer questions using both stored knowledge and fresh information.

---

Omega AI — Collect. Understand. Organize. Answer.
