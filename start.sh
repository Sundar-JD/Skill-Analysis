#!/bin/bash
# Skill Gap Analyzer Startup Script

echo "🚀 Starting Skill Gap Analyzer..."
echo "📍 Project Directory: $(pwd)"
echo "🐍 Activating virtual environment..."

# Activate virtual environment
source .venv/bin/activate

# Check if activation was successful
if [ "$VIRTUAL_ENV" != "" ]; then
    echo "✅ Virtual environment activated: $VIRTUAL_ENV"
else
    echo "❌ Failed to activate virtual environment"
    exit 1
fi

# Check if dependencies are installed
echo "📦 Checking dependencies..."
python -c "import PyPDF2, flask, docx; print('✅ All dependencies available')"

# Kill any existing processes on port 5000
echo "🔄 Cleaning up port 5000..."
lsof -ti:5000 | xargs kill -9 2>/dev/null || true

# Start the Flask application
echo "🌐 Starting Flask application on http://localhost:5000/"
echo "📋 Available endpoints:"
echo "   - Home: http://localhost:5000/"
echo "   - Resume Upload: http://localhost:5000/resume"
echo ""
echo "Press Ctrl+C to stop the server"
echo "═══════════════════════════════════════════════════════════════"

python app.py