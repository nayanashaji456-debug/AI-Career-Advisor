import os
from flask import (
    Flask, render_template, request, redirect, url_for, 
    flash, session, g, get_flashed_messages
)
from flask_login import (
    LoginManager, UserMixin, login_user, logout_user, 
    login_required, current_user
)
from flask_babel import Babel, gettext as _
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError, OperationalError
import time
import json 

# Initialize the app
import os
from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "Smart Kissan Assistant is live!"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)


# --- CONFIGURATION ---
app.config['SECRET_KEY'] = 'your_super_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///career_advisor.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Flask-Babel configuration
app.config['BABEL_DEFAULT_LOCALE'] = 'en'
app.config['BABEL_TRANSLATION_DIRECTORIES'] = 'translations'

# --- INITIALIZE EXTENSIONS ---
db = SQLAlchemy(app)
login_manager = LoginManager(app)
babel = Babel() 

# --- DATABASE MODELS ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    role = db.Column(db.String(50), nullable=False, default='User')
    password_hash = db.Column(db.String(128), nullable=False) 
    
    def set_password(self, password):
        self.password_hash = password
        
    def check_password(self, password):
        return self.password_hash == password

class Field(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=False)
    universities = db.Column(db.Text) 
    certifications = db.Column(db.Text)
    guidance = db.Column(db.Text)

# --- ASSESSMENT DATA ---
QUIZ_QUESTIONS = [
    {'text': _('I enjoy solving complex problems that require logical thinking.'), 'scores': {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5}},
    {'text': _('I find it easy to come up with new ideas or solutions.'), 'scores': {'A': 5, 'B': 4, 'C': 3, 'D': 2, 'E': 1}},
    {'text': _('I am good at explaining complicated concepts to others.'), 'scores': {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5}},
    {'text': _('I prefer to work with numbers and analyze data.'), 'scores': {'A': 2, 'B': 4, 'C': 3, 'D': 5, 'E': 1}},
    {'text': _('I am comfortable giving presentations in front of a group.'), 'scores': {'A': 1, 'B': 2, 'C': 3, 'D': 5, 'E': 4}},
    {'text': _('I often look for ways to improve existing processes.'), 'scores': {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5}},
    {'text': _('I am patient when learning a new technology.'), 'scores': {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5}},
    {'text': _('I enjoy drawing, writing, or making music.'), 'scores': {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5}},
    {'text': _('I feel energized after working with a team.'), 'scores': {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5}},
    {'text': _('I notice small details that others miss.'), 'scores': {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5}}
]

