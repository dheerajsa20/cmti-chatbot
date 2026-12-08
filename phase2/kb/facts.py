"""CMTI facts, converted from ../../knowledge/knowledge.md (the Phase 1 knowledge file).

Each fact is a tuple: (predicate, arg1, arg2, ...).
  - Constants are lower-case strings with underscores, e.g. 'cacm', 'site_execution'.
  - Numbers are ints, so rules can compare them with builtins such as ('ge', '?y', 3).
  - Variables never appear in facts; they start with '?' and appear only in rules and queries.

CHECK EVERY FACT against knowledge.md before submitting (the assignment requires it).
Facts about the person chatting are NOT here: the dialogue adds them at run time,
always with the constant 'user', e.g. ('qualification', 'user', 'diploma'), ('experience', 'user', 1).

Display names for constants are in NAMES at the bottom; the bot uses them when it prints answers.
"""

FACTS = [
    # ---------------------------------------------------------------- About CMTI
    ('institute', 'cmti'),
    ('founded_in', 'cmti', 2018),
    ('founder', 'cmti', 'ashok_kumar'),
    ('mentor', 'cmti', 'v_suresh'),
    ('ceo', 'cmti', 'ashok_kumar'),
    ('co_founder', 'cmti', 'deepasree'),
    ('head_of_operations', 'cmti', 'deepasree'),
    ('corporate_training_partner', 'cmti', 'sachin_amarnath'),
    ('quality_leader', 'cmti', 'manish_dave'),
    ('partner_colleges_count', 'cmti', 100),       # 100+
    ('engineers_placed_count', 'cmti', 5000),      # 5,000+
    ('hiring_companies_count', 'cmti', 300),       # 300+
    ('trainers_count', 'cmti', 50),                # 50+, mostly former L&T
    ('delivery_format', 'cmti', 'offline'),
    ('delivery_format', 'cmti', 'online'),
    ('delivery_format', 'cmti', 'hybrid'),
    ('trained', 'cmti', 'isro'),
    ('trained', 'cmti', 'towell_group'),

    # ---------------------------------------------------------------- Courses
    ('course', 'cacm'),
    ('course', 'idm'),
    ('offered_by', 'cacm', 'cmti'),
    ('offered_by', 'idm', 'idmti'),
    ('founded_by', 'idmti', 'ashok_kumar'),

    ('duration_months', 'cacm', 3),
    ('duration_months', 'idm', 3),

    ('mode', 'cacm', 'offline'), ('mode', 'cacm', 'online'), ('mode', 'cacm', 'hybrid'),
    ('mode', 'idm', 'offline'), ('mode', 'idm', 'online'), ('mode', 'idm', 'hybrid'),

    # Eligibility, as published: diploma / graduate / postgraduate, freshers or 1-2 years' experience.
    ('accepts_qualification', 'cacm', 'diploma'),
    ('accepts_qualification', 'cacm', 'graduate'),
    ('accepts_qualification', 'cacm', 'postgraduate'),
    ('accepts_qualification', 'idm', 'diploma'),
    ('accepts_qualification', 'idm', 'graduate'),
    ('accepts_qualification', 'idm', 'postgraduate'),
    ('max_experience_years', 'cacm', 2),
    ('max_experience_years', 'idm', 2),

    ('teaches_software', 'cacm', 'autocad'),
    ('teaches_software', 'cacm', 'sketchup'),
    ('teaches_software', 'cacm', 'bim'),
    ('teaches_software', 'idm', 'autocad'),
    ('teaches_software', 'idm', 'sketchup'),
    ('teaches_software', 'idm', 'bim'),         # "introduction to BIM"

    # What each course is about (used to match a user's interest).
    ('course_area', 'cacm', 'site_execution'),
    ('course_area', 'cacm', 'estimation'),       # BOQ, BBS, rate analysis
    ('course_area', 'cacm', 'quality_safety'),
    ('course_area', 'cacm', 'drawings'),
    ('course_area', 'cacm', 'entrepreneurship'),
    ('course_area', 'idm', 'interior_design'),
    ('course_area', 'idm', 'modular'),
    ('course_area', 'idm', 'drawings'),
    ('course_area', 'idm', 'estimation'),        # quantities, costing, cut lists

    ('includes', 'cacm', 'site_visits'),
    ('includes', 'cacm', 'hands_on_exercises'),
    ('includes', 'idm', 'field_visits'),         # modular factories, showrooms, interior sites
    ('includes', 'idm', 'hands_on_exercises'),
    ('includes', 'idm', 'software_training'),

    ('alumni_hired_by', 'idm', 'homelane'),
    ('alumni_hired_by', 'idm', 'designcafe'),
    ('alumni_hired_by', 'idm', 'bonito_designs'),
    ('alumni_hired_by', 'idm', 'purva_streaks'),

    # Other Finishing School programmes
    ('finishing_school_programme', 'internships'),
    ('finishing_school_programme', 'construction_software_courses'),
    ('finishing_school_programme', 'bim_design_software'),

    # Not published: the bot must send the user to the office for these.
    ('not_published', 'fees'),
    ('not_published', 'batch_dates'),
    ('not_published', 'class_timings'),
    ('not_published', 'seat_availability'),

    # ---------------------------------------------------------------- Corporate training
    # Capability Development Programme for staff, by career stage.
    ('staff_programme', 'det'),                  # Diploma Engineer Trainee (freshers)
    ('staff_programme', 'get'),                  # Graduate Engineer Trainee (freshers)
    ('staff_programme', 'middle_management_workshop'),
    ('staff_programme', 'senior_manager_workshop'),
    ('programme_for_qualification', 'det', 'diploma'),
    ('programme_for_qualification', 'get', 'graduate'),
    ('min_experience_years', 'middle_management_workshop', 3),
    ('max_experience_years', 'middle_management_workshop', 15),
    ('min_experience_years', 'senior_manager_workshop', 15),
    ('workshop_days', 'middle_management_workshop', 2),
    ('get_programme_years_delivered', 'cmti', 9),

    ('training_topic', 'construction_management'),
    ('training_topic', 'project_management'),
    ('training_topic', 'quality_management'),
    ('training_topic', 'safety_management'),
    ('training_topic', 'mepf'),
    ('training_topic', 'ai_in_construction'),
    ('training_topic', 'real_estate_for_non_real_estate'),
    ('training_topic', 'finance_for_non_finance'),
    ('training_topic', 'crm'),
    ('training_topic', 'rera_and_nbc'),
    ('training_topic', 'green_buildings_esg'),
    ('training_topic', 'qms_iso_9001'),

    ('workmen_trade', 'formwork_scaffolding'),
    ('workmen_trade', 'masonry'),
    ('workmen_trade', 'bar_bending'),
    ('workmen_trade', 'plumbing'),
    ('workmen_trade', 'waterproofing_finishing'),
    ('certification_available', 'formwork_scaffolding'),

    ('corporate_service', 'technical_capability_development'),
    ('corporate_service', 'content_development'),
    ('corporate_service', 'employee_assessment'),
    ('corporate_service', 'hiring_support'),

    ('client', 'dlf'), ('client', 'godrej_properties'), ('client', 'hines'), ('client', 'isro'),
    ('client', 'lt_ipm'), ('client', 'larsen_toubro'), ('client', 'm3m'), ('client', 'prestige_group'),
    ('client', 'sattva_group'), ('client', 'signature_global'), ('client', 'tata_projects'),
    ('client', 'adarsh_group'), ('client', 'birla_estates'), ('client', 'shapoorji_pallonji'),
    ('client', 'piramal_realty'), ('client', 'kec_international'),

    # ---------------------------------------------------------------- College MoUs
    ('mou_benefit_student', 'placement_support'),
    ('mou_benefit_student', 'internships'),
    ('mou_benefit_student', 'competitive_exam_preparation'),
    ('mou_benefit_student', 'on_campus_software_training'),
    ('mou_benefit_student', 'free_career_readiness_courses'),
    ('mou_benefit_college', 'curriculum_development'),
    ('mou_benefit_college', 'faculty_training'),
    ('mou_benefit_college', 'campus_green_audits'),
    ('mou_benefit_college', 'nba_accreditation_support'),

    ('partner_college', 'bmsit'), ('partner_college', 'presidency_university'),
    ('partner_college', 'sharnbasava_university'), ('partner_college', 'kpriet'),
    ('partner_college', 'karunya'), ('partner_college', 'sona_college'),
    ('partner_college', 'rgm_nandyal'), ('partner_college', 'gurunanak_dev_bidar'),
    ('partner_college', 'bgsit'), ('partner_college', 'gprec'), ('partner_college', 'nmit'),

    # ---------------------------------------------------------------- E-learning and webinars
    ('elearning_platform', 'civil_engg_connect'),
    ('course_count', 'civil_engg_connect', 80),  # 80+
    ('self_paced', 'civil_engg_connect'),
    ('has_mock_tests', 'civil_engg_connect'),
    ('gives_certificate', 'civil_engg_connect', 'e_certificate'),
    ('url', 'civil_engg_connect', 'https://elearn.cmti.co.in/'),
    ('url', 'android_app', 'https://play.google.com/store/apps/details?id=com.learn.cmti'),

    ('webinar_day', 'webinar', 'saturday'),
    ('webinar_time', 'webinar', '7:00 PM IST'),
    ('free', 'webinar'),
    ('gives_certificate', 'webinar', 'certificate_of_participation'),

    # ---------------------------------------------------------------- Recognition
    ('award', 'cmti', 'best_skill_development_award', 2025),
    ('certificate', 'cmti', 'towell_appreciation_certificate'),
    ('member_of', 'cmti', 'acce'),
    ('member_of', 'cmti', 'ici'),
    ('member_of', 'cmti', 'ipa'),
    ('member_of', 'cmti', 'igbc'),

    # ---------------------------------------------------------------- Contact
    ('phone', 'cmti', '8884422480'),
    ('phone', 'cmti', '8884422179'),
    ('whatsapp', 'cmti', '8884422179'),
    ('email', 'cmti', 'cmtioffice@cmti.co.in'),
    ('address', 'cmti', '4th Floor, 177/1, 7th B Main Road, above Menaka Cards, near NMKRV Women\'s College, '
                        'Jayanagar 3rd Block, Bengaluru 560011'),
    ('reply_within_working_days', 'cmti', 1),
]


