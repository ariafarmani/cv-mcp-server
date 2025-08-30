# CV MCP Server

A comprehensive Model Context Protocol (MCP) server for processing, parsing, and matching Dutch CVs/resumes with job requirements. Built with Python, SQLite, and advanced matching algorithms.

## 🚀 Features

### Core Functionality
- **PDF CV Processing**: Extract text from PDF resumes using pdfplumber
- **Multilingual Parsing**: Handle Dutch/English mixed content (WERKERVARING vs EXPERIENCE)
- **Smart Skills Extraction**: Extract technical skills with proficiency levels and categories
- **Work Experience Analysis**: Parse complex job histories with dates, companies, and achievements
- **Advanced Matching**: Fuzzy string matching with weighted scoring algorithms
- **SQLite Database**: Persistent storage with comprehensive schema design

### MCP Tools Available (Natural Language Interface!)
1. **`find_candidates`** 🔍 - Find candidates using natural language (e.g., "senior java developers")
2. **`show_candidate`** 👤 - Show detailed candidate profile (e.g., "show candidate 1") 
3. **`compare_candidates`** ⚖️ - Compare multiple candidates (e.g., "compare 1, 2, 3")
4. **`refresh_database`** 🔄 - Process PDF files and update database (e.g., "refresh database")
5. **`database_overview`** 📊 - Database statistics and overview (e.g., "show stats")

### Advanced Features  
- **🎯 Natural Language Interface**: Use simple phrases like "find senior java developers" instead of complex JSON
- **🧠 Intelligent Query Parsing**: Automatically extracts skills, experience levels, and requirements  
- **💬 Conversational Recruiter Experience**: Responses feel like talking to a professional recruiter
- **📊 Smart Candidate Presentation**: Match percentages, experience levels, and clear formatting
- **🏛️ Location-Aware Emojis**: Amsterdam 🏛️, Rotterdam 🚢, Utrecht 🏰 for better context
- **😅 Friendly Error Handling**: Encouraging suggestions instead of technical errors
- **Smart File Processing**: MD5 hash tracking to avoid re-processing unchanged files
- **Quality Validation**: Comprehensive data quality checks and issue reporting
- **Error Recovery**: Graceful error handling with detailed logging
- **Performance Optimization**: Efficient processing of multiple CVs
- **Comprehensive Testing**: Full test suite for all components

## 📋 Requirements

- Python 3.8+
- Virtual environment (recommended)
- PDF files containing Dutch/English CVs

## 🔧 Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd cv-mcp-server
```

### 2. Set Up Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize Database
```bash
python -c "from src.database import init_database; init_database()"
```

## 📁 Project Structure

```
cv-mcp-server/
├── src/                          # Source code
│   ├── mcp_server.py            # Main MCP server implementation
│   ├── database.py              # SQLite database operations
│   ├── cv_parser.py             # PDF parsing and text extraction
│   ├── matcher.py               # Candidate matching algorithms
│   └── models.py                # Data models and structures
├── data/                         # Data directory
│   ├── pdfs/                    # PDF files to process
│   ├── cv_database.db           # SQLite database (created automatically)
│   └── processed_files.json    # File processing log
├── tests/                       # Test files
├── process_cvs.py              # PDF processing pipeline script
├── test_mcp_server.py          # MCP server testing suite
├── requirements.txt            # Python dependencies
├── .gitignore                  # Git ignore rules
└── README.md                   # This file
```

## 🚀 Quick Start

### 1. Add PDF Files
Place your CV PDF files in the `data/pdfs/` directory:
```bash
mkdir -p data/pdfs
# Copy your PDF files to data/pdfs/
```

### 2. Process CVs
```bash
# Process all PDFs
python process_cvs.py

# Test with first 3 files only
python process_cvs.py --test

# Force reprocess all files
python process_cvs.py --force
```

### 3. Start MCP Server
```bash
python src/mcp_server.py
```

### 4. Test the Server
```bash
python test_mcp_server.py
```

## 🔍 Usage Examples

### Processing Pipeline
```python
# Basic PDF processing
from src.database import init_database
from process_cvs import CVProcessingPipeline