# --- FIELD DATA & SKILL MAPPING (Used for initial population) ---
field_data = {
    'Data Science': {
        'name': _('Data Science'),
        'description': _('A field that uses scientific methods to extract knowledge and insights from data.'),
        'universities': [
            {'name': _('IIT Madras'), 'location': 'Chennai', 'link': 'https://www.iitm.ac.in/'},
            {'name': _('Indian Statistical Institute'), 'location': 'Kolkata', 'link': 'https://www.isical.ac.in/'}
        ],
        'certifications': [_('Google Data Analytics Professional Certificate'), _('IBM Data Science Professional Certificate')],
        'guidance': _('Focus on mastering Python, R, SQL. Build portfolio on Kaggle and GitHub.')
    },
    
    'Strategic Communication & Advocacy': {
    'name': _('Strategic Communication & Advocacy'),
    'description': _('The vital skill of effectively conveying ideas verbally, in writing, and visually, serving as the foundation for careers that require **persuasion, negotiation, public advocacy, and mass influence.**'),
    'universities': [
        # Premier institute for Journalism and Mass Communication
        {'name': _('Indian Institute of Mass Communication (IIMC)'), 'location': 'New Delhi', 'link': 'http://www.iimc.gov.in/'},
        # Top university for humanities, social sciences, and public policy
        {'name': _('Jawaharlal Nehru University (JNU)'), 'location': 'New Delhi', 'link': 'https://www.jnu.ac.in/'},
        # Top-ranked law school (crucial for lawyer/defending/politics)
        {'name': _('National Law School of India University (NLSIU)'), 'location': 'Bengaluru', 'link': 'https://www.nls.ac.in/'}
    ],
    'certifications': [
        _('Certified Corporate Communications Professional (IIMC)'),
        _('Legal English Certificate (Cambridge/TOLES)'),
        _('Google Digital Marketing & E-commerce Certificate')
    ],
    'guidance': _('To succeed, specialize in a domain (e.g., Law, Marketing, Politics) and master persuasive writing, public speaking, and debate. Your network and portfolio of debates/campaigns are crucial for careers like **Lawyer, Speaker, Influencer, and Media Analyst.**')
},
    'Web Development': {
        'name': _('Web Development'),
        'description': _('Building and maintaining websites and web applications.'),
        'universities': [
            {'name': _('VIT Vellore'), 'location': 'Vellore', 'link': 'https://vit.ac.in/'},
        ],
        'certifications': [_('FreeCodeCamp Responsive Web Design Certification'), _('The Web Developer Bootcamp by Colt Steele')],
        'guidance': _('Learn HTML, CSS, JS, and a backend framework like Flask or Django.')
    },
    'Artificial Intelligence': {
        'name': _('Artificial Intelligence'),
        'description': _('Simulation of human intelligence in machines.'),
        'universities': [
            {'name': _('IIT Delhi'), 'location': 'New Delhi', 'link': 'https://home.iitd.ac.in/'},
        ],
        'certifications': [_('Deep Learning Specialization by Andrew Ng'), _('NVIDIA DLI Certificate')],
        'guidance': _('Master linear algebra, calculus, Python, and ML frameworks like TensorFlow/PyTorch.')
    },
    'Creative Design': { 
        'name': _('Creative Design'),
        'description': _('A field encompassing visual arts, fashion, graphic design, and user experience (UX/UI).'),
        'universities': [
            {'name': _('NIFT (National Institute of Fashion Technology)'), 'location': 'Various', 'link': 'https://www.nift.ac.in/'},
            {'name': _('NID (National Institute of Design)'), 'location': 'Ahmedabad', 'link': 'https://www.nid.edu/'}
        ],
        'certifications': [_('Adobe Certified Professional'), _('UX Design Certificate')],
        'guidance': _('Develop a strong portfolio, master design software (like Adobe Suite), and study color theory.')

        },
        'literature': {
            'name': _('literature'),
            'description': _('Literature is the profound study and masterful application of human expression, transcending time and culture through the power of the written word. It is a field that cultivates not only the art of creative writing and narrative construction, but also the essential professional skills of critical thinking, rigorous analysis, and persuasive communication.'),
            'universities':[
                {'name': _('Jawaharlal Nehru University (JNU)'),'location':'New Delhi','link':'https://www.jnu.ac.in/'},
                {'name': _('University of Hyderabad (UoH)'), 'location':'Hyderabad','link':'https://uohyd.ac.in/'}
            ],
            'certifications': [_('Vskills Certified Content Writer'),_('Advanced Certification in Literary Theory and Criticism')],
            'guidance':_('Prioritize the creation of a diverse, professional portfolio through freelance projects, content contributions, and literary submissions, as demonstrable work is the most critical asset in any writing career.')

             },
             'Creative Design (Visual Art & Drawing)': {
    'name': _('Creative Design (Visual Art & Drawing)'),
    'description': _('Drawing is the fundamental discipline of visual communication, serving as the core skill for fields like illustration, animation, and concept design. This field focuses on refining observational skills and translating concepts into compelling visual forms across various artistic and commercial mediums.'),
    'universities': [
        {'name': _('Sir J. J. School of Art'), 'location': 'Mumbai', 'link': 'http://www.jjsoa.org/'},
        {'name': _('National Institute of Design (NID)'), 'location': 'Ahmedabad', 'link': 'https://www.nid.edu/'},
       {'name': _('Faculty of Fine Arts, MS University of Baroda'), 'location': 'Vadodara', 'link': 'https://www.msubaroda.ac.in/Faculty/FineArts'}
    ],
    'certifications': [
        _('Adobe Certified Professional: Illustrator'), 
        _('Advanced Diploma in Digital Illustration (e.g., MAAC/Arena)'),
        _('Foundation in Art and Design Diploma')
    ],
    'guidance': _('Develop a strong, diverse portfolio showcasing various drawing styles (life drawing, perspective, digital) and practice daily to refine observation skills and technical proficiency.')
},
'Vocal Music & Performance': { 
    'name': _('Vocal Music & Performance'),
    'description': _('Vocal Music is a performing art that involves rigorous training in classical techniques (Hindustani/Carnatic), contemporary vocal styling, composition, and professional stage presence for careers in film, recording, and education.'),
    'universities': [
        {'name': _('KM Music Conservatory'), 'location': 'Chennai', 'link': 'http://www.kmmc.in/'},
        {'name': _('Faculty of Performing Arts, BHU'), 'location': 'Varanasi', 'link': 'https://www.bhu.ac.in/fpa/'},
        {'name': _('Shankar Mahadevan Academy'), 'location': 'Online/Bengaluru', 'link': 'https://www.shankarmahadevanacademy.com/'}
    ],
    'certifications': [
        _('Prabhakar/Visharad in Hindustani Music (Prayag Sangeet Samiti)'), 
        _('Trinity College London: Vocal Grade Exams'),
        _('IndianRaga Certification (Carnatic/Hindustani Vocals)')
    ],
    'guidance': _('Master proper breath control, pitch, and vocal range through daily practice. Build an online presence and network actively with music producers to secure performance and recording opportunities.')
},
'Dance & Choreography': {
    'name': _('Dance & Choreography'),
    'description': _('Dance is a performing art that requires intense physical discipline, rhythmic mastery, and expressive communication. This field focuses on specialized training in various forms, performance technique, and choreography for stage, film, and digital media.'),
    'universities': [
        
        {'name': _('Indira Kala Sangit Vishwavidyalaya'), 'location': 'Khairagarh, CG', 'link': 'http://iksv.ac.in/'},
        
        {'name': _('Kalakshetra Foundation'), 'location': 'Chennai', 'link': 'https://www.kalakshetra.in/'},
       
        {'name': _('Shiamak Davar Institute of Performing Arts (SDIPA)'), 'location': 'Pan India', 'link': 'https://www.shiamakindiaonline.com/'}
    ],
    'certifications': [
        _('Alankar/Visharad in Classical Dance (Gandharva Mahavidyalaya)'),
        _('Diploma in Bharatanatyam (e.g., Kalakshetra)'),
        _('Professional Diploma in Choreography & Movement')
    ],
    'guidance': _('Maintain extreme physical fitness, focus on a core dance style, and continuously seek performance opportunities on stage and in professional music/video productions to build a public portfolio.')
},
'Sports & Physical Education': {
    'name': _('Sports & Physical Education'),
    'description': _('This field involves professional training in physical conditioning, sports science, coaching methodology, and sports management. It offers careers as professional athletes, coaches, fitness trainers, and sports administrators in a rapidly growing industry.'),
    'universities': [
       
        {'name': _('Lakshmibai National Institute of Physical Education (LNIPE)'), 'location': 'Gwalior', 'link': 'http://www.lnipe.edu.in/'},
       
        {'name': _('National Sports University (NSU)'), 'location': 'Imphal', 'link': 'https://nsu.ac.in/'},
        
        {'name': _('Tamil Nadu Physical Education and Sports University (TNPESU)'), 'location': 'Chennai', 'link': 'https://www.tnpesu.org/'}
    ],
    'certifications': [
        _('Certified Personal Trainer (CPT) - ACE/ACSM accredited'), 
        _('Advanced Certificate in Sports Coaching (ACSC)'),
        _('NIS Diploma in Coaching (Netaji Subhas National Institute of Sports)')
    ],
    'guidance': _('Combine formal B.P.Ed or B.Sc. Sports Science degrees with internationally recognized fitness/coaching certifications (like ACE or NSCA). Focus on specializing in one sport (e.g., cricket coaching, physiotherapy, data analysis) for higher pay.')
},
'Management & Entrepreneurship': {
    'name': _('Management & Entrepreneurship'),
    'description': _('This field focuses on developing critical business acumen, strategic thinking, financial management, and leadership skills necessary to launch new ventures or lead major corporate divisions.'),
    'universities': [
        # Top-ranked college for undergraduate business (BBA)
        {'name': _('Shaheed Sukhdev College of Business Studies (SSCBS)'), 'location': 'New Delhi', 'link': 'https://sscbs.du.ac.in/'},
        # Premier IIM for management and leadership (MBA is primary)
        {'name': _('Indian Institute of Management (IIM) Bangalore'), 'location': 'Bengaluru', 'link': 'https://www.iimb.ac.in/'},
        # Top private B-School known for excellent placements
        {'name': _('SVKM’s NMIMS School of Business Management'), 'location': 'Mumbai', 'link': 'https://www.nmims.edu/'}
    ],
    'certifications': [
        _('Professional Certificate in Product Management (ISB/Duke)'), 
        _('Certified Business Analyst Professional (CBAP)'),
        _('Executive Certification Program in Entrepreneurship Development (CIII/Skill India)')
    ],
    'guidance': _('Focus on mastering financial and strategic analysis. Seek mandatory internships and participate in case study competitions and start-up incubation programs to build practical leadership experience.')
},
'Handicrafts & Artisan Design': {
    'name': _('Handicrafts & Artisan Design'),
    'description': _('This field involves the mastery of traditional and contemporary craft techniques, including weaving, pottery, jewelry design, and textile art. It focuses on blending aesthetic quality with functional design for commercial markets and cultural preservation.'),
    'universities': [
        # Premier institute for crafts and applied design
        {'name': _('Indian Institute of Crafts & Design (IICD)'), 'location': 'Jaipur', 'link': 'http://www.iicd.ac.in/'},
        # Top institute for textile and handloom technology
        {'name': _('Indian Institute of Handloom Technology (IIHT)'), 'location': 'Varanasi/Salem', 'link': 'http://www.iihtsalem.edu.in/'},
        # Top Design School with Craft-based curriculum
        {'name': _('National Institute of Design (NID)'), 'location': 'Ahmedabad', 'link': 'https://www.nid.edu/'}
    ],
    'certifications': [
        _('Craftmark Certification (AIACA - Authenticity Seal)'), 
        _('Diploma in Handloom and Textile Technology (IIHT)'),
        _('Certificate in Traditional Indian Visual Art (IGNCA)')
    ],
    'guidance': _('Master specialized tools and traditional techniques. Combine artistic skill with business acumen by focusing on e-commerce, branding, and participating in national/international craft exhibitions to secure client commissions.')
},
'Culinary Arts & Hospitality': {
    'name': _('Culinary Arts & Hospitality'),
    'description': _('This field involves the art and science of food preparation, kitchen management, international cuisine, and food service. It leads to careers as professional chefs, pastry chefs, food stylists, and hospitality entrepreneurs.'),
    'universities': [
        # India's first professional culinary training institute
        {'name': _('Culinary Academy of India (CAI)'), 'location': 'Hyderabad', 'link': 'https://www.iactchefacademy.com/'},
        # Premier institute under Ministry of Tourism, Govt. of India
        {'name': _('Indian Culinary Institute (ICI)'), 'location': 'Noida/Tirupati', 'link': 'https://indianculinaryinstitute.com/'},
        # Leading institute for hotel management and culinary arts
        {'name': _('Welcomgroup Graduate School of Hotel Administration (WGSHA)'), 'location': 'Manipal', 'link': 'https://manipal.edu/wgsha.html'}
    ],
    'certifications': [
        _('Diploma in Culinary Arts (City & Guilds, London accredited)'),
        _('Commis Chef Certificate (World Association of Chefs Societies - WACS)'),
        _('Diploma in Food Production (IHM/NCHMCT affiliated)')
    ],
    'guidance': _('Master knife skills and food safety protocols first. Prioritize securing mandatory industrial training/internships (6 months) in 5-star kitchens to gain rapid real-world experience and strong industry connections.')
},
'Garment Technology & Couture (Stitching)': {
    'name': _('Garment Technology & Couture (Stitching)'),
    'description': _('This field involves the technical expertise of pattern making, garment construction, tailoring, and advanced sewing techniques for mass production and custom couture. It is ideal for entrepreneurs, master tailors, and fashion technologists.'),
    'universities': [
        # Premier government institute focusing on textile and garment tech
        {'name': _('National Institute of Fashion Technology (NIFT)'), 'location': 'Various Campuses', 'link': 'https://www.nift.ac.in/'},
        # Known for vocational and specialized diplomas in garment tech
        {'name': _('JD Institute of Fashion Technology'), 'location': 'Pan India', 'link': 'https://jdinstitute.ac.in/'},
        # University known for degrees in Fashion/Apparel Production
        {'name': _('SNDT Women’s University (Department of Textile and Apparel)'), 'location': 'Mumbai', 'link': 'https://sndt.ac.in/'}
    ],
    'certifications': [
        _('Certificate in Pattern Making Technology (JD Institute/Vocational)'), 
        _('Advanced Diploma in Apparel Manufacturing Technology (ATDC)'),
        _('Certified Industrial Sewing Machine Operator (Skill India/NSDC)')
    ],
    'guidance': _('Master digital pattern drafting (CAD) and industrial sewing machine operation. Specialize in a high-demand niche (e.g., bridal wear, men’s bespoke tailoring) and focus on building a strong, local business brand emphasizing fit and quality.')
},
'Logistics & Commercial Transport': {
    'name': _('Logistics & Commercial Transport'),
    'description': _('This field prepares individuals for essential roles in India’s massive transportation and supply chain sector, focusing on professional driving, heavy vehicle operation, route management, and logistics administration.'),
    'universities': [
        # Government-approved training for commercial vehicle licensing
        {'name': _('RTO-Certified Motor Driving Schools'), 'location': 'Pan India', 'link': 'https://parivahan.gov.in/parivahan/'},
        # Academic institute for logistics and supply chain diplomas
        {'name': _('Indian Institute of Logistics (IIL)'), 'location': 'Chennai', 'link': 'https://iil.edu.in/'},
        # Vocational training focus for heavy vehicles and mechanics
        {'name': _('Industrial Training Institutes (ITIs) - MMV Trade'), 'location': 'Various States', 'link': 'https://dgt.gov.in/'}
    ],
    'certifications': [
        # Mandatory license for commercial roles
        _('Commercial Driving Licence (CDL) - HMV/HTV Endorsement'), 
        # Vocational trade certificate for mechanics and diagnosis
        _('National Trade Certificate (NTC) in Mechanic Motor Vehicle (MMV)'),
        # Diploma for management/office roles in the sector
        _('Diploma in Transport & Logistics Management (DTM)')
    ],
    'guidance': _('The foundation is the Commercial Driving Licence (CDL). Gain proficiency through mandatory RTO-approved training, focus on navigation and vehicle maintenance skills, and obtain specialized endorsements for hazardous materials or heavy vehicles.')
}


             
     
}

      


