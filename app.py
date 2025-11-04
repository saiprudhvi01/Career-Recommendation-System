import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Configure Gemini API
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is not set")
genai.configure(api_key=GEMINI_API_KEY)

# Function to get a free model that supports generateContent
def get_available_model():
    try:
        models = genai.list_models()
        # Prioritize officially supported models for generateContent
        supported_models = [
            'models/gemini-2.5-flash',
            'models/gemini-2.5-flash-lite',
            'models/gemini-2.5-pro',
            'models/gemini-2.0-flash',
            'models/gemini-2.0-flash-lite',
            'models/gemini-pro',  # Fallback to gemini-pro if available
            'models/gemini-1.5-pro-latest'  # Final fallback
        ]
        
        print("\nChecking available models that support generateContent:")
        available_models = []
        for m in models:
            if 'generateContent' in m.supported_generation_methods:
                available_models.append(m.name)
                print(f"- {m.name}")
        
        # Try to find and return the first supported model
        for model_name in supported_models:
            if model_name in available_models:
                print(f"\nSelected model: {model_name}")
                return model_name
                
        raise ValueError("No suitable model found that supports generateContent")
    except Exception as e:
        raise ValueError(f"Error listing models: {str(e)}")

# Initialize the model
model = None
try:
    model_name = get_available_model()
    model = genai.GenerativeModel(model_name)
    # Test the model with a simple prompt
    test_response = model.generate_content("Test connection")
    print(f"Successfully initialized and tested model: {model_name}")
    print(f"Test response: {test_response.text[:200]}...")
except Exception as e:
    print(f"\nError initializing model: {str(e)}")
    print("\nPlease check your API key and internet connection.")
    print("Make sure you have access to the Gemini API and the required models.")
    model = None

@app.route('/')
def index():
    return render_template('home.html')

@app.route('/assessment', methods=['GET', 'POST'])
def assessment():
    if request.method == 'POST':
        # Get selected skills from the form
        user_skills = request.form.getlist('skills')
        
        if not user_skills:
            # Get all available skills for the form
            all_skills = sorted(list(set(skill for skills in CAREER_SKILLS.values() for skill in skills)))
            formatted_skills = [(skill, skill.replace('_', ' ').title()) for skill in all_skills]
            return render_template('assessment.html', 
                                 all_skills=formatted_skills, 
                                 show_results=False,
                                 error='Please select at least one skill')
        
        # Get recommendations
        recommendations = get_rule_based_recommendations(user_skills)
        
        # Get all available skills for the form
        all_skills = sorted(list(set(skill for skills in CAREER_SKILLS.values() for skill in skills)))
        formatted_skills = [(skill, skill.replace('_', ' ').title()) for skill in all_skills]
        
        return render_template('assessment.html',
                             recommendations=recommendations,
                             selected_skills=user_skills,
                             all_skills=formatted_skills,
                             show_results=True)
    
    # For GET request, show the form with all skills
    all_skills = sorted(list(set(skill for skills in CAREER_SKILLS.values() for skill in skills)))
    formatted_skills = [(skill, skill.replace('_', ' ').title()) for skill in all_skills]
    
    return render_template('assessment.html', all_skills=formatted_skills, show_results=False)

@app.route('/features')
def features():
    return render_template('features.html')

# Career skills and categories
CAREER_SKILLS = {
    'Software Developer': ['programming', 'algorithms', 'problem_solving', 'software_design', 'debugging', 'version_control'],
    'Data Scientist': ['data_analysis', 'statistics', 'machine_learning', 'python', 'data_visualization', 'sql'],
    'Web Developer': ['html', 'css', 'javascript', 'web_design', 'frontend', 'backend', 'frameworks'],
    'Cybersecurity Analyst': ['network_security', 'ethical_hacking', 'risk_assessment', 'incident_response', 'security_audit'],
    'AI/ML Engineer': ['machine_learning', 'deep_learning', 'neural_networks', 'python', 'data_processing', 'nlp'],
    'DevOps Engineer': ['cloud_computing', 'ci_cd', 'docker', 'kubernetes', 'aws', 'automation'],
    'UI/UX Designer': ['user_research', 'wireframing', 'prototyping', 'ui_design', 'ux_design', 'figma'],
    'Data Analyst': ['data_analysis', 'excel', 'sql', 'data_visualization', 'statistics', 'reporting'],
    'Cloud Architect': ['cloud_computing', 'aws', 'azure', 'gcp', 'infrastructure', 'security'],
    'Product Manager': ['product_strategy', 'market_research', 'agile', 'project_management', 'user_stories']
}

SKILL_CATEGORIES = {
    'programming': 'Technical',
    'algorithms': 'Technical',
    'problem_solving': 'Analytical',
    'software_design': 'Technical',
    'debugging': 'Technical',
    'version_control': 'Technical',
    'data_analysis': 'Analytical',
    'statistics': 'Analytical',
    'machine_learning': 'Technical',
    'python': 'Technical',
    'data_visualization': 'Analytical',
    'sql': 'Technical',
    'html': 'Technical',
    'css': 'Technical',
    'javascript': 'Technical',
    'web_design': 'Creative',
    'frontend': 'Technical',
    'backend': 'Technical',
    'frameworks': 'Technical',
    'network_security': 'Technical',
    'ethical_hacking': 'Technical',
    'risk_assessment': 'Analytical',
    'incident_response': 'Problem-Solving',
    'security_audit': 'Analytical',
    'deep_learning': 'Technical',
    'neural_networks': 'Technical',
    'data_processing': 'Analytical',
    'nlp': 'Technical',
    'cloud_computing': 'Technical',
    'ci_cd': 'Technical',
    'docker': 'Technical',
    'kubernetes': 'Technical',
    'aws': 'Technical',
    'automation': 'Technical',
    'user_research': 'Analytical',
    'wireframing': 'Creative',
    'prototyping': 'Creative',
    'ui_design': 'Creative',
    'ux_design': 'Creative',
    'figma': 'Technical',
    'excel': 'Technical',
    'reporting': 'Communication',
    'azure': 'Technical',
    'gcp': 'Technical',
    'infrastructure': 'Technical',
    'security': 'Technical',
    'product_strategy': 'Strategic',
    'market_research': 'Analytical',
    'agile': 'Management',
    'project_management': 'Management',
    'user_stories': 'Communication'
}