# Initialize database
init_database()

# Process CVs
pipeline = CVProcessingPipeline()
results = pipeline.process_all_pdfs()
```

### MCP Tools Usage (Natural Language!)

The MCP server now supports **natural language queries** - no more complex JSON!

```python
# Search for candidates with natural language
result = await find_candidates(query="senior java developers")
result = await find_candidates(query="python programmers with 3+ years experience") 
result = await find_candidates(query="experienced angular developers")

# Get candidate profiles easily
profile = await show_candidate(request="show candidate 1")
profile = await show_candidate(request="profile of candidate 5")

# Compare candidates simply
comparison = await compare_candidates(request="compare candidates 1, 2, 3")
comparison = await compare_candidates(request="compare 1 and 5")

# Refresh database with natural language
refresh = await refresh_database(request="refresh database")
refresh = await refresh_database(request="force refresh all files")

# Get database statistics
stats = await database_overview(request="show database stats")
```

### Legacy JSON Usage (Still Supported)
```python
# Traditional JSON format still works for programmatic use
result = await search_candidates(
    job_description="Senior Java Developer position...",
    required_skills=["Java", "Spring Boot", "PostgreSQL"], 
    min_experience=5
)
```

## 🗣️ Conversational Recruiter Experience

Your MCP server now responds like a **professional recruiter** - friendly, helpful, and informative!

### 🎯 Example Search Response
```
Query: "senior java developers in Netherlands"

🎯 **Found 3 candidates for: 'senior java developers in Netherlands'**

Excellent! I've found some strong candidates that could be perfect for this role:

**1. Sarah van der Berg** ⭐ (Senior - 6 years)
   📊 **85% match** • 🏛️ Amsterdam
   💼 Currently: Senior Java Developer at ING Bank
   🔧 Key skills: Java ⭐, Spring Boot ⭐, Microservices 💪

**2. Carlos Silva** 🏆 (Senior/Lead - 8 years)
   📊 **92% match** • 🏛️ Amsterdam  
   💼 Currently: Lead Software Architect at Adyen
   🔧 Key skills: Java ⭐, Spring Boot ⭐, AWS ⭐

💡 **Next steps:**
   • For details: `show candidate Sarah van der Berg` or `show candidate 1`
   • Compare top candidates: `compare candidates 1, 8`
```

### 👤 Example Profile Response
```
Query: "show candidate 1"

👤 **Profile: Sarah van der Berg** ⭐

📍 **Location:** Amsterdam
⏱️ **Experience:** 6 years (Senior level professional)

💼 **Professional Summary:**
Senior Java Developer with 6+ years experience building enterprise applications. 
Expert in Spring Boot, microservices, and cloud architecture.

🏢 **Currently:** Senior Java Developer at ING Bank
🎯 **Key achievements:** Led team of 5 developers, Reduced response time by 40%

🛠️ **Technical Skills:**
   • **Programming:** Java ⭐, Python
   • **Framework:** Spring Boot ⭐, Hibernate 💪
   • **Cloud:** AWS ⭐, Docker 💪

📞 **Contact:** 📧 sarah.vandeberg@email.com • 📱 +31 6 12345678

💡 **What's next?**
   • Compare with others: `compare candidates 1, 2, 3`
   • Find similar: `java developers`
```

### 😅 Friendly Error Handling
```
Query: "quantum computing specialists with 20+ years"

🔍 **No exact matches found for: 'quantum computing specialists with 20+ years'**

Don't worry! Let me suggest some alternatives:

📉 **Try lowering experience requirements:**
   • `senior quantum developer`
   • `quantum computing with 5+ years`

🌟 **Popular searches that work:**
   • `java developer netherlands`
   • `python data scientist`
   • `react frontend developer`

