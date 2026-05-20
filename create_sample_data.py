from app import app, db, Country, VaccinationData, InfectionData, Persona, TeamMember

def create_sample_data():
    with app.app_context():
        # Create tables
        db.create_all()
        
        # Clear existing data
        db.session.query(TeamMember).delete()
        db.session.query(Persona).delete()
        db.session.query(InfectionData).delete()
        db.session.query(VaccinationData).delete()
        db.session.query(Country).delete()
        
        # Create sample countries
        countries_data = [
            {"name": "United States", "region": "North America", "economic_status": "Developed", "population": 331000000},
            {"name": "India", "region": "South Asia", "economic_status": "Developing", "population": 1380000000},
            {"name": "Brazil", "region": "South America", "economic_status": "Developing", "population": 213000000},
            {"name": "Germany", "region": "Western Europe", "economic_status": "Developed", "population": 83000000},
            {"name": "Kenya", "region": "Africa", "economic_status": "Developing", "population": 54000000},
            {"name": "Japan", "region": "East Asia", "economic_status": "Developed", "population": 126000000},
            {"name": "Nigeria", "region": "Africa", "economic_status": "Developing", "population": 206000000},
            {"name": "Australia", "region": "Australia", "economic_status": "Developed", "population": 26000000}
        ]
        
        countries = []
        for country_data in countries_data:
            country = Country(**country_data)
            db.session.add(country)
            countries.append(country)
        
        db.session.commit()
        
        # Create sample vaccination data
        antigens = ["MCV1", "MCV2", "Polio", "DTP", "HepB"]
        years = list(range(2000, 2025))
        
        for country in countries:
            for antigen in antigens:
                for year in years:
                    # Generate somewhat realistic data
                    base_rate = 50 + (hash(country.name + antigen) % 40)  # Base rate between 50-90
                    year_factor = (year - 2000) * 0.5  # Improve over time
                    rate = min(95, base_rate + year_factor)
                    
                    target_doses = country.population * 0.8  # Assume 80% of population needs vaccination
                    doses_administered = int(target_doses * rate / 100)
                    
                    vaccination_data = VaccinationData(
                        country_id=country.id,
                        year=year,
                        antigen=antigen,
                        doses_administered=doses_administered,
                        target_doses=int(target_doses),
                        vaccination_rate=rate
                    )
                    db.session.add(vaccination_data)
        
        # Create sample infection data
        diseases = ["MEASLES", "POLIO", "RUBELLA", "MUMPS", "PERTUSSIS"]
        
        for country in countries:
            for disease in diseases:
                for year in years:
                    # Generate somewhat realistic infection data
                    base_rate = 2 + (hash(country.name + disease) % 8)  # Base rate between 2-10
                    year_factor = max(0, (2020 - year) * 0.1)  # Decrease over time (better control)
                    rate = max(0.1, base_rate - year_factor)
                    
                    cases = int(country.population * rate / 100000)
                    
                    infection_data = InfectionData(
                        country_id=country.id,
                        year=year,
                        disease=disease,
                        cases=cases,
                        cases_per_100k=rate
                    )
                    db.session.add(infection_data)
        
        # Create sample personas
        personas_data = [
            {
                "name": "Policy Maker",
                "description": "Government officials and health administrators who make decisions about vaccination programs and public health policies.",
                "target_audience": "Government health departments, WHO officials, NGOs"
            },
            {
                "name": "Healthcare Worker",
                "description": "Doctors, nurses, and community health workers who administer vaccines and educate communities.",
                "target_audience": "Medical professionals, clinic staff, community health volunteers"
            },
            {
                "name": "Concerned Parent",
                "description": "Parents and caregivers seeking information about vaccinations for their children.",
                "target_audience": "Families, parenting groups, school communities"
            },
            {
                "name": "Researcher",
                "description": "Academics and scientists studying disease patterns and vaccine effectiveness.",
                "target_audience": "Universities, research institutions, pharmaceutical companies"
            }
        ]
        
        for persona_data in personas_data:
            persona = Persona(**persona_data)
            db.session.add(persona)
        
        # Create sample team members
        team_members_data = [
            {
                "name": "John Smith",
                "student_number": "s1234567",
                "role": "Project Manager & Full-stack Developer"
            },
            {
                "name": "Sarah Johnson",
                "student_number": "s2345678",
                "role": "Database Administrator & Backend Developer"
            },
            {
                "name": "Michael Chen",
                "student_number": "s3456789",
                "role": "Frontend Developer & UX Designer"
            },
            {
                "name": "Emily Davis",
                "student_number": "s4567890",
                "role": "Data Analyst & Quality Assurance"
            }
        ]
        
        for member_data in team_members_data:
            member = TeamMember(**member_data)
            db.session.add(member)
        
        db.session.commit()
        print("Sample data created successfully!")

if __name__ == '__main__':
    create_sample_data()