skill_to_field = {
    # --- FIX 1: Allow searching by the field name itself ---
    'Data Science': 'Data Science',
    'Communication': 'Strategic Communication & Advocacy',
    'Web Development': 'Web Development',
    'Artificial Intelligence': 'Artificial Intelligence',
    # --------------------------------------------------------
    'Data Analysis': 'Data Science',
    'Problem Solving': 'Data Science',
    'Leadership': 'Data Science',
    'Teamwork': 'Communication',
    'Critical Thinking': 'Communication',
    'Creativity': 'Creative Design',
    'Writing': 'literature',
    'Design': 'Creative Design', 
    'Research': 'Artificial Intelligence',
    'Organization': 'Artificial Intelligence',
    'Attention to Detail': 'Artificial Intelligence',
    'Drawing':'Creative Design (Visual Art & Drawing)',
    'Singing':'Vocal Music & Performance',
    'Dancing':'Dance & Choreography',
    'Sports':'Sports & Physical Education',
    'Management&Entrepreneurship':'Management&Entrepreneurship',
    'Handicrafts & Artisan Design':'Handicrafts & Artisan Design',
    'Cooking':'Culinary Arts & Hospitality',
    'Stitching':'Garment Technology & Couture (Stitching)',
    'Driving':'Logistics & Commercial Transport',
    'craft':'Handicrafts & Artisan Design',
    


    
}