💡 **Tip:** Try broader terms or check our database: `database overview`
```

## 🗣️ Natural Language Examples

### 🔍 Finding Candidates
```
"find senior java developers"
"python programmers with 3+ years experience"  
"experienced angular developers"
"junior data scientists"
"fullstack engineers with react and node.js"
"lead software architect 7 years"
"spring boot developers with microservices" 
"devops engineer with docker and kubernetes"
"frontend developer with vue.js"
```

### 👤 Viewing Profiles  
```
"show candidate 1"
"profile of candidate 5"
"details for candidate 12"
"candidate 3"
```

### ⚖️ Comparing Candidates
```
"compare candidates 1, 2, 3"
"compare 1 and 5"
"side by side comparison of 2, 4, 7"
"candidates 1, 3, 6"
```

### 🔄 Database Management
```
"refresh database"            # Process new/changed files only
"force refresh all files"     # Reprocess everything
"process new CVs" 
"show database stats"
"how many candidates do we have?"
```

### 🧠 Smart Query Understanding

The system automatically extracts:
- **Skills**: Java, Python, React, Angular, Docker, etc.
- **Experience Levels**: 
  - "senior" → 5+ years
  - "experienced" → 3+ years  
  - "junior" → 0 years
  - "lead/principal" → 7+ years
  - "3+ years" → 3 years (exact)
- **Job Titles**: Converts "fullstack" to relevant skills
- **Technologies**: Maps "spring boot", "node.js", "vue.js" correctly

### Database Operations
```python
from src.database import get_all_candidates, search_by_skills

# Get all candidates
candidates = get_all_candidates()

# Search by skills
java_devs = search_by_skills(
    required_skills=["Java", "Spring"],
    min_proficiency="Intermediate"
)
```

## 📊 Database Schema

### Tables Overview
- **`candidates`**: Personal information, experience, contact details
- **`skills`**: Technical skills with proficiency levels and categories  
- **`work_experience`**: Detailed job history with technologies and achievements
- **`education`**: Academic background and qualifications
- **`certifications`**: Professional certifications and training
- **`languages`**: Language skills and proficiency levels

### Example Queries
```sql
-- Find Java developers
SELECT c.name, c.experience_years, s.proficiency_level
FROM candidates c
JOIN skills s ON c.id = s.candidate_id  
WHERE s.skill_name = 'Java';

-- Get candidate work history
SELECT company, role, start_date, end_date, technologies
FROM work_experience 
WHERE candidate_id = 1
ORDER BY start_date DESC;
```

## 🧠 Matching Algorithm

### Weighted Scoring System
- **Skills Match (40%)**: Exact + fuzzy matching with proficiency weighting
- **Experience Score (30%)**: Years + role relevance + seniority level  
- **Domain Match (20%)**: Industry keywords from job description
- **Location Score (10%)**: Geographic preference matching

### Proficiency Levels
- **Expert** (1.0): Advanced professional level
- **Advanced** (0.8): Strong working knowledge  
- **Intermediate** (0.6): Solid foundation
- **Beginner** (0.3): Basic understanding

### Technology Categories
- **Programming**: Java, Python, JavaScript, C#, etc.
- **Frontend**: React, Angular, Vue, HTML, CSS, etc.
- **Backend**: Spring, Django, Express, ASP.NET, etc.
- **Database**: SQL, MySQL, PostgreSQL, MongoDB, etc.
- **Cloud**: AWS, Azure, GCP, Docker, Kubernetes, etc.
- **Tools**: Git, JIRA, Maven, Jenkins, etc.

## 📈 Performance

### Processing Metrics
- **Average Processing Time**: ~0.4 seconds per PDF
- **Database Operations**: < 0.1s response time
- **Search Queries**: < 0.5s for complex matching
- **Memory Usage**: Efficient single-file processing

### Scalability
- **File Change Detection**: Skip unchanged files for performance
- **Batch Processing**: Handle multiple PDFs efficiently  
- **Error Recovery**: Individual file failures don't stop processing
- **Quality Validation**: Comprehensive data quality checks

## 🧪 Testing

### Run All Tests
```bash
# Test MCP server functionality (legacy JSON interface)
python test_mcp_server.py

# Test natural language interface
python test_natural_language.py
python test_natural_language_mcp.py

# Test CV processing pipeline
python process_cvs.py --test

# Check parsing results
python check_results.py