# Human-readable names, used only when printing answers.
NAMES = {
    'cmti': 'CMTI', 'idmti': 'IDMTI',
    'cacm': 'Advanced Construction Management (CACM)', 'idm': 'Interior Design & Management (IDM)',
    'ashok_kumar': 'Er. S. G. Ashok Kumar, PMP', 'v_suresh': 'Er. V. Suresh (former CMD, HUDCO)',
    'deepasree': 'Er. S. K. Deepasree', 'sachin_amarnath': 'Er. Sachin Amarnath', 'manish_dave': 'Mr. Manish Dave',
    'isro': 'ISRO', 'towell_group': 'Towell Group (Manchester, UK)',
    'autocad': 'AutoCAD', 'sketchup': 'SketchUp', 'bim': 'BIM tools',
    'site_execution': 'site execution', 'estimation': 'quantity estimation and costing',
    'quality_safety': 'site quality and safety', 'drawings': 'drawings and specifications',
    'entrepreneurship': 'construction entrepreneurship', 'interior_design': 'interior design',
    'modular': 'modular interiors',
    'site_visits': 'construction site visits', 'hands_on_exercises': 'hands-on exercises',
    'field_visits': 'field visits to modular factories, showrooms and interior sites',
    'software_training': 'software training',
    'homelane': 'HomeLane', 'designcafe': 'DesignCafe', 'bonito_designs': 'Bonito Designs', 'purva_streaks': 'Purva Streaks',
    'internships': 'internships', 'construction_software_courses': 'construction software courses',
    'bim_design_software': 'BIM design software',
    'fees': 'course fees', 'batch_dates': 'batch start dates', 'class_timings': 'class timings',
    'seat_availability': 'seat availability',
    'det': 'Diploma Engineer Trainee (DET) programme', 'get': 'Graduate Engineer Trainee (GET) programme',
    'middle_management_workshop': 'two-day workshop for middle management (3 to 15 years)',
    'senior_manager_workshop': 'workshops for construction and project managers (15+ years)',
    'construction_management': 'Construction Management', 'project_management': 'Project Management',
    'quality_management': 'Quality Management', 'safety_management': 'Safety Management',
    'mepf': 'MEPF (mechanical, electrical, plumbing, firefighting)', 'ai_in_construction': 'AI in Construction',
    'real_estate_for_non_real_estate': 'Real Estate for non-real-estate professionals',
    'finance_for_non_finance': 'Finance for non-finance professionals', 'crm': 'Customer Relationship Management',
    'rera_and_nbc': 'RERA and National Building Code', 'green_buildings_esg': 'Green Buildings, Sustainability and ESG',
    'qms_iso_9001': 'Quality Management Systems (ISO 9001)',
    'formwork_scaffolding': 'formwork and scaffolding', 'masonry': 'masonry', 'bar_bending': 'bar bending',
    'plumbing': 'plumbing', 'waterproofing_finishing': 'waterproofing and finishing works',
    'technical_capability_development': 'customised technical training', 'content_development': 'SOP and training content development',
    'employee_assessment': 'employee assessment', 'hiring_support': 'campus hiring support',
    'dlf': 'DLF', 'godrej_properties': 'Godrej Properties', 'hines': 'Hines', 'lt_ipm': 'L&T Institute of Project Management',
    'larsen_toubro': 'Larsen & Toubro', 'm3m': 'M3M', 'prestige_group': 'Prestige Group', 'sattva_group': 'Sattva Group',
    'signature_global': 'Signature Global', 'tata_projects': 'Tata Projects', 'adarsh_group': 'Adarsh Group',
    'birla_estates': 'Birla Estates', 'shapoorji_pallonji': 'Shapoorji Pallonji', 'piramal_realty': 'Piramal Realty',
    'kec_international': 'KEC International',
    'placement_support': 'placement support and campus interviews', 'competitive_exam_preparation': 'competitive exam preparation',
    'on_campus_software_training': 'on-campus software training (CAD, BIM, planning, estimation)',
    'free_career_readiness_courses': 'free technical and career-readiness courses',
    'curriculum_development': 'curriculum development input', 'faculty_training': 'practical and faculty training',
    'campus_green_audits': 'campus green audits', 'nba_accreditation_support': 'industry participation in NBA accreditation visits',
    'bmsit': 'BMSIT', 'presidency_university': 'Presidency University', 'sharnbasava_university': 'Sharnbasava University',
    'kpriet': 'KPRIET', 'karunya': 'Karunya', 'sona_college': 'Sona College', 'rgm_nandyal': 'RGM Nandyal',
    'gurunanak_dev_bidar': 'Gurunanak Dev (Bidar)', 'bgsit': 'BGSIT', 'gprec': 'G. Pulla Reddy Engineering College',
    'nmit': 'Nitte Meenakshi Institute of Technology',
    'civil_engg_connect': 'CMTI Civil Engg Connect', 'android_app': 'the CMTI Android app',
    'e_certificate': 'e-certificates', 'certificate_of_participation': 'a certificate of participation',
    'saturday': 'Saturday', 'webinar': 'webinars',
    'best_skill_development_award': 'Best Skill Development Award (ISDA Infracon 2025, New Delhi)',
    'towell_appreciation_certificate': 'Appreciation Certificate from the Towell Group Chairman (programme for Omani officials, Manchester)',
    'acce': 'Association of Consulting Civil Engineers (ACCE)', 'ici': 'Indian Concrete Institute (ICI)',
    'ipa': 'Indian Plumbing Association (IPA)', 'igbc': 'Indian Green Building Council (IGBC)',
    'diploma': 'diploma', 'graduate': 'graduate', 'postgraduate': 'postgraduate', 'user': 'you',
}


def name(value):
    """Readable form of a constant: NAMES entry, else the value with underscores as spaces."""
    if isinstance(value, str):
        return NAMES.get(value, value.replace('_', ' '))
    return str(value)