# --- DATABASE INITIALIZATION FUNCTIONS ---

def prepare_field_data(field_db_model):
    """Converts a Field database model object into a dictionary suitable for rendering,
    parsing JSON fields back into Python lists/dictionaries."""
    if not field_db_model:
        return None
        
    field_dict = {
        'name': field_db_model.name,
        'description': field_db_model.description,
        'guidance': field_db_model.guidance,
        # Safely parse JSON strings back to Python objects
        'universities': json.loads(field_db_model.universities) if field_db_model.universities else [],
        'certifications': json.loads(field_db_model.certifications) if field_db_model.certifications else []
    }
    return field_dict

def populate_fields():
    """Populates the Field table with initial data if it's currently empty or missing the new Creative Design field."""
    # The fix is to connect to the engine before checking for the table.
    with db.engine.connect() as connection: 
        # Check if the Field table exists
        if not db.engine.dialect.has_table(connection, 'field'):
            # If the table doesn't exist, it means db.create_all() failed 
            # or hasn't run yet, so we should skip population to avoid errors.
            print("Field table does not exist. Skipping population.")
            return

        # Check if all expected fields are present in the database
        expected_field_names = set(field_data.keys())
        existing_fields = set([f[0] for f in db.session.query(Field.name).all()])
        fields_to_add = expected_field_names - existing_fields
        
        if not fields_to_add:
            print("All expected fields already exist, skipping population.")
            return

        print(f"Populating missing fields: {fields_to_add}...")
        try:
            for key in fields_to_add:
                data = field_data[key]
                # Convert complex data structures to JSON strings for storage in db.Text
                universities_json = json.dumps(data['universities'])
                certifications_json = json.dumps(data['certifications'])

                new_field = Field(
                    name=data['name'],
                    description=data['description'],
                    universities=universities_json,
                    certifications=certifications_json,
                    guidance=data['guidance']
                )
                db.session.add(new_field)
            db.session.commit()
            print("Missing fields populated successfully.")
        except Exception as e:
            db.session.rollback()
            print(f"Error populating fields: {e}")