# Debug parser with specific file
python debug_parser.py
```

### Test Coverage
- ✅ Database operations and schema
- ✅ PDF text extraction and parsing
- ✅ Skills and experience extraction
- ✅ Matching algorithms and scoring
- ✅ MCP server tools and error handling
- ✅ **Natural language query parsing**
- ✅ **Conversational interface with examples**
- ✅ File processing pipeline

## 🐛 Troubleshooting

### Common Issues

**No PDFs Found**
```bash
# Ensure PDF directory exists and contains files
mkdir -p data/pdfs
ls data/pdfs/*.pdf
```

**Database Issues**
```bash
# Reinitialize database
rm -f data/cv_database.db
python -c "from src.database import init_database; init_database()"
```

**Import Errors**
```bash
# Activate virtual environment
source venv/bin/activate
pip install -r requirements.txt
```

**Poor Parsing Results**
- Check PDF quality and text extractability
- Review parsing logs in `cv_processing.log`
- Use debug script: `python debug_parser.py`

### Performance Issues
- **Large PDFs**: Processing time increases with file size
- **Many Files**: Use `--limit N` to process subset first
- **Memory Usage**: Process handles one file at a time efficiently

## 🔧 Configuration

### Environment Variables
```bash
# Optional: Set custom database path
export CV_DATABASE_PATH="custom/path/cv_database.db"

# Optional: Set custom PDF directory
export PDF_DIRECTORY="custom/pdfs/"

# Optional: Set logging level
export LOG_LEVEL="DEBUG"
```

### Processing Options
```bash
# Limit number of files to process
python process_cvs.py --limit 5

# Force reprocess all files (ignore modification dates)
python process_cvs.py --force

# Test mode (process only 2-3 files)
python process_cvs.py --test
```

## 🚀 Deployment

### MCP Server Deployment
```bash
# Start server
python src/mcp_server.py

# Run in background (Unix/Mac)
nohup python src/mcp_server.py > server.log 2>&1 &

# With custom port (if configured)
MCP_PORT=8080 python src/mcp_server.py
```

### Production Considerations
- **Database Backups**: Regular SQLite backup strategy
- **File Management**: Automated PDF file organization
- **Monitoring**: Log analysis and error tracking
- **Scaling**: Consider PostgreSQL for large deployments

## 📝 Development

### Adding New Features

**New Skills Categories**
```python
# Edit src/matcher.py
TECH_CATEGORIES = {
    'new_category': ['keyword1', 'keyword2'],
    # ... existing categories
}
```

**Custom Parsing Rules**
```python
# Edit src/cv_parser.py
def custom_extraction_function(text):
    # Add custom parsing logic
    pass
```

**Additional MCP Tools**
```python
# Edit src/mcp_server.py
@server.call_tool()
async def new_tool():
    # Implement new functionality
    pass
```

### Code Style
- **Python**: PEP 8 compliance
- **Docstrings**: Comprehensive function documentation
- **Type Hints**: Full type annotation support
- **Error Handling**: Graceful failure with logging

## 📄 License

This project is developed as a CV processing and matching system. Please ensure compliance with data privacy regulations (GDPR) when processing personal information.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Make your changes
4. Add tests for new functionality
5. Commit your changes (`git commit -m 'Add new feature'`)
6. Push to the branch (`git push origin feature/new-feature`)
7. Open a Pull Request

## 📞 Support

### Getting Help
- Check the troubleshooting section above
- Review test outputs for debugging information
- Check log files: `cv_processing.log`
- Run debug scripts for specific issues

### Known Limitations
- **Contact Extraction**: Limited email/phone extraction accuracy
- **Skills Parsing**: Generic word extraction needs improvement  
- **Date Formats**: Some Dutch date formats may not parse correctly
- **Complex CVs**: Multi-column or image-heavy PDFs may have extraction issues

### Future Improvements
- Enhanced skills extraction with ML models
- Better Dutch date format parsing
- Improved contact information extraction
- Multi-language support expansion
- Real-time processing capabilities

---

**🎯 Ready to process Dutch CVs with advanced matching capabilities!**