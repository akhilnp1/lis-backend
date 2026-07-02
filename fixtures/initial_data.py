"""
fixtures/initial_data.py
Run this script to populate the database with sample data:
  python manage.py shell < fixtures/initial_data.py

Creates:
  - 1 superuser (admin/admin123)
  - 3 LIS users (physician, nurse, phlebotomist, lab technician)
  - 2 test menus (Haematology, Biochemistry)
  - 10 assays
  - 5 patients
  - 3 sample orders at different statuses
"""

import os, django, sys
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lab_project.settings")
django.setup()

from django.contrib.auth.models import User
from accounts.models import UserMaster, UserAccessMaster
from patients.models import PatientMaster
from labtests.models import TestMenuMaster, AssayMaster
from orders.models import OrderTransaction, OrderLine
from results.models import Result
from django.utils import timezone

print("Creating users...")

# Superuser
if not User.objects.filter(username='admin').exists():
    admin_user = User.objects.create_superuser('admin', 'admin@lis.local', 'admin123')
    UserMaster.objects.create(
        auth_user=admin_user, employee_id='EMP-001', full_name='System Administrator',
        role='Admin', designation='System Admin', department='IT', status='Active'
    )
    print("  Created admin user (admin/admin123)")

# Physician
if not User.objects.filter(username='dr.smith').exists():
    u = User.objects.create_user('dr.smith', 'drsmith@lis.local', 'pass1234')
    UserMaster.objects.create(
        auth_user=u, employee_id='EMP-002', full_name='Dr. Sarah Smith',
        role='Physician', designation='Senior Physician', department='Medicine', status='Active'
    )
    print("  Created physician (dr.smith/pass1234)")

# Nurse
if not User.objects.filter(username='nurse.jones').exists():
    u = User.objects.create_user('nurse.jones', 'nurse@lis.local', 'pass1234')
    UserMaster.objects.create(
        auth_user=u, employee_id='EMP-003', full_name='Emily Jones',
        role='Nurse', designation='Staff Nurse', department='Medicine', status='Active'
    )
    print("  Created nurse (nurse.jones/pass1234)")

# Phlebotomist
if not User.objects.filter(username='phlebotomist').exists():
    u = User.objects.create_user('phlebotomist', 'phlebotomist@lis.local', 'pass1234')
    UserMaster.objects.create(
        auth_user=u, employee_id='EMP-004', full_name='John Carter',
        role='Phlebotomist', designation='Senior Phlebotomist', department='Pathology', status='Active'
    )
    print("  Created phlebotomist (phlebotomist/pass1234)")

# Lab Technician
if not User.objects.filter(username='lab.tech').exists():
    u = User.objects.create_user('lab.tech', 'labtech@lis.local', 'pass1234')
    UserMaster.objects.create(
        auth_user=u, employee_id='EMP-005', full_name='Maria Rodriguez',
        role='LabTechnician', designation='Lab Technician', department='Pathology', status='Active'
    )
    print("  Created lab technician (lab.tech/pass1234)")

print("\nCreating test menus and assays...")

# Haematology Menu
haem, _ = TestMenuMaster.objects.get_or_create(
    menu_code='HAEM',
    defaults={'menu_name': 'Haematology Panel', 'department': 'Haematology', 'status': 'Active'}
)

# Biochemistry Menu
bio, _ = TestMenuMaster.objects.get_or_create(
    menu_code='BIO',
    defaults={'menu_name': 'Biochemistry Panel', 'department': 'Biochemistry', 'status': 'Active'}
)

# Serology Menu
sero, _ = TestMenuMaster.objects.get_or_create(
    menu_code='SERO',
    defaults={'menu_name': 'Serology Panel', 'department': 'Serology', 'status': 'Active'}
)

# Assays
assays_data = [
    # (menu, code, name, sample_type, tat, price, normal_range, unit)
    (haem, 'CBC',   'Complete Blood Count',       'Blood', 4,  25.00, '4.5-11.0 x10³/µL', 'x10³/µL'),
    (haem, 'HGB',   'Haemoglobin',                'Blood', 4,  15.00, '12.0-17.5',         'g/dL'),
    (haem, 'PLT',   'Platelet Count',             'Blood', 4,  15.00, '150-400 x10³/µL',  'x10³/µL'),
    (haem, 'ESR',   'Erythrocyte Sedimentation Rate', 'Blood', 2, 12.00, '0-20',           'mm/hr'),
    (bio,  'FBS',   'Fasting Blood Sugar',        'Blood', 2,  18.00, '70-100',            'mg/dL'),
    (bio,  'RFT',   'Renal Function Test',        'Blood', 6,  45.00, 'See report',        ''),
    (bio,  'LFT',   'Liver Function Test',        'Blood', 6,  55.00, 'See report',        ''),
    (bio,  'LIPID', 'Lipid Profile',              'Blood', 6,  60.00, 'TC < 200 mg/dL',    'mg/dL'),
    (sero, 'WIDAL', 'Widal Test',                 'Blood', 24, 22.00, 'Negative',          ''),
    (sero, 'HCV',   'Hepatitis C Antibody',       'Blood', 8,  35.00, 'Non-reactive',      ''),
]