def wait_for_db(max_retries=5):
    """Waits for the database connection and tables to be ready."""
    with app.app_context():
        for i in range(max_retries):
            try:
                # Simple query to check if the 'User' table exists and is accessible
                User.query.limit(1).all()
                return True
            except OperationalError:
                print(f"Waiting for database... attempt {i+1}")
                time.sleep(0.5)
            except Exception as e:
                print(f"DB Error: {e}")
                return False
        return False

# --- USER & LANGUAGE LOADERS ---
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def get_locale():
    return request.accept_languages.best_match(['en', 'hi', 'fr', 'es'])

babel.init_app(app, locale_selector=get_locale)

# --- DATABASE STARTUP HOOK (Keeping this for general robustness) ---
@app.before_request
def ensure_db_session():
    if not hasattr(g, 'db_session_ready'):
        g.db_session_ready = True 

# --- ROUTES ---
@app.route('/')
def index():
    wait_for_db() 
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    wait_for_db()
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('home'))
        else:
            flash(_('Invalid email or password.'), 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    wait_for_db()
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        role = request.form.get('role')
        password = request.form.get('password')

        if User.query.filter_by(email=email).first():
            flash(_('That email address is already registered. Please log in.'), 'error')
            return redirect(url_for('register'))
        
        new_user = User(name=name, email=email, role=role if role else 'User')
        new_user.set_password(password) 

        try:
            db.session.add(new_user)
            db.session.commit()
            flash(_('Account successfully created! You can now log in.'), 'success')
            return redirect(url_for('login'))
        except IntegrityError:
            db.session.rollback()
            flash(_('Registration failed due to a database error (Email already used).'), 'error')
            return redirect(url_for('register'))
        except Exception as e:
            db.session.rollback()
            print(f"Unexpected Registration Error: {e}")
            flash(_('An unexpected error occurred.'), 'error')
            return redirect(url_for('register'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/home')
@login_required
def home():
    return render_template('home.html')

@app.route('/assessment_quiz')
@login_required
def assessment_quiz():
    return render_template('assessment_quiz.html', questions=QUIZ_QUESTIONS)

@app.route('/assessment_results', methods=['POST'])
@login_required
def assessment_results():
    total_score = 0
    num_questions = len(QUIZ_QUESTIONS)
    for i in range(1, num_questions + 1):
        score = request.form.get(f'q{i}')
        if score:
            total_score += int(score)
            
    # Map total score to skills
    if total_score >= 40:
        assessed_skills = 'Data Analysis, Problem Solving, Leadership'
    elif total_score >= 30:
        assessed_skills = 'Communication, Teamwork, Critical Thinking'
    elif total_score >= 20:
        assessed_skills = 'Creativity, Writing, Design'
    else:
        assessed_skills = 'Research, Organization, Attention to Detail'
        
    session['assessed_skills'] = assessed_skills
    return redirect(url_for('fields_of_study_quiz'))

@app.route('/fields_of_study_quiz')
@login_required
def fields_of_study_quiz():
    user_skills = session.pop('assessed_skills', None)
    if not user_skills:
        flash(_('Please take the assessment test first.'), 'warning')
        return redirect(url_for('home'))
        
    # Filter fields based on skills
    user_skills_list = [skill.strip() for skill in user_skills.split(',')]
    relevant_field_names = set()
    
    for skill in user_skills_list:
        field_name = skill_to_field.get(skill)
        if field_name:
            relevant_field_names.add(field_name)
            
    # Fetch relevant fields from the database
    relevant_fields_db = Field.query.filter(Field.name.in_(relevant_field_names)).all()
    
    # Process the database results
    relevant_fields = [prepare_field_data(field) for field in relevant_fields_db]

    # If no matching fields were found, show an empty result set (do not show all)
    if not relevant_fields:
        flash(_('No matching fields found for your skills.'), 'info')
        # Return an empty list for fields
        return render_template('fields_of_study.html', fields=[])
                
    flash(_('Based on your assessment, your top skills are: %(skills)s', skills=user_skills), 'success')
    return render_template('fields_of_study.html', fields=relevant_fields)

@app.route('/fields_of_study', methods=['GET', 'POST'])
@login_required
def fields_of_study():
    if request.method == 'POST':
        user_skills = request.form.get('skills')
        if not user_skills:
            flash(_('Please enter at least one skill.'), 'warning')
            # Fetch all fields to show default options when search is empty
            all_fields_db = Field.query.all()
            all_fields = [prepare_field_data(field) for field in all_fields_db]
            return render_template('fields_of_study.html', fields=all_fields)
            
        # Convert user input to a list of skills, then map each to a field name
        user_skills_list = [skill.strip() for skill in user_skills.split(',')]
        relevant_field_names = set()
        
        for skill in user_skills_list:
            # Look up the field name, converting to Title case for matching if needed
            mapped_field = skill_to_field.get(skill)
            if not mapped_field:
                # Try matching regardless of case for better search experience
                mapped_field = skill_to_field.get(skill.title())
            if mapped_field:
                relevant_field_names.add(mapped_field)
                
        # --- FIX 2: Better Messaging for No Results ---
        if not relevant_field_names:
            flash(_('No matching fields found for your skills.'), 'info')
            relevant_fields = [] # Send empty list
        else:
            # Fetch fields from the database based on relevant names
            relevant_fields_db = Field.query.filter(Field.name.in_(relevant_field_names)).all()
            # Process the database results
            relevant_fields = [prepare_field_data(field) for field in relevant_fields_db]
            
        flash(_('Results based on your skills: %(skills)s', skills=user_skills), 'success')
        # This will now only show relevant_fields, which is empty if no match found
        return render_template('fields_of_study.html', fields=relevant_fields)
        
    # GET request: show all fields (default behavior if not searching)
    all_fields_db = Field.query.all()
    all_fields = [prepare_field_data(field) for field in all_fields_db]
    return render_template('fields_of_study.html', fields=all_fields)

@app.route('/field/<field_name>')
@login_required
def field_detail(field_name):
    # Fetch the field from the database
    field_db = Field.query.filter_by(name=field_name).first()
    
    # Process the database result
    field = prepare_field_data(field_db)
    
    if not field:
        flash(_('Field not found.'), 'error')
        return redirect(url_for('home'))
    return render_template('field_detail.html', field=field)

if __name__ == '__main__':
    with app.app_context():
        # 1. Create all tables defined in models (User, Field)
        print("Initializing database...")
        db.create_all()
        print("Database tables ensured.")
        
        # 2. Populate the Field table with initial data
        # NOTE: If you are seeing duplicate entries, delete career_advisor.db before running again.
        populate_fields()
        

    app.run(debug=True)
