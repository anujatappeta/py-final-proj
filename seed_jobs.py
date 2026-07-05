import os
import sys
import django
import requests

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

from jobs.models import Company, JobPosting

def map_job_type(title, desc, locations):
    title_lower = title.lower()
    desc_lower = desc.lower()
    
    # Check locations for remote keyword
    is_remote = False
    for loc in locations:
        if 'remote' in loc.lower() or 'flexible' in loc.lower() or 'anywhere' in loc.lower() or 'worldwide' in loc.lower():
            is_remote = True
            break
            
    if 'remote' in title_lower or is_remote:
        return 'REMOTE'
    elif 'intern' in title_lower or 'internship' in title_lower or 'intern' in desc_lower or 'internship' in desc_lower:
        return 'INTERN'
    elif 'part time' in title_lower or 'part-time' in title_lower or 'part time' in desc_lower or 'part-time' in desc_lower:
        return 'PART'
    else:
        return 'FULL'

def extract_skills(title, categories):
    skills = [c.get("name") for c in categories if c.get("name")]
    
    # Common tech/non-tech keywords we can extract from title to populate skills
    keywords = ["python", "django", "react", "javascript", "java", "c++", "c#", "sql", "aws", "sales", "marketing", "finance", "audit", "nurse", "healthcare", "management", "operations", "recruitment", "hr", "accountant", "product manager"]
    title_lower = title.lower()
    for kw in keywords:
        if kw in title_lower:
            # Capitalize nicely
            skills.append(kw.title() if kw != "c++" and kw != "c#" and kw != "aws" else kw.upper())
            
    # Deduplicate and return as comma-separated string
    unique_skills = []
    for s in skills:
        if s not in unique_skills:
            unique_skills.append(s)
            
    if not unique_skills:
        unique_skills.append("General")
        
    return ", ".join(unique_skills[:5])

def seed():
    print("[*] Clearing existing database records...")
    JobPosting.objects.all().delete()
    Company.objects.all().delete()

    jobs_data = []
    seen_job_ids = set()

    url = "https://www.themuse.com/api/public/jobs"
    pages_to_fetch = 25
    print(f"[*] Fetching live jobs from The Muse API (pages 1-{pages_to_fetch}) to collect diverse roles and locations...")
    
    for page in range(1, pages_to_fetch + 1):
        try:
            response = requests.get(url, params={"page": page}, timeout=12)
            if response.status_code == 200:
                api_jobs = response.json().get("results", [])
                for j in api_jobs:
                    job_id = j.get("id")
                    if job_id in seen_job_ids:
                        continue
                    seen_job_ids.add(job_id)
                    
                    company_name = j.get("company", {}).get("name", "Unknown Company")
                    company_short = j.get("company", {}).get("short_name", "")
                    
                    # Deduce logo using Clearbit or fallback
                    logo_url = f"https://logo.clearbit.com/{company_short}.com" if company_short else "https://via.placeholder.com/100"
                    landing_page = j.get("refs", {}).get("landing_page", "")
                    
                    # Parse locations
                    locations = [loc.get("name") for loc in j.get("locations", []) if loc.get("name")]
                    location_str = ", ".join(locations) if locations else "Remote"
                    
                    title = j.get("name", "Software Engineer")
                    description = j.get("contents", "No description provided.")
                    categories = j.get("categories", [])
                    
                    job_type = map_job_type(title, description, locations)
                    required_skills = extract_skills(title, categories)
                    
                    jobs_data.append({
                        "company_name": company_name,
                        "company_logo": logo_url,
                        "url": landing_page,
                        "location": location_str,
                        "title": title,
                        "job_type": job_type,
                        "required_skills": required_skills,
                        "description": description
                    })
            else:
                print(f"[-] Page {page}: The Muse API returned status code {response.status_code}.")
        except Exception as e:
            print(f"[-] Page {page}: Connection failed: {e}")

    # Check if we successfully fetched anything
    if not jobs_data:
        print("[-] Error: No job data could be retrieved from The Muse API. Please check your network connection.")
        sys.exit(1)

    print(f"[*] Seeding {len(jobs_data)} jobs in database...")
    created_count = 0
    for job in jobs_data:
        # Create or get Company
        company, created = Company.objects.get_or_create(
            name=job["company_name"],
            defaults={
                "website": job.get("url", ""),
                "location": job.get("location", "Remote"),
                "logo_url": job.get("company_logo")
            }
        )
        
        if not created:
            # Merge locations
            existing_locs = [l.strip() for l in company.location.split(',') if l.strip()]
            new_locs = [l.strip() for l in job.get("location", "").split(',') if l.strip()]
            
            updated_locs = list(existing_locs)
            for nl in new_locs:
                if nl and nl not in updated_locs:
                    updated_locs.append(nl)
            
            merged_loc_str = ", ".join(updated_locs)
            if len(merged_loc_str) > 500:
                merged_loc_str = merged_loc_str[:497] + "..."
            company.location = merged_loc_str
            company.save()

        # Create JobPosting
        JobPosting.objects.create(
            company=company,
            title=job["title"],
            job_type=job["job_type"],
            required_skills=job["required_skills"],
            salary_range="Competitive",
            description=job["description"],
            is_active=True
        )
        created_count += 1

    print(f"[+] Seeding completed! Created {created_count} real jobs and {Company.objects.count()} companies.")

if __name__ == '__main__':
    seed()
