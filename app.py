from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vaccination.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database Models
class Country(db.Model):
    __tablename__ = 'countries'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    region = db.Column(db.String(50))
    economic_status = db.Column(db.String(50))
    population = db.Column(db.Integer)
    
    # Relationships
    vaccination_data = db.relationship('VaccinationData', backref='country', lazy=True)
    infection_data = db.relationship('InfectionData', backref='country', lazy=True)

class VaccinationData(db.Model):
    __tablename__ = 'vaccination_data'
    id = db.Column(db.Integer, primary_key=True)
    country_id = db.Column(db.Integer, db.ForeignKey('countries.id'), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    antigen = db.Column(db.String(50), nullable=False)
    doses_administered = db.Column(db.Integer)
    target_doses = db.Column(db.Integer)
    vaccination_rate = db.Column(db.Float)  # Percentage

class InfectionData(db.Model):
    __tablename__ = 'infection_data'
    id = db.Column(db.Integer, primary_key=True)
    country_id = db.Column(db.Integer, db.ForeignKey('countries.id'), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    disease = db.Column(db.String(50), nullable=False)
    cases = db.Column(db.Integer)
    cases_per_100k = db.Column(db.Float)

class Persona(db.Model):
    __tablename__ = 'personas'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    target_audience = db.Column(db.String(100))

class TeamMember(db.Model):
    __tablename__ = 'team_members'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    student_number = db.Column(db.String(20), nullable=False)
    role = db.Column(db.String(100))

# Routes
@app.route('/')
def landing_page():
    # Get some basic stats for the landing page
    total_countries = Country.query.count()
    total_vaccinations = db.session.query(db.func.sum(VaccinationData.doses_administered)).scalar() or 0
    total_cases = db.session.query(db.func.sum(InfectionData.cases)).scalar() or 0
    diseases = db.session.query(InfectionData.disease).distinct().all()
    disease_list = [d[0] for d in diseases]
    
    return render_template('landing.html', 
                         total_countries=total_countries,
                         total_vaccinations=total_vaccinations,
                         total_cases=total_cases,
                         disease_list=disease_list)

@app.route('/mission')
def mission_statement():
    # Get personas and team members from database
    personas = Persona.query.all()
    team_members = TeamMember.query.all()
    
    return render_template('mission.html', 
                         personas=personas,
                         team_members=team_members)

@app.route('/vaccination-rates')
def vaccination_rates():
    # Get filter options
    countries = Country.query.with_entities(Country.name).distinct().all()
    regions = Country.query.with_entities(Country.region).distinct().all()
    years = VaccinationData.query.with_entities(VaccinationData.year).distinct().order_by(VaccinationData.year).all()
    antigens = VaccinationData.query.with_entities(VaccinationData.antigen).distinct().all()
    
    # Get filter parameters from request
    selected_country = request.args.get('country')
    selected_region = request.args.get('region')
    selected_year = request.args.get('year', type=int)
    selected_antigen = request.args.get('antigen')
    
    # Build query
    query = VaccinationData.query.join(Country)
    
    if selected_country:
        query = query.filter(Country.name == selected_country)
    if selected_region:
        query = query.filter(Country.region == selected_region)
    if selected_year:
        query = query.filter(VaccinationData.year == selected_year)
    if selected_antigen:
        query = query.filter(VaccinationData.antigen == selected_antigen)
    
    # Calculate vaccination rate percentage and herd immunity
    results = query.all()
    vaccination_results = []
    for record in results:
        rate = (record.doses_administered / record.target_doses * 100) if record.target_doses > 0 else 0
        herd_immunity = "Achieved" if rate >= 90 else "Not Achieved"
        vaccination_results.append({
            'country': record.country.name,
            'region': record.country.region,
            'year': record.year,
            'antigen': record.antigen,
            'doses_administered': record.doses_administered,
            'target_doses': record.target_doses,
            'vaccination_rate': round(rate, 2),
            'herd_immunity': herd_immunity
        })
    
    # Summary by region for table 2
    region_summary = {}
    for record in results:
        region = record.country.region
        if region not in region_summary:
            region_summary[region] = {'total': 0, 'met_target': 0}
        region_summary[region]['total'] += 1
        rate = (record.doses_administered / record.target_doses * 100) if record.target_doses > 0 else 0
        if rate >= 90:
            region_summary[region]['met_target'] += 1
    
    summary_results = []
    for region, data in region_summary.items():
        summary_results.append({
            'antigen': selected_antigen or 'All',
            'year': selected_year or 'All',
            'countries_met_target': data['met_target'],
            'region': region
        })
    
    return render_template('vaccination_rates.html',
                         countries=[c[0] for c in countries],
                         regions=[r[0] for r in regions],
                         years=[y[0] for y in years],
                         antigens=[a[0] for a in antigens],
                         selected_country=selected_country,
                         selected_region=selected_region,
                         selected_year=selected_year,
                         selected_antigen=selected_antigen,
                         vaccination_results=vaccination_results,
                         summary_results=summary_results)

@app.route('/infection-data')
def infection_data():
    # Get filter options
    economic_statuses = Country.query.with_entities(Country.economic_status).distinct().all()
    diseases = InfectionData.query.with_entities(InfectionData.disease).distinct().all()
    years = InfectionData.query.with_entities(InfectionData.year).distinct().order_by(InfectionData.year).all()
    
    # Get filter parameters from request
    selected_economic_status = request.args.get('economic_status')
    selected_disease = request.args.get('disease')
    selected_year = request.args.get('year', type=int)
    
    # Build query
    query = InfectionData.query.join(Country)
    
    if selected_economic_status:
        query = query.filter(Country.economic_status == selected_economic_status)
    if selected_disease:
        query = query.filter(InfectionData.disease == selected_disease)
    if selected_year:
        query = query.filter(InfectionData.year == selected_year)
    
    results = query.all()
    infection_results = []
    for record in results:
        infection_results.append({
            'country': record.country.name,
            'disease': record.disease,
            'economic_status': record.country.economic_status,
            'year': record.year,
            'cases': record.cases,
            'cases_per_100k': record.cases_per_100k
        })
    
    return render_template('infection_data.html',
                         economic_statuses=[e[0] for e in economic_statuses],
                         diseases=[d[0] for d in diseases],
                         years=[y[0] for y in years],
                         selected_economic_status=selected_economic_status,
                         selected_disease=selected_disease,
                         selected_year=selected_year,
                         infection_results=infection_results)

@app.route('/improvement')
def improvement():
    # Get options for dropdowns
    antigens = VaccinationData.query.with_entities(VaccinationData.antigen).distinct().all()
    years = VaccinationData.query.with_entities(VaccinationData.year).distinct().order_by(VaccinationData.year).all()
    
    # Get parameters
    start_year = request.args.get('start_year', type=int)
    end_year = request.args.get('end_year', type=int)
    antigen = request.args.get('antigen')
    limit = request.args.get('limit', type=int, default=10)
    
    results = []
    if start_year and end_year and antigen:
        # SQL query to find countries with biggest improvement in vaccination rates
        # We'll calculate the rate for each year and find the difference
        subquery_start = db.session.query(
            VaccinationData.country_id,
            (VaccinationData.doses_administered * 100.0 / VaccinationData.target_doses).label('start_rate')
        ).filter(
            VaccinationData.year == start_year,
            VaccinationData.antigen == antigen,
            VaccinationData.target_doses > 0
        ).subquery()
        
        subquery_end = db.session.query(
            VaccinationData.country_id,
            (VaccinationData.doses_administered * 100.0 / VaccinationData.target_doses).label('end_rate')
        ).filter(
            VaccinationData.year == end_year,
            VaccinationData.antigen == antigen,
            VaccinationData.target_doses > 0
        ).subquery()
        
        improvement_query = db.session.query(
            Country.name,
            (subquery_end.c.end_rate - subquery_start.c.start_rate).label('rate_increase')
        ).select_from(
            Country
        ).join(
            subquery_start, Country.id == subquery_start.c.country_id
        ).join(
            subquery_end, Country.id == subquery_end.c.country_id
        ).filter(
            subquery_start.c.start_rate.isnot(None),
            subquery_end.c.end_rate.isnot(None)
        ).order_by(
            db.desc('rate_increase')
        ).limit(limit)
        
        results = improvement_query.all()
    
    return render_template('improvement.html',
                         antigens=[a[0] for a in antigens],
                         years=[y[0] for y in years],
                         selected_start_year=start_year,
                         selected_end_year=end_year,
                         selected_antigen=antigen,
                         selected_limit=limit,
                         results=results)

@app.route('/above-average')
def above_average():
    # Get options for dropdowns
    diseases = InfectionData.query.with_entities(InfectionData.disease).distinct().all()
    years = InfectionData.query.with_entities(InfectionData.year).distinct().order_by(InfectionData.year).all()
    
    # Get parameters
    selected_year = request.args.get('year', type=int)
    selected_disease = request.args.get('disease')
    
    global_rate = None
    results = []
    
    if selected_year and selected_disease:
        # Calculate global average infection rate
        global_query = db.session.query(
            db.func.avg(InfectionData.cases_per_100k).label('avg_rate')
        ).filter(
            InfectionData.year == selected_year,
            InfectionData.disease == selected_disease
        ).scalar()
        
        global_rate = round(global_query, 2) if global_query else 0
        
        # Get countries with above average infection rate
        above_avg_query = db.session.query(
            Country.name,
            InfectionData.cases_per_100k
        ).join(
            InfectionData, Country.id == InfectionData.country_id
        ).filter(
            InfectionData.year == selected_year,
            InfectionData.disease == selected_disease,
            InfectionData.cases_per_100k > global_rate
        ).order_by(
            db.desc(InfectionData.cases_per_100k)
        )
        
        results = above_avg_query.all()
    
    return render_template('above_average.html',
                         diseases=[d[0] for d in diseases],
                         years=[y[0] for y in years],
                         selected_year=selected_year,
                         selected_disease=selected_disease,
                         global_rate=global_rate,
                         results=results)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)