# Weights for different skill categories
SKILL_WEIGHTS = {
    'Technical': 1.0,
    'Analytical': 0.9,
    'Creative': 0.8,
    'Problem-Solving': 0.9,
    'Communication': 0.7,
    'Management': 0.8,
    'Strategic': 0.85
}

def calculate_skill_scores(user_skills):
    """
    Calculate career suitability scores based on user skills
    """
    career_scores = {}
    
    for career, skills in CAREER_SKILLS.items():
        score = 0
        matched_skills = []
        
        for skill in skills:
            if skill in user_skills:
                skill_category = SKILL_CATEGORIES.get(skill, 'Other')
                skill_weight = SKILL_WEIGHTS.get(skill_category, 0.5)
                score += skill_weight
                matched_skills.append({
                    'skill': skill.replace('_', ' ').title(),
                    'category': skill_category,
                    'weight': skill_weight
                })
        
        if score > 0:
            career_scores[career] = {
                'score': round(score / len(skills) * 100, 1),  # Convert to percentage
                'matched_skills': matched_skills,
                'total_skills': len(skills)
            }
    
    # Sort careers by score in descending order
    sorted_careers = sorted(career_scores.items(), key=lambda x: x[1]['score'], reverse=True)
    return dict(sorted_careers)

def get_rule_based_recommendations(user_skills):
    """
    Get career recommendations based on rule-based matching
    """
    career_scores = calculate_skill_scores(user_skills)
    
    # Get top 3 careers
    top_careers = dict(list(career_scores.items())[:3])
    
    # Get skill improvement suggestions for each career
    for career, data in top_careers.items():
        current_skills = set(skill['skill'].lower().replace(' ', '_') for skill in data['matched_skills'])
        all_required_skills = set(skill.lower() for skill in CAREER_SKILLS[career])
        missing_skills = all_required_skills - current_skills
        
        # Add missing skills to the career data
        data['missing_skills'] = [skill.replace('_', ' ').title() for skill in missing_skills]
    
    return top_careers

@app.route('/career', methods=['GET', 'POST'])
@app.route('/Career', methods=['GET', 'POST'])  # Handle case sensitivity
@app.route('/my-career', methods=['GET', 'POST'])  # Alternative URL
@app.route('/mycareer', methods=['GET', 'POST'])  # Another common variation
def career():
    if request.method == 'POST':
        # Get selected skills from the form
        user_skills = request.form.getlist('skills')
        
        if not user_skills:
            return render_template('career.html', error='Please select at least one skill')
        
        # Get recommendations
        recommendations = get_rule_based_recommendations(user_skills)
        
        # Get all available skills for the form
        all_skills = sorted(list(set(skill for skills in CAREER_SKILLS.values() for skill in skills)))
        formatted_skills = [(skill, skill.replace('_', ' ').title()) for skill in all_skills]
        
        return render_template(
            'career.html',
            recommendations=recommendations,
            selected_skills=user_skills,
            all_skills=formatted_skills,
            show_results=True
        )
    
    # For GET request, show the form with all skills
    all_skills = sorted(list(set(skill for skills in CAREER_SKILLS.values() for skill in skills)))
    formatted_skills = [(skill, skill.replace('_', ' ').title()) for skill in all_skills]
    
    return render_template('career.html', all_skills=formatted_skills, show_results=False)

@app.route('/recommend', methods=['POST'])
def recommend():
    """
    API endpoint to get career recommendations based on skills
    """
    try:
        data = request.get_json()
        if not data or 'skills' not in data:
            return jsonify({'error': 'No skills provided'}), 400
            
        user_skills = data['skills']
        if not isinstance(user_skills, list):
            return jsonify({'error': 'Skills should be provided as an array'}), 400
            
        recommendations = get_rule_based_recommendations(user_skills)
        return jsonify({
            'status': 'success',
            'recommendations': recommendations
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/chat', methods=['GET', 'POST'])
def chat():
    if request.method == 'GET':
        return render_template('chat.html')
    
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({'error': 'No message provided'}), 400
    
    try:
        if not model:
            error_msg = "Error: Chat model failed to initialize. Please check the server logs for details."
            print(error_msg)
            return jsonify({
                'error': error_msg,
                'suggestion': 'Please ensure your API key is valid and you have access to the Gemini API.'
            }), 500
            
        # Add some basic error handling for the API call
        try:
            response = model.generate_content(user_message)
            if not response or not hasattr(response, 'text') or not response.text:
                raise Exception("Invalid response from the model")
                
            bot_reply = response.text
            return jsonify({'reply': bot_reply})
            
        except Exception as api_error:
            print(f"Error in model.generate_content: {str(api_error)}")
            return jsonify({
                'error': f"Error getting response from Gemini: {str(api_error)}",
                'suggestion': 'The model might be temporarily unavailable. Please try again in a moment.'
            }), 500
            
    except Exception as e:
        print(f"Unexpected error in chat endpoint: {str(e)}")
        return jsonify({
            'error': f"An unexpected error occurred: {str(e)}",
            'suggestion': 'Please try again or contact support if the problem persists.'
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=False)