for menu, code, name, sample, tat, price, nrange, unit in assays_data:
    AssayMaster.objects.get_or_create(
        assay_code=code,
        defaults={'menu': menu, 'assay_name': name, 'sample_type': sample,
                  'tat_hours': tat, 'price': price, 'normal_range': nrange,
                  'unit': unit, 'status': 'Active'}
    )
print(f"  Created {len(assays_data)} assays across 3 menus")

print("\nCreating patients...")
patients_data = [
    ('PAT-10000001', 'Ahmed Al-Rashidi',  45, 'Male',   'Emirati',   '1979-03-15'),
    ('PAT-10000002', 'Fatima Al-Zahra',   32, 'Female', 'Saudi',     '1992-07-22'),
    ('PAT-10000003', 'James Okonkwo',     58, 'Male',   'Nigerian',  '1966-11-08'),
    ('PAT-10000004', 'Priya Nair',        27, 'Female', 'Indian',    '1997-04-30'),
    ('PAT-10000005', 'Robert Martinez',   71, 'Male',   'American',  '1953-09-12'),
]
patient_objs = []
for mrn, name, age, gender, nat, dob in patients_data:
    p, _ = PatientMaster.objects.get_or_create(
        mrn=mrn,
        defaults={'patient_name': name, 'age': age, 'gender': gender,
                  'nationality': nat, 'dob': dob, 'status': 'Active'}
    )
    patient_objs.append(p)
print(f"  Created {len(patients_data)} patients")

print("\nCreating sample orders...")
physician_master = UserMaster.objects.get(employee_id='EMP-002')
phlebotomist_master = UserMaster.objects.get(employee_id='EMP-004')
tech_master = UserMaster.objects.get(employee_id='EMP-005')

cbc = AssayMaster.objects.get(assay_code='CBC')
hgb = AssayMaster.objects.get(assay_code='HGB')
fbs = AssayMaster.objects.get(assay_code='FBS')
lft = AssayMaster.objects.get(assay_code='LFT')
widal = AssayMaster.objects.get(assay_code='WIDAL')

# Order 1: Ordered status
if not OrderTransaction.objects.filter(order_no='ORD-2026000001').exists():
    o1 = OrderTransaction.objects.create(
        order_no='ORD-2026000001', patient=patient_objs[0],
        ordered_by=physician_master, order_status=1,
        notes='Routine annual check-up'
    )
    OrderLine.objects.create(order=o1, assay=cbc)
    OrderLine.objects.create(order=o1, assay=fbs)
    print("  Created ORD-2026000001 (Ordered)")

# Order 2: Collected status
if not OrderTransaction.objects.filter(order_no='ORD-2026000002').exists():
    o2 = OrderTransaction.objects.create(
        order_no='ORD-2026000002', patient=patient_objs[1],
        ordered_by=physician_master, order_status=2,
        collected_by=phlebotomist_master, collected_at=timezone.now(),
        notes='Pre-operative workup'
    )
    OrderLine.objects.create(order=o2, assay=hgb)
    OrderLine.objects.create(order=o2, assay=lft)
    print("  Created ORD-2026000002 (Collected)")

# Order 3: Completed status with results
if not OrderTransaction.objects.filter(order_no='ORD-2026000003').exists():
    o3 = OrderTransaction.objects.create(
        order_no='ORD-2026000003', patient=patient_objs[2],
        ordered_by=physician_master, order_status=4,
        collected_by=phlebotomist_master, collected_at=timezone.now(),
        received_by=tech_master, received_at=timezone.now(),
    )
    OrderLine.objects.create(order=o3, assay=widal)
    OrderLine.objects.create(order=o3, assay=cbc)
    Result.objects.create(
        order=o3, assay=widal, result_value='1:160',
        unit='', normal_range='Negative', flag='H',
        entered_by=tech_master, remarks='Significant titre – suspect typhoid'
    )
    Result.objects.create(
        order=o3, assay=cbc, result_value='6.2',
        unit='x10³/µL', normal_range='4.5-11.0 x10³/µL', flag='N',
        entered_by=tech_master
    )
    print("  Created ORD-2026000003 (Completed with results)")

print("\n✓ Sample data creation complete!")
print("\nLogin credentials:")
print("  Admin:          admin / admin123")
print("  Physician:      dr.smith / pass1234")
print("  Nurse:          nurse.jones / pass1234")
print("  Phlebotomist:   phlebotomist / pass1234")
print("  Lab Technician: lab.tech / pass1234")
